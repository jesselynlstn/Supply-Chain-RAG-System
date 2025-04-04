# Supply Chain Resilience – Data Engineering Project

A comprehensive system for enhancing Large Language Models with supply chain data using both Retrieval-Augmented Generation (RAG) and Knowledge Graph techniques.

## Overview

This project implements an advanced enterprise-grade system that enables context-aware querying of semiconductor supply chain data. It combines traditional RAG approaches with graph-based retrieval to provide intelligent, factual responses about components, manufacturers, weather impacts, and supply chain risks.

Key features:
- ETL pipeline for diverse supply chain data sources
- Vector-based retrieval using Pinecone and OpenAI embeddings
- Knowledge graph implementation in Neo4j
- Model Context Protocol (MCP) server for unified query access
- Standard RAG and GraphRAG implementations
- Docker containerisation for easy deployment

## Architecture

The system follows a modular architecture with four key layers:
1. **Data Ingestion Layer**: Extract data from multiple sources (APIs, web scraping)
2. **Data Processing Layer**: Clean and organise data for retrieval
3. **Retrieval Layer**: Implement vector similarity and graph-based retrieval
4. **LLM Query Interface**: Handle user queries using OpenAI's models

## Components

## 🚀 Project Structure

# 📦 Supply Chain Resilience – Data Engineering Project

This project develops a resilient, scalable data engineering pipeline that uses **LLM-powered Retrieval-Augmented Generation (RAG)** and **Monte Carlo Protocol (MCP)** to assess semiconductor supply chain risks. It demonstrates best practices in ingestion, processing, embedding, evaluation, and deployment using modular scripts, Docker, Git, and automation tools.

---

## 🧱 Architecture Overview

The system follows a modular 4-layer architecture:

1. **Data Ingestion Layer** – Collects multi-source data via APIs, web scraping, and files
2. **Data Processing Layer** – Cleans, structures, and stores data (JSON/CSV)
3. **Retrieval Layer** – Builds a vector index and knowledge graph (RAG)
4. **LLM/MCP Interface Layer** – Supports querying via OpenAI and scenario simulations

---

## Project Structure

