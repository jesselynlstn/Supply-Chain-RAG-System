# context_providers.py

from typing import Dict, Any, Optional
import os
import sys
from pathlib import Path

# Updated path handling for Docker environment
current_dir = Path(__file__).parent
project_root = current_dir.parent.parent  # Points to the project root

# Add paths to allow imports
sys.path.append(str(project_root))  # Add project root to path

# Import your implementations
try:
    # Try importing from project root first
    try:
        from basic_rag_pipeline import rag_pipeline
        print("Successfully imported standard RAG pipeline from root")
    except ImportError:
        # If not in root, try importing as if it's in the same directory
        import importlib.util
        
        # Construct the path to basic_rag_pipeline.py in the same directory
        module_path = os.path.join(current_dir, 'basic_rag_pipeline.py')
        
        if os.path.exists(module_path):
            # Use importlib to load the module directly from file path
            spec = importlib.util.spec_from_file_location("basic_rag_pipeline", module_path)
            basic_rag_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(basic_rag_module)
            rag_pipeline = basic_rag_module.rag_pipeline
            print("Successfully imported standard RAG pipeline from scripts")
        else:
            raise ImportError(f"Could not find basic_rag_pipeline.py at {module_path}")
except ImportError as e:
    print(f"Error importing standard RAG pipeline: {e}")
    rag_pipeline = None

try:
    # Try importing from project root first
    try:
        from graph_rag_pipeline import SupplyChainGraphRAG
        print("Successfully imported GraphRAG from root")
    except ImportError:
        # If not in root, try importing as if it's in the same directory
        import importlib.util
        
        # Construct the path to graph_rag_pipeline.py in the same directory
        module_path = os.path.join(current_dir, 'graph_rag_pipeline.py')
        
        if os.path.exists(module_path):
            # Use importlib to load the module directly from file path
            spec = importlib.util.spec_from_file_location("graph_rag_pipeline", module_path)
            graph_rag_module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(graph_rag_module)
            SupplyChainGraphRAG = graph_rag_module.SupplyChainGraphRAG
            print("Successfully imported GraphRAG from scripts")
        else:
            raise ImportError(f"Could not find graph_rag_pipeline.py at {module_path}")
except ImportError as e:
    print(f"Error importing GraphRAG: {e}")
    SupplyChainGraphRAG = None

# SimpleProvider class for fallback
class SimpleProvider:
    """A simple context provider for demonstration"""
    
    def __init__(self, name):
        self.name = name
    
    def get_response(self, query):
        """Return a simple response based on the query"""
        if "weather" in query.lower():
            return f"{self.name} found that the weather is currently sunny."
        elif "price" in query.lower() or "pricing" in query.lower():
            return f"{self.name} found that the price ranges from $5.00 to $10.00."
        elif "inventory" in query.lower() or "stock" in query.lower():
            return f"{self.name} found that there are 250 units in stock."
        elif "microchip" in query.lower() or "location" in query.lower():
            return f"{self.name} found that Microchip is located in Chandler, Arizona, U.S."
        else:
            return f"{self.name} does not have specific information about this query."

# RagProvider class for standard RAG
class RagProvider:
    """Wrapper for the standard RAG pipeline"""
    
    def __init__(self, name="standard_rag"):
        self.name = name
        if rag_pipeline is None:
            print(f"WARNING: Standard RAG pipeline not available for {name}")
    
    def get_response(self, query, top_k=5, additional_context=None):
        if rag_pipeline is None:
            return f"{self.name} implementation is not available"
        
        try:
            print(f"Calling standard RAG pipeline with query: {query}")
            result = rag_pipeline(
                query,
                top_k=top_k,
                debug=False,
            )
            return result.get("response", "No response generated")
        except Exception as e:
            print(f"Error in standard RAG: {e}")
            return f"Error in {self.name}: {str(e)}"

# GraphRagProvider class for GraphRAG
class GraphRagProvider:
    """Wrapper for the GraphRAG implementation"""
    
    def __init__(self, name="graph_rag"):
        self.name = name
        self.graph_rag = None
        
        if SupplyChainGraphRAG is None:
            print(f"WARNING: GraphRAG class not available for {name}")
            return
            
        try:
            # Initialize GraphRAG
            neo4j_password = os.environ.get("NEO4J_PASSWORD")
            if not neo4j_password:
                print("WARNING: NEO4J_PASSWORD environment variable not set")
                return
                
            print(f"Initializing GraphRAG with URI: bolt://neo4j:7687, user: neo4j")
            self.graph_rag = SupplyChainGraphRAG(
                neo4j_uri="bolt://neo4j:7687",  # Use Docker service name
                neo4j_user="neo4j",
                neo4j_password=neo4j_password,
                model="gpt-4"
            )
            print("Successfully initialized GraphRAG")
        except Exception as e:
            print(f"ERROR initializing GraphRAG: {str(e)}")
            self.graph_rag = None
    
    def get_response(self, query, max_context=5, additional_context=None):
        if self.graph_rag is None:
            return f"{self.name} implementation is not available"
        
        try:
            print(f"Calling GraphRAG with query: {query}")
            response = self.graph_rag.generate_response(
                query,
                max_context=max_context,
            )
            return response
        except Exception as e:
            print(f"Error in GraphRAG: {e}")
            return f"Error in {self.name}: {str(e)}"
    
    def close(self):
        if self.graph_rag is not None:
            try:
                self.graph_rag.close()
            except Exception as e:
                print(f"Error closing GraphRAG: {e}")