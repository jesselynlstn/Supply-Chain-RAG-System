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
forecast_col = db["weather_forecasts"]

# Load and clean company HQ data
csv_path = "data/processed/company_info_manual_cleaning.csv"
df = pd.read_csv(csv_path, delimiter=";", skiprows=1, engine="python")
df.columns = df.columns.str.strip().str.lower()
locations = df["headquarters"].dropna().unique()

# Geocode each city: Get lat/lon from OpenWeatherMap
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

# Get 7-day forecast
def get_forecast(lat, lon):
    url = "https://api.openweathermap.org/data/3.0/onecall"
    params = {
        "lat": lat,
        "lon": lon,
        "exclude": "current,minutely,hourly,alerts",
        "units": "metric",
        "appid": api_key
    }
    res = requests.get(url, params=params)
    return res.json()

# Run the forecast ingestion
def fetch_and_store_forecast():
    for city in locations:
        lat, lon = geocode_location(city)
        if lat is None:
            print(f"Geocoding failed: {city}")
            continue

        data = get_forecast(lat, lon)
        daily_forecasts = data.get("daily", [])[:7]  # Limit to 7 days

        for day in daily_forecasts:
            forecast_doc = {
                "headquarters": city,
                "lat": lat,
                "lon": lon,
                "date": datetime.datetime.utcfromtimestamp(day["dt"]).strftime("%Y-%m-%d"),
                "forecast": {
                    "temp_day": day["temp"]["day"],
                    "temp_night": day["temp"]["night"],
                    "wind_speed": day["wind_speed"],
                    "rain": day.get("rain", 0),
                    "snow": day.get("snow", 0),
                    "description": day["weather"][0]["description"]
                },
                "timestamp": datetime.datetime.utcnow(),
                "source": "OpenWeatherMap"
            }

            forecast_col.insert_one(forecast_doc)

        print(f"Forecast stored for: {city}")
        time.sleep(1)  # to avoid hitting rate limits

if __name__ == "__main__":
    fetch_and_store_forecast()
