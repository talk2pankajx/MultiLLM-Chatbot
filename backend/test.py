import requests

# First, get models from proxy
url_models = "https://api.proxyxai.com/v1/models"
headers_auth = {"Authorization": "Bearer single_unified_api_key"}
response = requests.get(url_models, headers=headers_auth)
print("Models from proxy:")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    proxy_models = [model['id'] for model in response.json().get('data', [])]
    print(f"Total models: {len(proxy_models)}")
else:
    print(response.text)
    proxy_models = []
print()

# Get backend models
url_backend_models = "http://localhost:8000/models"
headers = {
    "Authorization": "Bearer single_unified_api_key"
}
response = requests.get(url_backend_models, headers=headers)
print("Backend models:")
if response.status_code == 200:
    backend_models = response.json().get('models', [])
    print(f"Total models: {len(backend_models)}")
    print(backend_models)
else:
    print(f"Status: {response.status_code}")
    print(response.text)
    backend_models = []
print()

# Test each backend model
url_chat = "http://localhost:8000/chat"
headers_chat = {
    "Authorization": "Bearer single_unified_api_key",
    "Content-Type": "application/json"
}
data_template = {
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": False
}

for model_id in backend_models:
    data = data_template.copy()
    data["model_id"] = model_id
    response = requests.post(url_chat, headers=headers_chat, json=data)
    print(f"Testing {model_id}:")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        try:
            resp_json = response.json()
            print(f"Response: {resp_json.get('content', 'No content')[:100]}...")
        except:
            print("Response: Could not parse JSON")
    else:
        try:
            print(f"Error: {response.json()}")
        except:
            print(f"Error: {response.text}")
    print()
