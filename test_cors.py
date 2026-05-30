import subprocess
import time
import os

server = subprocess.Popen(
    ["venv/bin/python", "app.py"], 
    cwd="backend", 
    env={**os.environ, "GEMINI_API_KEY": "test"}
)
time.sleep(3)

print("--- TESTING CORS ---")
res = subprocess.run([
    "curl", "-v", "-X", "OPTIONS", 
    "http://127.0.0.1:5000/api/auth/register",
    "-H", "Origin: http://localhost:3000",
    "-H", "Access-Control-Request-Method: POST"
], capture_output=True, text=True)
print(res.stderr)
print(res.stdout)

server.terminate()
