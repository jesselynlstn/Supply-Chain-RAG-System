import pandas as pd
from pymongo import MongoClient

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain"]
news_col = db["news"]

# Fetch all documents
news_docs = list(news_col.find())

# Convert to DataFrame
df = pd.DataFrame(news_docs)

# Drop MongoDB _id if it exists
if "_id" in df.columns:
    df.drop(columns=["_id"], inplace=True)

# Preview top 3
print("\n Previewing 3 news articles:")
print(df[["title", "publish_date", "topic", "url"]].head(3))

# Export to CSV
output_path = "data/raw/news_articles.csv"
df.to_csv(output_path, index=False)
print(f"\n Exported {len(df)} news articles to {output_path}")
