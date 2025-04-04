# Use official Python image
FROM python:3.10

# Set the working directory inside the container
WORKDIR /app

# Copy everything from your current directory into /app
COPY . .

# Install Python packages
RUN pip install --upgrade pip && pip install -r requirements.txt

# Install additional dependencies with correct package names
RUN pip install --no-cache-dir sentence_transformers neo4j pinecone

# Make sure the MongoDB connection is updated in basic_rag_pipeline.py
RUN grep -l "mongodb://localhost:27018" scripts/04_rag_and_mcp_server/basic_rag_pipeline.py && \
    sed -i 's/mongodb:\/\/localhost:27018/mongodb:\/\/mongodb:27017/g' scripts/04_rag_and_mcp_server/basic_rag_pipeline.py || echo "MongoDB connection string not found or already updated"

# Make sure the Neo4j connection is updated in graph_rag_pipeline.py
RUN grep -l "bolt://localhost:7687" scripts/04_rag_and_mcp_server/graph_rag_pipeline.py && \
    sed -i 's/bolt:\/\/localhost:7687/bolt:\/\/neo4j:7687/g' scripts/04_rag_and_mcp_server/graph_rag_pipeline.py || echo "Neo4j connection string not found or already updated"

# Set PYTHONPATH to include all necessary directories
ENV PYTHONPATH="${PYTHONPATH}:/app:/app/scripts"

# Run your FastAPI server on container start
CMD ["python", "scripts/04_rag_and_mcp_server/mcp_server.py"]