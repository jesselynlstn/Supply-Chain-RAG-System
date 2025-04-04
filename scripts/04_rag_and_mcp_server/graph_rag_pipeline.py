#In this file, I extract the SupplyChainGraphRAG class from 04_create_graphrag_query.ipynb

# graphrag_pipeline.py
import os
from typing import List, Dict, Any, Optional
from neo4j import GraphDatabase
import openai
from sentence_transformers import SentenceTransformer
import numpy as np
from dotenv import load_dotenv


# Class from your 04_create_graphrag_query.ipynb

# Load environment variables
load_dotenv()

class SupplyChainGraphRAG:
    def __init__(self, 
                 neo4j_uri="bolt://localhost:7687", 
                 neo4j_user="neo4j", 
                 neo4j_password=None,
                 openai_api_key=None,
                 model="gpt-4"):  # Using GPT-4 as default
        
        # Neo4j connection
        if neo4j_password is None:
            neo4j_password = os.environ.get("NEO4J_PASSWORD")
            if not neo4j_password:
                raise ValueError("Neo4j password not provided and NEO4J_PASSWORD environment variable not set")
        
        self.neo4j_driver = GraphDatabase.driver(
            neo4j_uri, auth=(neo4j_user, neo4j_password)
        )
        
        # OpenAI connection
        if openai_api_key is None:
            openai_api_key = os.environ.get("OPENAI_API_KEY")
            if not openai_api_key:
                raise ValueError("OpenAI API key not provided and OPENAI_API_KEY environment variable not set")
        
        # Store API key directly rather than setting it globally
        self.openai_api_key = openai_api_key
        self.model = model
        
        # Initialize sentence transformer for embeddings
        self.encoder = SentenceTransformer('all-MiniLM-L6-v2')
    
    def close(self):
        """Close Neo4j connection"""
        self.neo4j_driver.close()
    
    def graph_retrieval(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant information from the knowledge graph based on the query
        """
        # 1. Extract entities from the query using OpenAI
        entities = self._extract_entities(query)
        
        # 2. Retrieve context from graph based on entities
        context = []
        
        for entity_type, entity_names in entities.items():
            for name in entity_names:
                if entity_type == "component":
                    context.extend(self._retrieve_component_info(name))
                elif entity_type == "manufacturer":
                    context.extend(self._retrieve_manufacturer_info(name))
                elif entity_type == "seller":
                    context.extend(self._retrieve_seller_info(name))
                elif entity_type == "location":
                    context.extend(self._retrieve_location_info(name))
        
        # 3. If specific entities weren't found or context is empty, do semantic search
        if not context:
            context = self._semantic_search(query, max_results)
        
        return context
        
    def _extract_entities(self, query: str) -> Dict[str, List[str]]:
        """
        Extract entities from the query using OpenAI
        Returns a dictionary of entity types and their values
        """
        prompt = f"""
        Extract entities from the following query about supply chain:
        
        Query: {query}
        
        Extract the following entity types if present:
        - component: Any electronic component like microcontrollers, memory chips, etc.
        - manufacturer: Companies that manufacture components
        - seller: Companies that sell components
        - location: Geographic locations
        
        Format your response as a JSON object with entity types as keys and lists of entity values:
        {{
            "component": ["entity1", "entity2"],
            "manufacturer": ["entity1"],
            "seller": ["entity1"],
            "location": ["entity1", "entity2"]
        }}
        
        Return only the JSON object without any explanation.
        """
        
        # Updated OpenAI API call using the new client format
        client = openai.OpenAI(api_key=self.openai_api_key)
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant that extracts entities from text."},
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )
        
        try:
            import json
            result = json.loads(response.choices[0].message.content)
            return result
        except:
            # Fallback to empty entities if parsing fails
            return {"component": [], "manufacturer": [], "seller": [], "location": []}
    
    def _retrieve_component_info(self, component_name: str) -> List[Dict[str, Any]]:
        """Query graph database for component information"""
        with self.neo4j_driver.session() as session:
            # First try exact match on MPN
            result = session.run("""
                MATCH (c:Component {mpn: $name})-[r1:MANUFACTURED_BY]->(m:Manufacturer)
                OPTIONAL MATCH (c)-[r2:SOLD_BY]->(s:Seller)
                RETURN c, m, s, r1, r2
            """, name=component_name)
            
            records = list(result)
            
            # If no exact match, try fuzzy match on component type or MPN
            if not records:
                result = session.run("""
                    MATCH (c:Component)
                    WHERE c.mpn CONTAINS $name OR c.type CONTAINS $name
                    MATCH (c)-[r1:MANUFACTURED_BY]->(m:Manufacturer)
                    OPTIONAL MATCH (c)-[r2:SOLD_BY]->(s:Seller)
                    RETURN c, m, s, r1, r2
                    LIMIT 5
                """, name=component_name)
                records = list(result)
            
            # Convert Neo4j records to dictionaries
            context = []
            for record in records:
                component = dict(record["c"])
                manufacturer = dict(record["m"])
                seller = dict(record["s"]) if record["s"] else None
                
                item = {
                    "type": "component",
                    "component": component,
                    "manufacturer": manufacturer,
                    "seller": seller
                }
                context.append(item)
            
            return context
    
    def _retrieve_manufacturer_info(self, manufacturer_name: str) -> List[Dict[str, Any]]:
        """Query graph database for manufacturer information"""
        with self.neo4j_driver.session() as session:
            result = session.run("""
                MATCH (m:Manufacturer {name: $name})
                OPTIONAL MATCH (m)-[:LOCATED_IN]->(l:Location)
                OPTIONAL MATCH (c:Component)-[:MANUFACTURED_BY]->(m)
                OPTIONAL MATCH (l)-[:HAS_WEATHER]->(w:Weather)
                OPTIONAL MATCH (l)-[:HAS_ALERT]->(a:Alert)
                RETURN m, l, collect(distinct c) as components, w, a
                LIMIT 5
            """, name=manufacturer_name)
            
            records = list(result)
            
            # If no exact match, try fuzzy match
            if not records:
                result = session.run("""
                    MATCH (m:Manufacturer)
                    WHERE m.name CONTAINS $name
                    OPTIONAL MATCH (m)-[:LOCATED_IN]->(l:Location)
                    OPTIONAL MATCH (c:Component)-[:MANUFACTURED_BY]->(m)
                    OPTIONAL MATCH (l)-[:HAS_WEATHER]->(w:Weather)
                    OPTIONAL MATCH (l)-[:HAS_ALERT]->(a:Alert)
                    RETURN m, l, collect(distinct c) as components, w, a
                    LIMIT 5
                """, name=manufacturer_name)
                records = list(result)
            
            context = []
            for record in records:
                manufacturer = dict(record["m"])
                location = dict(record["l"]) if record["l"] else None
                components = [dict(c) for c in record["components"]]
                weather = dict(record["w"]) if record["w"] else None
                alert = dict(record["a"]) if record["a"] else None
                
                item = {
                    "type": "manufacturer",
                    "manufacturer": manufacturer,
                    "location": location,
                    "components": components,
                    "weather": weather,
                    "alert": alert
                }
                context.append(item)
            
            return context
    
    def _retrieve_seller_info(self, seller_name: str) -> List[Dict[str, Any]]:
        """Query graph database for seller information"""
        with self.neo4j_driver.session() as session:
            result = session.run("""
                MATCH (s:Seller {name: $name})
                OPTIONAL MATCH (s)-[:LOCATED_IN]->(l:Location)
                OPTIONAL MATCH (c:Component)-[r:SOLD_BY]->(s)
                RETURN s, l, collect({component: c, relationship: r}) as products
                LIMIT 5
            """, name=seller_name)
            
            records = list(result)
            
            # If no exact match, try fuzzy match
            if not records:
                result = session.run("""
                    MATCH (s:Seller)
                    WHERE s.name CONTAINS $name
                    OPTIONAL MATCH (s)-[:LOCATED_IN]->(l:Location)
                    OPTIONAL MATCH (c:Component)-[r:SOLD_BY]->(s)
                    RETURN s, l, collect({component: c, relationship: r}) as products
                    LIMIT 5
                """, name=seller_name)
                records = list(result)
            
            context = []
            for record in records:
                seller = dict(record["s"])
                location = dict(record["l"]) if record["l"] else None
                products = []
                
                for p in record["products"]:
                    if p["component"]:
                        component = dict(p["component"])
                        relationship = dict(p["relationship"])
                        products.append({
                            "component": component,
                            "inventory": relationship.get("inventory"),
                            "min_price": relationship.get("min_price"),
                            "bulk_price": relationship.get("bulk_price"),
                            "authorized": relationship.get("authorized")
                        })
                
                item = {
                    "type": "seller",
                    "seller": seller,
                    "location": location,
                    "products": products
                }
                context.append(item)
            
            return context
    
    def _retrieve_location_info(self, location_name: str) -> List[Dict[str, Any]]:
        """Query graph database for location information"""
        with self.neo4j_driver.session() as session:
            result = session.run("""
                MATCH (l:Location {name: $name})
                OPTIONAL MATCH (l)-[:HAS_WEATHER]->(w:Weather)
                OPTIONAL MATCH (l)-[:HAS_FORECAST]->(f:Forecast)
                OPTIONAL MATCH (l)-[:HAS_ALERT]->(a:Alert)
                OPTIONAL MATCH (m:Manufacturer)-[:LOCATED_IN]->(l)
                OPTIONAL MATCH (s:Seller)-[:LOCATED_IN]->(l)
                RETURN l, w, f, a, collect(distinct m) as manufacturers, collect(distinct s) as sellers
                LIMIT 5
            """, name=location_name)
            
            records = list(result)
            
            # If no exact match, try fuzzy match
            if not records:
                result = session.run("""
                    MATCH (l:Location)
                    WHERE l.name CONTAINS $name
                    OPTIONAL MATCH (l)-[:HAS_WEATHER]->(w:Weather)
                    OPTIONAL MATCH (l)-[:HAS_FORECAST]->(f:Forecast)
                    OPTIONAL MATCH (l)-[:HAS_ALERT]->(a:Alert)
                    OPTIONAL MATCH (m:Manufacturer)-[:LOCATED_IN]->(l)
                    OPTIONAL MATCH (s:Seller)-[:LOCATED_IN]->(l)
                    RETURN l, w, f, a, collect(distinct m) as manufacturers, collect(distinct s) as sellers
                    LIMIT 5
                """, name=location_name)
                records = list(result)
            
            context = []
            for record in records:
                location = dict(record["l"])
                weather = dict(record["w"]) if record["w"] else None
                forecast = dict(record["f"]) if record["f"] else None
                alert = dict(record["a"]) if record["a"] else None
                manufacturers = [dict(m) for m in record["manufacturers"]]
                sellers = [dict(s) for s in record["sellers"]]
                
                item = {
                    "type": "location",
                    "location": location,
                    "weather": weather,
                    "forecast": forecast,
                    "alert": alert,
                    "manufacturers": manufacturers,
                    "sellers": sellers
                }
                context.append(item)
            
            return context
    
    def _semantic_search(self, query: str, max_results: int = 5) -> List[Dict[str, Any]]:
        """
        Perform semantic search on the knowledge graph using embeddings
        """
        # 1. Encode the query
        query_embedding = self.encoder.encode(query)
        
        # 2. Get node properties from the graph for embedding comparison
        with self.neo4j_driver.session() as session:
            # Get components
            result = session.run("""
                MATCH (c:Component)-[:MANUFACTURED_BY]->(m:Manufacturer)
                RETURN c.mpn as id, c.type as type, m.name as manufacturer, 'component' as entity_type,
                       c.specs as specs
                LIMIT 100
            """)
            component_nodes = [dict(record) for record in result]
            
            # Get manufacturers with locations
            result = session.run("""
                MATCH (m:Manufacturer)-[:LOCATED_IN]->(l:Location)
                RETURN m.name as id, 'manufacturer' as entity_type, l.name as location
                LIMIT 100
            """)
            manufacturer_nodes = [dict(record) for record in result]
            
            # Get sellers with locations
            result = session.run("""
                MATCH (s:Seller)-[:LOCATED_IN]->(l:Location)
                RETURN s.name as id, 'seller' as entity_type, l.name as location
                LIMIT 100
            """)
            seller_nodes = [dict(record) for record in result]
            
            # Get locations with weather or alerts
            result = session.run("""
                MATCH (l:Location)
                OPTIONAL MATCH (l)-[:HAS_WEATHER]->(w:Weather)
                OPTIONAL MATCH (l)-[:HAS_ALERT]->(a:Alert)
                RETURN l.name as id, 'location' as entity_type, 
                       w.description as weather_desc, a.event as alert_event,
                       a.description as alert_desc
                LIMIT 100
            """)
            location_nodes = [dict(record) for record in result]
        
        # 3. Combine all nodes
        all_nodes = component_nodes + manufacturer_nodes + seller_nodes + location_nodes
        
        # 4. Convert node data to text strings for embedding
        node_texts = []
        for node in all_nodes:
            if node['entity_type'] == 'component':
                text = f"Component {node['id']} of type {node['type']} manufactured by {node['manufacturer']}. "
                if node.get('specs'):
                    text += f"Specifications: {node['specs']}"
            elif node['entity_type'] == 'manufacturer':
                text = f"Manufacturer {node['id']} located in {node.get('location', 'unknown location')}."
            elif node['entity_type'] == 'seller':
                text = f"Seller {node['id']} located in {node.get('location', 'unknown location')}."
            elif node['entity_type'] == 'location':
                text = f"Location {node['id']}. "
                if node.get('weather_desc'):
                    text += f"Weather: {node['weather_desc']}. "
                if node.get('alert_event'):
                    text += f"Alert: {node['alert_event']} - {node.get('alert_desc', '')}."
            node_texts.append(text)
        
        # 5. Encode node texts
        if not node_texts:
            return []
        
        node_embeddings = self.encoder.encode(node_texts)
        
        # 6. Calculate cosine similarity
        similarities = np.dot(node_embeddings, query_embedding) / (
            np.linalg.norm(node_embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        # 7. Get top matches
        top_indices = np.argsort(similarities)[-max_results:][::-1]
        
        # 8. Retrieve detailed information for top matches
        context = []
        for idx in top_indices:
            node = all_nodes[idx]
            
            if node['entity_type'] == 'component':
                context.extend(self._retrieve_component_info(node['id']))
            elif node['entity_type'] == 'manufacturer':
                context.extend(self._retrieve_manufacturer_info(node['id']))
            elif node['entity_type'] == 'seller':
                context.extend(self._retrieve_seller_info(node['id']))
            elif node['entity_type'] == 'location':
                context.extend(self._retrieve_location_info(node['id']))
        
        return context
    
    def generate_response(self, query: str, max_context: int = 5) -> str:
        """
        Generate a response to the query using GraphRAG approach
        """
        # 1. Retrieve relevant context from the knowledge graph
        context = self.graph_retrieval(query, max_context)
        
        # 2. Format context for the LLM prompt
        formatted_context = self.format_context(context)
        
        # 3. Generate response using OpenAI
        prompt = f"""
        You are a supply chain intelligence assistant with access to a knowledge graph about electronic components, manufacturers, sellers, locations, and weather conditions.
        
        Based on the following information from the knowledge graph, please answer the user's question:
        
        USER QUESTION: {query}
        
        KNOWLEDGE GRAPH INFORMATION:
        {formatted_context}
        
        Please provide a detailed and accurate answer based on the provided information. If the information doesn't contain what's needed to answer the question, say so clearly.
        """
        
        # Updated OpenAI API call using the new client format
        client = openai.OpenAI(api_key=self.openai_api_key)
        response = client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are a supply chain intelligence assistant with access to a knowledge graph."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3
        )
        
        return response.choices[0].message.content

    def format_context(self, context_items: List[Dict[str, Any]], max_items: int = 3, max_tokens: int = 4000) -> str:
        """
        Format context items for inclusion in the prompt with token limiting
    
        Args:
            context_items: List of context items to format
            max_items: Maximum number of items to include
            max_tokens: Approximate token limit to stay under
        """
        if not context_items:
            return "No relevant information found in the knowledge graph."
    
        # Limit number of items
        context_items = context_items[:max_items]
    
        formatted_context = ""
        token_count = 0
    
        # Simple approximation: 1 token ≈ 4 characters
        def approx_tokens(text):
            return len(text) // 4
    
        for idx, item in enumerate(context_items):
            item_context = f"--- ITEM {idx+1} ---\n"
        
            if item['type'] == 'component':
                component = item['component']
                manufacturer = item['manufacturer']
                seller = item.get('seller')
            
                item_context += f"Component: {component.get('mpn', 'Unknown MPN')}\n"
                item_context += f"Type: {component.get('type', 'Unknown type')}\n"
                # Only include specs if they're not too long
                specs = component.get('specs', 'N/A')
                if len(specs) > 100:
                    specs = specs[:100] + "... (truncated)"
                item_context += f"Specifications: {specs}\n"
                item_context += f"Manufacturer: {manufacturer.get('name', 'Unknown')}\n"
            
                if seller:
                    item_context += f"Seller: {seller.get('name', 'Unknown')}\n"
            
            elif item['type'] == 'manufacturer':
                manufacturer = item['manufacturer']
                location = item.get('location')
                components = item.get('components', [])
                weather = item.get('weather')
                alert = item.get('alert')
            
                item_context += f"Manufacturer: {manufacturer.get('name', 'Unknown')}\n"
            
                if location:
                    item_context += f"Location: {location.get('name', 'Unknown')}\n"
            
                # Limit the number of components listed
                if components:
                    component_list = [c.get('mpn', 'Unknown') for c in components[:5]]
                    if len(components) > 5:
                        component_list.append("... and more")
                    item_context += f"Components: {', '.join(component_list)}\n"
            
                if weather:
                    item_context += f"Weather: {weather.get('description', 'Unknown')}, Temperature: {weather.get('temperature', 'Unknown')}\n"
            
                if alert:
                    item_context += f"Alert: {alert.get('event', 'Unknown')} - {alert.get('description', '')}\n"
            
            elif item['type'] == 'seller':
                seller = item['seller']
                location = item.get('location')
                products = item.get('products', [])
            
                item_context += f"Seller: {seller.get('name', 'Unknown')}\n"
            
                if location:
                    item_context += f"Location: {location.get('name', 'Unknown')}\n"
            
                # Limit the number of products listed
                if products:
                    item_context += "Products:\n"
                    for i, p in enumerate(products[:3]):  # Only show up to 3 products
                        if token_count + approx_tokens(item_context) > max_tokens:
                            item_context += "  ... (more products available but not shown due to size constraints)\n"
                            break
                        component = p.get('component', {})
                        item_context += f"  - {component.get('mpn', 'Unknown')}, Type: {component.get('type', 'Unknown')}\n"
                        item_context += f"    Inventory: {p.get('inventory', 'Unknown')}, Price range: {p.get('min_price', 'Unknown')} - {p.get('bulk_price', 'Unknown')}\n"
                
                    if len(products) > 3:
                        item_context += f"  ... and {len(products) - 3} more products\n"
            
            elif item['type'] == 'location':
                location = item['location']
                weather = item.get('weather')
                forecast = item.get('forecast')
                alert = item.get('alert')
                manufacturers = item.get('manufacturers', [])
                sellers = item.get('sellers', [])
            
                item_context += f"Location: {location.get('name', 'Unknown')}\n"
            
                if weather:
                    item_context += f"Weather: {weather.get('description', 'Unknown')}, Temperature: {weather.get('temperature', 'Unknown')}\n"
            
                if forecast:
                    item_context += f"Forecast: {forecast.get('description', 'Unknown')}, Temp Range: {forecast.get('temp_night', 'Unknown')} - {forecast.get('temp_day', 'Unknown')}\n"
            
                if alert:
                    item_context += f"Alert: {alert.get('event', 'Unknown')} - {alert.get('description', '')}\n"
            
                # Limit the manufacturers and sellers listed
                if manufacturers:
                    mfr_list = [m.get('name', 'Unknown') for m in manufacturers[:5]]
                    if len(manufacturers) > 5:
                        mfr_list.append(f"... and {len(manufacturers) - 5} more")
                    item_context += f"Manufacturers: {', '.join(mfr_list)}\n"
            
                if sellers:
                    seller_list = [s.get('name', 'Unknown') for s in sellers[:5]]
                    if len(sellers) > 5:
                        seller_list.append(f"... and {len(sellers) - 5} more")
                    item_context += f"Sellers: {', '.join(seller_list)}\n"
        
            # Check if adding this item would exceed our token limit
            if token_count + approx_tokens(item_context) > max_tokens:
                formatted_context += "\n... (additional information truncated to stay within token limits)"
                break
                
            formatted_context += item_context + "\n"
            token_count += approx_tokens(item_context)
    
        return formatted_context  