```bash
SUPPLY_CHAIN_RESILIENCE/
│
├── data/                              # Input/output data
│   ├── raw/                           # Raw files (CSV, JSON from Nexar, APIs, scraping)
│   └── processed/                     # Cleaned structured data (for retrieval)
│
├── scripts/                           # All core scripts & notebooks
│   ├── 01_data_extraction/           # Ingestion & scraping from APIs
│   │   ├── ingest_components_and_company/
│   │   ├── ingest_weather/
│   │   └── ingest_relevant_news/
│   ├── 02_data_cleaning/             # ETL pipelines in Pandas & PySpark
│   ├── 03_rag_implementation/        # Embedding + querying with vector search & graph RAG
│   └── 04_rag_and_mcp_server/        # MCP server, client testing, and LLM interaction
│       └── ragas_evaluation/         # RAG evaluation metrics and reports
│
├── src/                               # Optional core modules
├── tests/                             # Unit tests
│
├── .env                               # Environment variables (excluded from Git) 
├── requirements.txt                   # Python dependencies
├── docker-compose.yml                # Container configuration
├── Dockerfile                         # Docker Image configuration
├── Makefile                           # Automation commands
└── README.md                          # Project documentation


### 01_data_extraction - ingest_components_and_company
- `ingest_nexar_data.py`: Component metadata via Nexar API
- `ingest_company_profiles.py`: Company profiles from Wikipedia

### 01_data_extraction - ingest_relevant_news
- `scrape_news_auto.py`: News articles related to supply chain disruptions
- `export_news_to_csv.py`: downloaded to data/raw to keep as backup

### 01_data_extraction - ingest_weather
- `ingest_current_weather_data.py` :  Fetches real-time weather data using OpenWeatherMap's Current Weather API.
- `ingest_weather_alerts.py` :  Retrieves active weather alerts that could impact transportation or logistics hubs
- `ingest_weather forecasts.py`:  Pulls 7 days weather forecasts for key company sites. 
- `export_mongoweather_to_csv.py`: downloaded to data/raw to keep as backup



### 02_data_cleaning - ETL Pipeline
- `ETL_pandas.ipynb`: Main ETL pipeline using pandas
- `ETL_pyspark.ipynb`: Scalable ETL pipeline using PySpark

### 03_rag_implementation notebook (first trial)
- `01_embed_and_store_vectors.ipynb`:  Embeds semiconductor metadata and stores vector representations in Pinecone.
- `02_create_basic_rag_query.ipynb`: Demonstrates basic RAG query using embedded vectors and OpenAI LLM.
- `03_designing_knowledge_graph_schema.ipynb`: Designs a Neo4j graph schema for representing suppliers, components, and weather dependencies
- `04_create_graphrag_query.ipynb` : Combines graph-based retrieval with LLMs, forming a prototype GraphRAG system.


### 04_rag_and_mcp_server: 
- `basic_rag_pipeline.py`: Modularised standard RAG implementation using Pinecone and OpenAI.
- `graph_rag_pipeline.py`: Implements GraphRAG using Neo4j for structured supplier-component relationships.
- `context_providers.py`: Abstraction layer for selecting and injecting context into LLM prompts.
- `mcp_server.py`: FastAPI-based MCP (Model Context Protocol) server to simulate supply chain disruption scenarios.

### Testing
- `basic_rag_test.py`: Test the standard RAG implementation
- `graph_rag_test.py`: Test the GraphRAG implementation
- `test_client.py`: Test the MCP server API


### ragas_evaluation

- `ragas_evaluator.py`: Defines RAGAS evaluation logic and scoring.
- `supply_chain_test_dataset.py`: Creates a structured dataset of test queries and expected answers.
- `compare_rag_implementations.py`: Executes both RAG systems and stores outputs for evaluation.
- `run_ragas_evaluation.py`: Runs RAGAS evaluation pipelines for both Standard RAG and GraphRAG systems.
- `standard_rag_evaluation.json`, `graph_rag_evaluation.json`: Contain the raw evaluation results per query.
- `rag_evaluation_report.md`: A detailed comparison report of both RAG systems.



## Setup Instructions

###Option 1: Docker Setup

1. Clone this repository

```bash
git clone https://github.com/yourusername/supply-chain-intelligence.git
cd supply-chain-intelligence
```

2. Create `.env` file with `env.template`

Copy the sample file and fill in your secrets:
```bash
cp .env.template .env
```

3. Build and Start Docker Containers:

```bash
docker-compose build
docker-compose up -d
```

4. Access the MCP server API:
- Swagger UI: http://localhost:8000/docs
- API endpoint: http://localhost:8000/query

5. To stop the container:
```bash
docker-compose down
```

###Option 2: Manual Installation


#### Prerequisites
- Python 3.8+
- MongoDB
- Neo4j
- OpenAI API key
- Pinecone API key
- Nexar (Octopart) API key
- OpenWeatherMap API key

#### Installation

1. Clone this repository:
```bash
git clone https://github.com/yourusername/supply-chain-intelligence.git
cd supply-chain-intelligence
```

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (use `.env template` file):

Copy the sample file and fill in your secrets:
```bash
cp .env.template .env


4. Start MongoDB and Neo4j:
```bash
# Example Docker commands
docker run -d -p 27018:27017 --name mongodb mongo
docker run -d -p 7474:7474 -p 7687:7687 --name neo4j neo4j:latest
```

#### Data Pipeline Execution

1. Run data collection scripts:
```bash
python scripts/ingest_nexar_data.py
python scripts/ingest_company_profiles.py
python scripts/ingest_current_weather_data.py
python scripts/ingest_weather_forecasts.py
python scripts/ingest_weather_alerts.py
python scripts/scrape_news_auto.py
```

2. Process the collected data:
```bash
# Using the Jupyter notebooks
jupyter notebook notebooks/ETL_pandas.ipynb
# or for scalable processing
jupyter notebook notebooks/ETL_pyspark.ipynb
```

3. Generate and store embeddings:
```bash
jupyter notebook notebooks/01_embed_and_store_vectors.ipynb
```

4. Build the knowledge graph:
```bash
jupyter notebook notebooks/03_designing_knowledge_graph_schema.ipynb
```

### Using the System

#### Running the MCP Server

Start the FastAPI server:
```bash
uvicorn mcp_server:app --host 0.0.0.0 --port 8000
```

#### Making Queries

The MCP server exposes a REST API for queries:

```bash
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{
       "query": "What is the weather like for manufacturers in Arizona?",
       "providers": ["standard_rag", "graph_rag"],
       "integrate_responses": true
     }'
```

Or use the test client:
```bash
python test_client.py
```

