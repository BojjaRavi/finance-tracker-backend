import requests

# Test the root endpoint
try:
    response = requests.get("http://localhost:8000/")
    print(f"Root endpoint: {response.status_code}")
    print(response.json())
except Exception as e:
    print(f"Error: {e}")

# Test health endpoint
try:
    response = requests.get("http://localhost:8000/health")
    print(f"Health endpoint: {response.status_code}")
    print(response.json())
except Exception as e:
    print(f"Error: {e}")