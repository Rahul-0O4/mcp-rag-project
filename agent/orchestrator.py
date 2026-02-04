import requests

def run_agent(query: str, services: list[str]):
    payload = {
        "query": query,
        "services": services
    }

    res = requests.post("http://localhost:8000/query", json=payload)
    return res.json()