# test_client.py

import requests
import json

def test_query(query, providers=None):
    """Send a test query to the MCP server"""
    url = "http://localhost:8000/query"
    
    data = {
        "query": query
    }
    
    if providers:
        data["providers"] = providers
    
    # Send the request
    response = requests.post(url, json=data)
    
    # Print the results
    if response.status_code == 200:
        result = response.json()
        print(f"\nQuery: {result['query']}")
        print("\nResponses:")
        for provider, resp in result["responses"].items():
            print(f"  {provider}: {resp}")
    else:
        print(f"Error: {response.status_code}")
        print(response.text)

if __name__ == "__main__":
    # Test queries
    test_queries = [
        "What is the weather like for manufacturers in Arizona?",
        "What is the pricing for AT32UC3B1256-AUT microcontrollers?",
        "How much inventory of memory chips is available?"
    ]
    
    for query in test_queries:
        test_query(query)
        print("\n" + "-"*50)