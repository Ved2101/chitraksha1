import requests
import time
import subprocess
import os
import sys

# Start server
server = subprocess.Popen(
    ["venv/bin/python", "app.py"], 
    cwd="backend", 
    env={**os.environ, "GEMINI_API_KEY": "test"},
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)
time.sleep(3)

if server.poll() is not None:
    print("Server crashed!")
    out, err = server.communicate()
    print("STDOUT:", out.decode())
    print("STDERR:", err.decode())
    sys.exit(1)

try:
    print("Testing Register...")
    res = requests.post("http://127.0.0.1:5000/api/auth/register", json={
        "full_name": "Test User",
        "email": "test4@example.com",
        "password": "password123",
        "age": 25
    })
    print(f"Register status: {res.status_code}")
    print(res.text)
    
    print("\nTesting Login...")
    res2 = requests.post("http://127.0.0.1:5000/api/auth/login", json={
        "email": "test4@example.com",
        "password": "password123"
    })
    print(f"Login status: {res2.status_code}")
    print(res2.text)
finally:
    server.terminate()
