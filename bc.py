import hashlib
import json
import requests
from time import time
from urllib.parse import urlparse


class Block:
    def __init__(self, index, time, transactions, proof, previous_hash=None):
        self.index = index
        self.timestamp = time
        self.transactions = transactions
        self.proof = proof
        self.previous_hash = previous_hash

    def hash(self):
        """
        Creates a SHA-256 hash from the given Block.
        """
        block_string = json.dumps(self.to_json(), sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_json(self):
        """
        Returns dict[string, object]
        """
        return {
            'index': self.index,
            'timestamp': self.timestamp,
            'transactions': [t.to_json() for t in self.transactions],
            'proof': self.proof,
            'previous_hash': self.previous_hash,
        }
    
class Transaction:
    def __init__(self, sender, recipient, amount):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount

    def to_json(self):
        """
        Returns dict[string, object]
        """
        return vars(self).copy()
    
class Blockchain:

    def __init__(self):
        self.current_transactions = []
        self.chain = []
        self.nodes = set()

        # Create the genesis block
        self.new_block(previous_hash=1, proof=100)

    def new_block(self, proof, previous_hash=None):
        """
        Create a new Block in the Blockchain

        Attributes:
            proof (int): The proof given by the Proof of Work algorithm
            previous_hash (str): Hash of previous Block

        Returns:
            Block: New Block
        """
        block = Block(
            len(self.chain) + 1,
            time(),
            self.current_transactions,
            proof,
            previous_hash or self.last_block.hash()
        )

        # Reset the current list of transactions
        self.current_transactions = []

        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount):
        """
        Creates a new transaction to go into the next mined Block

        Attributes:
            sender (str): Address of the Sender
            recipient (str): Address of the Recipient
            amount (str): Amount
        Returns: 
            int: The index of the Block that will hold this transaction
        """
        self.current_transactions.append(Transaction(sender, recipient, amount))

        return self.last_block.index + 1

    # @staticmethod
    # def hash(block):
    #     """
    #     Creates a SHA-256 hash from the given Block.
    #     """
    #     block_string = json.dumps(block.to_json(), sort_keys=True).encode()
    #     return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        """
        Returns the last Block in the chain
        """
        return self.chain[-1]

    def proof_of_work(self, last_block):
        """
        last_block (dict[str, object]): last Block
        returns int

        idk read the article lmao
        """
        last_proof = last_block.proof
        last_hash = last_block.hash()

        proof = 0
        while self.valid_proof(last_proof, proof, last_hash) is False:
            proof += 1

        return proof

    @staticmethod
    def valid_proof(last_proof, proof, last_hash):
        """
        Validates the Proof

        Attributes:
            last_proof (int): Previous Proof
            proof (int): Current Proof
            last_hash (str): The hash of the Previous Block

        Returns:
            bool: True if the proof is valid, otherwise False.
        """
        guess = f'{last_proof}{proof}{last_hash}'.encode()
        guess_hash = hashlib.sha256(guess).hexdigest()
        return guess_hash[:4] == "0000"

    def valid_chain(self, chain):
        """
        Determine if a given blockchain is valid

        chain (list[block things]): A blockchain
        Returns True if valid, False if not
        """
        last_block = chain[0]
        current_index = 1

        while current_index < len(chain):
            block = chain[current_index]
            print(f'{last_block}')
            print(f'{block}')
            print("\n-----------\n")
            # Check that the hash of the block is correct
            if block.previous_hash != last_block.hash():
                return False

            # Check that the Proof of Work is correct
            if not self.valid_proof(last_block.proof, block.proof, last_block.hash()):
                return False

            last_block = block
            current_index += 1

        return True

    @staticmethod
    def chain_from_json(data):
        blocks = []
        for b in data:
            txs = [Transaction(t['sender'], t['recipient'], t['amount']) for t in b['transactions']]
            block = Block(b['index'], b['timestamp'], txs, b['proof'], b['previous_hash'])
            blocks.append(block)
        return blocks
    
    def resolve_conflicts(self):
        """
        Resolve conflicts by replacing our chain with the longest one 
        in the network.

        Returns True if our chain was replaced, otherwise False
        """
        neighbours = self.nodes
        new_chain = None

        # Compare current chain length against other chains
        max_length = len(self.chain)

        # Grab and verify the chains from all the nodes in our network
        for node in neighbours:
            response = requests.get(f'http://{node}/chain')

            if response.status_code == 200:
                length = response.json()['length']
                chain = self.chain_from_json(response.json()['chain'])

                # Check if the length is longer and if the chain is valid
                if length > max_length and self.valid_chain(chain):
                    max_length = length
                    new_chain = chain

        # Replace chain if we discovered a new, valid chain longer than ours
        if new_chain:
            self.chain = new_chain
            return True

        return False

    def register_node(self, address):
        parsed = urlparse(address)
        self.nodes.add(parsed.netloc or parsed.path)
    