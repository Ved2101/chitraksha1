import jwt
import requests
import json

token = jwt.encode({'user_id': 1}, 'chitraksha-super-secret-key-2026', algorithm='HS256')

headers = {
    'Authorization': f'Bearer {token}',
    'Content-Type': 'application/json'
}

print("Testing sessions endpoint...")
res = requests.post('http://127.0.0.1:5001/api/chat/sessions', headers=headers)
if res.status_code != 201:
    print(res.text)
    exit(1)
session_id = res.json()['session_id']

print(f"Testing stream endpoint for session {session_id}...")
payload = {'content': 'Hello, are you there?'}

# Using stream=True to read SSE chunks
with requests.post(f'http://127.0.0.1:5001/api/chat/sessions/{session_id}/stream', headers=headers, json=payload, stream=True) as response:
    print(f"Status Code: {response.status_code}")
    for line in response.iter_lines():
        if line:
            print(f"Received: {line.decode('utf-8')}")
