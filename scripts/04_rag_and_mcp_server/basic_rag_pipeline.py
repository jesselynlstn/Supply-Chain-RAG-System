# basic_rag_pipeline.py

#I will extract key functions: rag_pipeline from 02_create_basic_rag_query.ipynb into proper python modules:
# this is because all my RAG implementations are in Jupyter notebooks, which aren't directly importable by Python.
import os
from openai import OpenAI
import pinecone
from datetime import datetime

# Load environment variables and initialize connections
from dotenv import load_dotenv 
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Initialize Pinecone
pc = pinecone.Pinecone(api_key=os.getenv("PINECONE_API_KEY"), environment=os.getenv("PINECONE_ENVIRONMENT"))
index = pc.Index(os.getenv("PINECONE_INDEX"))

# Initialize MongoDB (if needed for context assembly)
from pymongo import MongoClient
# mongo_client = MongoClient("mongodb://localhost:27018")
# Change TO:
mongo_client = MongoClient("mongodb://mongodb:27017")
db = mongo_client["supply_chain"]

# Function from the 02_create_basic_rag_query.ipynb

# 1. Query Processing
def query_vector_store(query_text, top_k=5, filter=None):
    """
    Convert a text query to embedding and query Pinecone
    
    Args:
        query_text (str): The query text
        top_k (int): Number of results to return
        filter (dict): Optional filter for metadata
        
    Returns:
        dict: Query results from Pinecone
    """
    # Generate embedding for the query
    response = client.embeddings.create(
        input=[query_text],
        model="text-embedding-ada-002"
    )
    query_embedding = response.data[0].embedding
    
    # Query Pinecone
    query_results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        filter=filter
    )
    
    return query_results

#2. Context Assembly
def assemble_context(results, max_tokens=3500):
    """
    Assemble retrieved documents into a context for the LLM
    
    Args:
        results (dict): Pinecone query results
        max_tokens (int): Maximum token limit for context
        
    Returns:
        str: Formatted context
    """
    context_parts = []
    estimated_tokens = 0
    
    for match in results['matches']:
        # Extract metadata
        metadata = match.metadata
        collection = metadata.get('collection', 'unknown')
        original_id = metadata.get('original_id')
        score = match.score
        
        # Format context based on collection type
        context_part = f"[Document from {collection}, relevance: {score:.2f}]\n"
        
        if 'microcontroller' in collection or 'memory_chip' in collection or 'capacitor' in collection:
            context_part += f"Component: {metadata.get('component_type', '')} | "
            context_part += f"Manufacturer: {metadata.get('manufacturer', '')} | "
            context_part += f"MPN: {metadata.get('mpn', '')}\n"
        
        elif collection == 'company_info_cleaned':
            context_part += f"Company: {metadata.get('company_name', '')} | "
            context_part += f"HQ: {metadata.get('headquarters', '')}\n"
            
        elif 'weather' in collection:
            context_part += f"Location: {metadata.get('location', '')} | "
            context_part += f"Time: {metadata.get('timestamp', '')}\n"
            
        elif collection == 'news_cleaned':
            context_part += f"Title: {metadata.get('title', '')} | "
            context_part += f"Date: {metadata.get('publish_date', '')} | "
            context_part += f"Topic: {metadata.get('topic', '')}\n"
        
        # Get the full document text from MongoDB
        text = "No content available"
        if original_id:
            try:
                from bson.objectid import ObjectId
                doc = db[collection].find_one({"_id": ObjectId(original_id)})
                if doc:
                    text = doc.get("text", "")
            except Exception as e:
                text = f"Error retrieving document: {str(e)}"
                
        # Add the text content
        context_part += f"\nContent: {text[:1000]}...\n" if len(text) > 1000 else f"\nContent: {text}\n"
        context_part += "-" * 50 + "\n"
        
        # Check if this would exceed token limit
        estimated_new_tokens = len(context_part) // 4  # rough estimate
        if estimated_tokens + estimated_new_tokens > max_tokens:
            context_parts.append("... (additional context omitted due to length constraints) ...")
            break
            
        context_parts.append(context_part)
        estimated_tokens += estimated_new_tokens
    
    return "\n".join(context_parts)


# 3. Response Generation
def generate_response(query, context, model="gpt-4"):
    """
    Generate a response using RAG
    
    Args:
        query (str): User query
        context (str): Assembled context
        model (str): OpenAI model to use
        
    Returns:
        str: Generated response
    """
    # Create prompt with context
    prompt = f"""
    You are a supply chain intelligence assistant. Using ONLY the information provided in the context below, answer the user's question.
    If you don't know the answer based on the provided information, say so.
    Include relevant details from the context such as part numbers, prices, weather conditions, or news that impact the supply chain.
    
    CONTEXT:
    {context}
    
    USER QUESTION:
    {query}
    
    ANSWER:
    """
    
    # Generate response with OpenAI
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": "You are a helpful supply chain intelligence assistant."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.5,
        max_tokens=1000
    )
    
    return response.choices[0].message.content


#Complete RAG pipeline
def rag_pipeline(query, top_k=10, filter=None, model="gpt-4", debug=True):
    """
    End-to-end RAG pipeline
    
    Args:
        query (str): User query
        top_k (int): Number of results to retrieve
        filter (dict): Optional filter for metadata
        model (str): OpenAI model to use
        debug (bool): Whether to print debug information
        
    Returns:
        dict: Results including query, context, and response
    """
    # Query Processing
    results = query_vector_store(query, top_k=top_k, filter=filter)
    
    # Debug: Print retrieved documents
   # Debug: Print retrieved documents
    if debug:
        print("Retrieved documents:")
        for i, match in enumerate(results['matches']):
            collection = match.metadata.get('collection', 'unknown') if hasattr(match, 'metadata') else 'unknown'
            score = match.score if hasattr(match, 'score') else 0
            print(f"{i+1}. Score: {score:.4f}, Collection: {collection}")
        
            # Safely try multiple ways to access the text content
            text = None
            if hasattr(match, 'metadata') and 'text' in match.metadata:
                text = match.metadata['text']
            elif hasattr(match, 'text'):
                text = match.text
            elif hasattr(match, 'values'):
                text = str(match.values)
            else:
                text = str(match)
            
            if text:
                print(f"   Content snippet: {text[:100]}...")
    
    # Context Assembly
    context = assemble_context(results)
    
    # Response Generation
    response = generate_response(query, context, model=model)
    
    return {
        "query": query,
        "results": results,
        "context": context,
        "response": response
    }