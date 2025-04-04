import os
import pandas as pd
from pymongo import MongoClient

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain"]

# Output path
output_dir = "data/raw"
os.makedirs(output_dir, exist_ok=True)

# List of collections to export
collections = {
    "weather_forecasts": "weather_forecasts.csv",
    "weather_alerts": "weather_alerts.csv",
    "weather_data": "current_weather.csv"
}

# Export each collection to CSV
for col_name, filename in collections.items():
    data = list(db[col_name].find())
    
    # Optional: remove MongoDB's internal _id if not needed
    for item in data:
        item.pop("_id", None)
    
    df = pd.DataFrame(data)
    output_path = os.path.join(output_dir, filename)
    df.to_csv(output_path, index=False)
    print(f" Exported {col_name} to {output_path}")
