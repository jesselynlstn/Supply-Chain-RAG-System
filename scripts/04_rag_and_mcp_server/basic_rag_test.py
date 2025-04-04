# test_rag.py
from basic_rag_pipeline import rag_pipeline

def test_standard_rag():
    print("Testing standard RAG...")
    try:
        result = rag_pipeline("Where is Microchip located?", top_k=3, debug=True)
        print(f"Response: {result['response']}")
        print("Standard RAG test successful!")
    except Exception as e:
        print(f"Error in standard RAG test: {e}")

if __name__ == "__main__":
    test_standard_rag()
    