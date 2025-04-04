# test_graphrag.py
from graph_rag_pipeline import SupplyChainGraphRAG

def test_graph_rag():
    print("Testing GraphRAG...")
    try:
        graph_rag = SupplyChainGraphRAG()
        response = graph_rag.generate_response("Where is Microchip located?")
        print(f"Response: {response}")
        print("GraphRAG test successful!")
        graph_rag.close()
    except Exception as e:
        print(f"Error in GraphRAG test: {e}")

if __name__ == "__main__":
    test_graph_rag()