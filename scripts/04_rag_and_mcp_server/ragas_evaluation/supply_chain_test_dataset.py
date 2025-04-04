# supply_chain_test_dataset.py

import json
from typing import List, Dict, Any

def create_supply_chain_test_dataset() -> List[Dict[str, Any]]:
    """
    Create a comprehensive test dataset for evaluating supply chain RAG systems
    
    Returns:
        List of test cases with queries and expected answers
    """
    return [
        # Company location queries
        {
            "query": "Where is Microchip located?",
            "expected_answer": "Microchip Technology Inc. is headquartered in Chandler, Arizona, U.S., Microchip USA is headquartered in Florida, U.S.",
            "description": "Basic company location query"
        },
        
        # Component pricing queries
        {
            "query": "What is the pricing for AT32UC3B1256-AUT microcontrollers?",
            "expected_answer": "The AT32UC3B1256-AUT microcontroller is available starting at $4.08 per unit from authorised distributors for single-unit purchases. For bulk orders of 250+ units, prices typically range from $5.53 to $7.24 per unit, depending on the seller.",
            "description": "Component pricing query with specific part number"
        },
        
        # Inventory queries
        {
            "query": "How much inventory of memory chips is available?",
            "expected_answer": "Memory Chip 47L16-I/ST by Microchip: Arrow Electronics has 104 units, Newark has 356 units and Onlinecomponents.com has 1000 units. Memory Chip 23K640-I/SN by Microchip: Mouser has 181 units and Microchip has 500 units. Memory Chip 25200BV-1/SN by Microchip: Arrow Electronics has 256 units, Rochester Electronics has 500 units, and Verical has 3653 units. Memory Chip 93C74AN-I/SN by Microchip: Arrow Electronics has 522 units, Newark has 84 units, and Onlinecomponents.com has 800 units. Memory Chip 25LV010A-I/P by Microchip: Arrow Electronics has 201 units and Mouser has 402 units.",
            "description": "General inventory query for component category"
        },
        
        # Weather impact queries
        {
            "query": "What is the weather like for manufacturers in Arizona?",
            "expected_answer": "The weather for manufacturers in Chandler, Arizona, U.S., specifically for Microchip, is currently clear with a temperature of 26.3°C. The forecast varies slightly, with clear skies and temperature range from 21.5°C to 24.1°C.",
            "description": "Weather conditions in manufacturing location"
        },
        
        # Component relationship queries
        {
            "query": "Which sellers distribute Microchip memory components?",
            "expected_answer": "Arrow Electronics, Newark, Onlinecomponents.com, Mouser, Rochester Electronics, Master Electronics, DigiKey, Future Electronics and Verical distribute various Microchip memory components.",
            "description": "Query about distribution relationships"
        },

        
        # Supply chain risk queries
        {
            "query": "Which electronic components have facilities in locations with active weather alerts that might disrupt supply in the next month?",
            "expected_answer": "Infineon (Munich, Germany) — Moderate snowfall alert issued until April 5, Microchip (Bangkok, Thailand) — Heavy rainfall warning active through April 7, NXP Semiconductors (Kaohsiung, Taiwan) — Typhoon-related marine weather warning in effect.",
            "description": "Predictive supply chain risk query"
        }
    ]

def save_test_dataset(filename="supply_chain_test_dataset.json"):
    """Save the test dataset to a JSON file"""
    dataset = create_supply_chain_test_dataset()
    
    with open(filename, "w") as f:
        json.dump(dataset, f, indent=2)
    
    print(f"Test dataset saved to {filename}")
    return dataset

def load_test_dataset(filename="supply_chain_test_dataset.json"):
    """Load the test dataset from a JSON file"""
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Test dataset file not found: {filename}")
        return create_supply_chain_test_dataset()

if __name__ == "__main__":
    # Create and save the test dataset
    dataset = save_test_dataset()
    print(f"Created test dataset with {len(dataset)} test cases")