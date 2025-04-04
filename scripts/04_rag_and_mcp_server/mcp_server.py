# mcp_server.py

import os
import sys
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
import openai
from pathlib import Path

# Fix the import path for Docker
current_dir = Path(__file__).parent
# Add the current directory to path to find context_providers
sys.path.append(str(current_dir))

# Import providers from the same directory
try:
    from context_providers import SimpleProvider, RagProvider, GraphRagProvider
    print("Successfully imported providers")
except ImportError as e:
    print(f"Error importing providers: {e}")
    sys.exit(1)  # Exit if we can't import essential modules

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(title="Supply Chain MCP Server")

# Initialize providers (start with simple providers first)
try:
    # First try to initialize actual providers
    standard_rag_provider = RagProvider()
    graph_rag_provider = GraphRagProvider()
    
    # If they didn't initialize properly, fall back to simple providers
    if hasattr(standard_rag_provider, 'get_response') and 'not available' in standard_rag_provider.get_response("test"):
        print("Falling back to SimpleProvider for standard_rag")
        standard_rag_provider = SimpleProvider("SimpleRAG")
        
    if hasattr(graph_rag_provider, 'get_response') and 'not available' in graph_rag_provider.get_response("test"):
        print("Falling back to SimpleProvider for graph_rag")
        graph_rag_provider = SimpleProvider("SimpleGraph")
        
except Exception as e:
    print(f"Error initializing providers: {e}")
    print("Falling back to simple providers")
    standard_rag_provider = SimpleProvider("SimpleRAG")
    graph_rag_provider = SimpleProvider("SimpleGraph")

# Define request and response models
class QueryRequest(BaseModel):
    query: str
    providers: List[str] = ["standard_rag", "graph_rag"]
    max_results: int = 5
    integrate_responses: bool = True

class QueryResponse(BaseModel):
    query: str
    responses: Dict[str, Any]
    integrated_response: Optional[str] = None

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """
    Process a query using specified context providers
    """
    responses = {}
    
    # Get responses from providers
    if "standard_rag" in request.providers:
        responses["standard_rag"] = standard_rag_provider.get_response(request.query)
    
    if "graph_rag" in request.providers:
        responses["graph_rag"] = graph_rag_provider.get_response(request.query)
    
    # Generate integrated response if requested
    integrated_response = None
    if request.integrate_responses and len(responses) > 0:
        try:
            integrated_response = integrate_responses(request.query, responses)
        except Exception as e:
            integrated_response = f"Integration failed: {e}"
    
    return QueryResponse(
        query=request.query,
        responses=responses,
        integrated_response=integrated_response
    )

def integrate_responses(query: str, responses: Dict[str, str]) -> str:
    """
    Integrate responses from multiple providers
    For now, just use a simple combination approach
    """
    if not responses:
        return "No responses available from any context provider."
    
    # If we only have one response, return it
    if len(responses) == 1:
        provider, response = next(iter(responses.items()))
        if response and isinstance(response, str) and response.startswith("Error"):
            return f"No valid responses available. {response}"
        return response
    
    # For simplicity, prioritize graph_rag if available
    if "graph_rag" in responses and responses["graph_rag"] and not (
        isinstance(responses["graph_rag"], str) and responses["graph_rag"].startswith("Error")
    ):
        return responses["graph_rag"]
    
    # Fall back to standard_rag
    if "standard_rag" in responses and responses["standard_rag"] and not (
        isinstance(responses["standard_rag"], str) and responses["standard_rag"].startswith("Error")
    ):
        return responses["standard_rag"]
    
    # If all else fails, return a combination
    combined = "Combined response:\n\n"
    for provider, response in responses.items():
        if response and not (isinstance(response, str) and response.startswith("Error")):
            combined += f"From {provider}: {response}\n\n"
    if combined == "Combined response:\n\n":
        return "No valid responses available from any context provider."
    
    return combined

# Add a health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# Cleanup on server shutdown
@app.on_event("shutdown")
def shutdown_event():
    if isinstance(graph_rag_provider, GraphRagProvider):
        graph_rag_provider.close()

if __name__ == "__main__":
    # Run the server
    uvicorn.run("mcp_server:app", host="0.0.0.0", port=8000, reload=True)