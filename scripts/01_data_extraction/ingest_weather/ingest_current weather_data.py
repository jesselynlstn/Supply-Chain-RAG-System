
import pandas as pd
import requests
import os
import time
import datetime
from dotenv import load_dotenv
from pymongo import MongoClient

# Load API key from .env
load_dotenv()
api_key = os.getenv("OPENWEATHERMAP_API_KEY")

# MongoDB setup
#run this in terminal:
# mkdir -p ~/MongoDB
# mongod --dbpath ~/MongoDB

client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain"]
weather_col = db["weather_data"]

csv_path = "data/processed/company_info_manual_cleaning.csv"
# Load manually and assign correct headers
df = pd.read_csv(
    csv_path,
    delimiter=";",
    engine="python",
    skiprows=1  # skips the 'company_info_manual_cleaning' label row
)

df.columns = df.columns.str.strip().str.lower()
print("Columns:", df.columns.tolist())

locations = df["headquarters"].dropna().unique()


# Step 1: Get lat/lon from OpenWeatherMap Geocoding API
def geocode_location(city_name):
    url = "http://api.openweathermap.org/geo/1.0/direct"
    params = {
        "q": city_name,
        "limit": 1,
        "appid": api_key
    }
    try:
        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
        if data:
            return data[0]["lat"], data[0]["lon"]
    except Exception as e:
        print(f" Geocoding failed for {city_name}: {e}")
    return None, None

# Step 2: Get current weather using One Call API
def get_current_weather(lat, lon):
    url = "https://api.openweathermap.org/data/3.0/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "minutely,hourly,daily,alerts",
        "units": "metric",
        "appid": api_key
    }
    try:
        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        return res.json()
    except Exception as e:
        print(f" Weather fetch failed: {e}")
        return {}

# Step 3: Run the full ingestion
def fetch_and_store_weather():
    print(f" Processing {len(locations)} locations...")
    for city in locations:
        lat, lon = geocode_location(city)
        if lat is None:
            print(f" Skipped {city} (geocoding failed)")
            continue

        data = get_current_weather(lat, lon)
        current = data.get("current", {})
        doc = {
            "headquarters": city,
            "lat": lat,
            "lon": lon,
            "timestamp": datetime.datetime.utcnow(),
            "weather": {
                "temp": current.get("temp"),
                "wind_speed": current.get("wind_speed"),
                "description": current.get("weather", [{}])[0].get("description"),
                "humidity": current.get("humidity"),
                "uvi": current.get("uvi")
            }
        }

        weather_col.insert_one(doc)
        print(f" Inserted weather for {city}")
        time.sleep(1)  # avoid rate limit

# Run
if __name__ == "__main__":
    fetch_and_store_weather()





