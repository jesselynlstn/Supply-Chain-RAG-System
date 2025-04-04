import datetime
from pymongo import MongoClient
from newspaper import Article
from googlesearch import search

# MongoDB connection
client = MongoClient("mongodb://localhost:27017/")
db = client["supply_chain"]
news_col = db["news"]

# Define search topics (broad enough for RAG)
topics = [
    "semiconductor supply chain risks",
    "chip export restrictions",
    "geopolitical impact on semiconductor industry",
    "semiconductor act updates",
    "semiconductor tariff news",
    "rare earth export ban",
    "US China tech war",
    "semiconductor fab construction delays",
    "supply chain resilience semiconductor",
    "semiconductor industry AI integration",
    "semiconductor water usage crisis",
    "TSMC export halt",
    "semiconductor legislation 2025",
    "semiconductor trade war"
]

# Limit per topic (keep total < 100)
MAX_RESULTS = 5

def article_exists(url):
    return news_col.count_documents({"url": url}) > 0

# Main loop: search + extract
for topic in topics:
    print(f"\n Searching: {topic}")
    results = search(topic, num_results=MAX_RESULTS)

    for url in results:
        if article_exists(url):
            print(f" Already in DB: {url}")
            continue

        try:
            article = Article(url)
            article.download()
            article.parse()

            publish_date = article.publish_date

            # Skip if too old (before 2020)
            if publish_date and publish_date.year < 2020:
                print(f" Skipping old article ({publish_date.year}): {url}")
                continue

            doc = {
                "topic": topic,
                "title": article.title,
                "text": article.text,
                "publish_date": publish_date.isoformat() if publish_date else None,
                "url": url,
                "timestamp": datetime.datetime.utcnow()
            }

            news_col.insert_one(doc)
            print(f" Stored: {article.title}")

        except Exception as e:
            print(f" Failed: {url}\n   Reason: {e}")