import requests

# Create a new transaction
new_transaction = {
    'sender': 'd18ffa8830dc41eca803953378dd7688',
    'recipient': 'd18ffa8830dc41eca803953378dd7688',
    'amount': 999999999,
}

# Send the transaction to the server
response = requests.post('http://localhost:5000/transactions/new', json=new_transaction)
print(response.json())