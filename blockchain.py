import hashlib
import json
from time import time
        
class Transaction:
    """
    A class representing a transaction.

    Attributes:
        sender: ???
        recipient: ???
        amount: ???
    """

    def __init__(self, sender, recipient, amount):
        self.sender = sender
        self.recipient = recipient
        self.amount = amount

class Block:
    """
    A, uh, block.

    Attributes:
        index (int): ???
        tomestamp (float): ??? 
        transactions (list[Transaction]): ??? 
        proof (int): ??? 
        previous_hash (str): ??
    """

    def __init__(self, index, transactions, proof, previous_hash):
        """
        Initialise a ...block.
        """
        self.index = index
        self.timestamp = time()
        self.transactions = transactions
        self.proof = proof
        self.previous_hash = previous_hash

    def hash(self):
        """
        Hash.
        """
        block_string = json.dumps(self, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()
    
class Blockchain:
    """
    A ...chain of blocks.

    Attributes:
        current_transactions (list[Transaction]): ???
        chain (list[Block]): ???
        nodes (???): ???
    """

    def __init__(self):
        self.current_transactions = []
        self.chain = []
        self.nodes = set()

        # Create the genesis block (block 0)
        self.new_block(proof=100, previous_hash=1)

    @property
    def last_block(self):
        return self.chain[-1]
    
    def new_block(self, proof, previous_hash=None):
        block = Block(
            len(self.chain) + 1, # index
            self.current_transactions, # transactions
            proof, # proof
            previous_hash or self.hash(self.chain[-1])) # previous hash

        # Reset current list of transactions
        self.current_transactions = []

        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount):
        transaction = Transaction(sender, recipient, amount)
        self.current_transactions.append(transaction)
        return self.last_block.index + 1


    def proof_of_work():
        return 0

    def valid_proof():
        pass

    def valid_chain():
        return False

    def resolve_conflicts():
        pass