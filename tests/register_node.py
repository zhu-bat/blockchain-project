import requests

payload = {
    'nodes': ['http://127.0.0.1:5001'],
}

response = requests.post('http://127.0.0.1:5000/nodes/register', json=payload)
print(response.status_code)
print(response.text)