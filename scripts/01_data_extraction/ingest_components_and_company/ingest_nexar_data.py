import os
import json
import requests
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get token from .env
TOKEN = os.getenv("NEXAR_TOKEN")

if not TOKEN:
    print("ERROR: No token found in .env file")
    exit(1)

print(f"Using token length: {len(TOKEN)} characters")

def query_nexar(keyword):
    """
    Queries Nexar GraphQL API for a given part keyword.
    """
    url = "https://api.nexar.com/graphql"
    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    query = """
    query SearchParts($q: String!) {
      supSearch(q: $q, limit: 10) {
        results {
          part {
            mpn
            shortDescription
            manufacturer {
              name
            }
            specs {
              attribute {
                name
              }
              displayValue
            }
            sellers {
              company {
                name
              }
              isAuthorized
              offers {
                inventoryLevel
                moq
                prices {
                  quantity
                  price
                }
              }
            }
          }
        }
      }
    }
    """

    variables = {"q": keyword}

    try:
        print(f"\nQuerying Nexar for: {keyword}")
        response = requests.post(
            url,
            headers=headers,
            json={"query": query, "variables": variables}
        )

        print(f"Response status: {response.status_code}")

        if response.status_code != 200:
            print(f"Error response: {response.text}")
            return None

        data = response.json()

        if "errors" in data:
            print("GraphQL errors:")
            print(json.dumps(data["errors"], indent=2))
            return None

        if "data" in data and "supSearch" in data["data"]:
            # Inject timestamp at the root level
            data["query_timestamp"] = datetime.utcnow().isoformat()
            return data
        else:
            print("Unexpected response structure")
            print(json.dumps(data, indent=2))
            return None

    except Exception as e:
        print(f"Exception occurred while querying Nexar: {e}")
        return None

if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)
    components = ["microcontroller", "capacitor", "memory chip"]

    for keyword in components:
        results = query_nexar(keyword)

        if results:
            file_path = f"data/raw/{keyword.replace(' ', '_')}.json"
            with open(file_path, "w") as f:
                json.dump(results, f, indent=2)
            print(f"Saved data for: {keyword} → {file_path}")
        else:
            print(f"Failed to retrieve data for: {keyword}")

        print("-" * 60)



