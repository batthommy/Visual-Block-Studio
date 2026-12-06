import requests
import json
with open('project.json', 'r') as f:
    data = json.load(f)
r = requests.post('http://127.0.0.1:5000/api/python_parser', json=data)
print(r.text)