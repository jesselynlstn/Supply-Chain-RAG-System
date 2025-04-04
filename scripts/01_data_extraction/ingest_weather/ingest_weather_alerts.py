import os
import time
import datetime
import pandas as pd
import requests
from pymongo import MongoClient
from dotenv import load_dotenv

# Load API key
load_dotenv()
api_key = os.getenv("OPENWEATHERMAP_API_KEY")

# MongoDB setup
client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain"]
alert_col = db["weather_alerts"]

# Load and clean company HQ data
csv_path = "data/processed/company_info_manual_cleaning.csv"
df = pd.read_csv(csv_path, delimiter=";", skiprows=1, engine="python")
df.columns = df.columns.str.strip().str.lower()
locations = df["headquarters"].dropna().unique()

# Geocode: Get lat/lon from OpenWeatherMap
def geocode_location(city_name):
    url = "http://api.openweathermap.org/geo/1.0/direct"
    params = {
        "q": city_name,
        "limit": 1,
        "appid": api_key
    }
    res = requests.get(url, params=params)
    data = res.json()
    if data:
        return data[0]["lat"], data[0]["lon"]
    return None, None

# Get weather alerts from One Call API
def get_alerts(lat, lon):
    url = "https://api.openweathermap.org/data/3.0/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "current,minutely,hourly,daily",
        "units": "metric",
        "appid": api_key
    }
    res = requests.get(url, params=params)
    return res.json().get("alerts", [])

# Run alert ingestion
def fetch_and_store_alerts():
    for city in locations:
        lat, lon = geocode_location(city)
        if lat is None:
            print(f"Geocoding failed: {city}")
            continue

        alerts = get_alerts(lat, lon)
        if alerts:
            for alert in alerts:
                alert_doc = {
                    "headquarters": city,
                    "lat": lat,
                    "lon": lon,
                    "alert": {
                        "event": alert.get("event"),
                        "description": alert.get("description"),
                        "sender": alert.get("sender_name"),
                        "start": datetime.datetime.utcfromtimestamp(alert["start"]).isoformat(),
                        "end": datetime.datetime.utcfromtimestamp(alert["end"]).isoformat(),
                    },
                    "timestamp": datetime.datetime.utcnow(),
                    "source": "OpenWeatherMap"
                }
                alert_col.insert_one(alert_doc)
            print(f"Alert(s) stored for: {city}")
        else:
            print(f"No alerts for: {city}")

        time.sleep(1)  # avoid rate limits

if __name__ == "__main__":
    fetch_and_store_alerts()
