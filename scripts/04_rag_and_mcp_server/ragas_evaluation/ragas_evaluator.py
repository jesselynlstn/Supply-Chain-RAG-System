# ragas_evaluator.py

import json
import os
from typing import Dict, List, Any, Optional, Tuple
import pandas as pd
from tqdm import tqdm
import openai
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class RAGASEvaluator:
    """
    RAGAS - Retrieval Augmented Generation Assessment System
    
    Evaluates RAG pipelines on various metrics:
    - Context Relevance: How relevant are the retrieved documents to the query
    - Answer Relevance: How relevant is the generated answer to the query
    - Faithfulness: Does the answer rely only on the retrieved context
    - Answer Correctness: Is the answer factually correct based on ground truth
    """
    
    def __init__(self, openai_model="gpt-4"):
        """Initialize the evaluator"""
        # Initialize OpenAI client
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        if not self.openai_api_key:
            raise ValueError("OpenAI API key not found in environment variables")
        
        self.client = OpenAI(api_key=self.openai_api_key)
        self.model = openai_model
        
    def evaluate_rag_pipeline(self, 
                             test_dataset: List[Dict[str, Any]], 
                             rag_function: callable,
                             metrics: List[str] = ["context_relevance", "answer_relevance", 
                                                 "faithfulness", "answer_correctness"],
                             verbose: bool = True) -> Dict[str, Any]:
        """
        Evaluate a RAG pipeline on a test dataset
        
        Args:
            test_dataset: List of test cases with query, expected_answer, and other fields
            rag_function: Function that takes a query and returns a dictionary with 
                          "context" and "response" fields
            metrics: List of metrics to evaluate
            verbose: Whether to print progress
            
        Returns:
            Dictionary with evaluation results
        """
        results = []
        
        if verbose:
            print(f"Evaluating RAG pipeline on {len(test_dataset)} test cases...")
            iterator = tqdm(test_dataset)
        else:
            iterator = test_dataset
            
        for test_case in iterator:
            query = test_case["query"]
            expected_answer = test_case.get("expected_answer", None)
            
            # Run the RAG pipeline
            rag_result = rag_function(query)
            context = rag_result.get("context", "")
            response = rag_result.get("response", "")
            
            # Calculate metrics
            metrics_results = {}
            
            if "context_relevance" in metrics:
                metrics_results["context_relevance"] = self.evaluate_context_relevance(
                    query, context)
                
            if "answer_relevance" in metrics:
                metrics_results["answer_relevance"] = self.evaluate_answer_relevance(
                    query, response)
                
            if "faithfulness" in metrics:
                metrics_results["faithfulness"] = self.evaluate_faithfulness(
                    context, response)
                
            if "answer_correctness" in metrics and expected_answer:
                metrics_results["answer_correctness"] = self.evaluate_answer_correctness(
                    response, expected_answer)
                
            results.append({
                "query": query,
                "context": context,
                "response": response,
                "expected_answer": expected_answer,
                "metrics": metrics_results
            })
            
        # Calculate average scores
        avg_scores = {}
        for metric in metrics:
            scores = [r["metrics"].get(metric, 0) for r in results if metric in r["metrics"]]
            if scores:
                avg_scores[metric] = sum(scores) / len(scores)
            else:
                avg_scores[metric] = 0
                
        return {
            "results": results,
            "average_scores": avg_scores
        }
    
    def evaluate_context_relevance(self, query: str, context: str) -> float:
        """
        Evaluate how relevant the retrieved context is to the query
        
        Args:
            query: User query
            context: Retrieved context
            
        Returns:
            Float score between 0 and 1
        """
        prompt = f"""
        You are evaluating the relevance of retrieved context to a query in a RAG system.
        
        Query: {query}
        
        Retrieved Context:
        {context}
        
        On a scale of 0 to 1, how relevant is the retrieved context to the query?
        0 = Not relevant at all
        0.5 = Somewhat relevant
        1 = Highly relevant and comprehensive
        
        Provide a single numerical score between 0 and 1, and explain your reasoning.
        
        Score and explanation:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert evaluator of RAG systems."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        text = response.choices[0].message.content
        score = self._extract_score(text)
        return score
    
    def evaluate_answer_relevance(self, query: str, answer: str) -> float:
        """
        Evaluate how relevant the generated answer is to the query
        
        Args:
            query: User query
            answer: Generated answer
            
        Returns:
            Float score between 0 and 1
        """
        prompt = f"""
        You are evaluating the relevance of a generated answer to a query in a RAG system.
        
        Query: {query}
        
        Generated Answer:
        {answer}
        
        On a scale of 0 to 1, how relevant is the generated answer to the query?
        0 = Not relevant at all, doesn't address the query
        0.5 = Somewhat relevant, addresses parts of the query
        1 = Highly relevant, directly addresses the query completely
        
        Provide a single numerical score between 0 and 1, and explain your reasoning.
        
        Score and explanation:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert evaluator of RAG systems."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        text = response.choices[0].message.content
        score = self._extract_score(text)
        return score
    
    def evaluate_faithfulness(self, context: str, answer: str) -> float:
        """
        Evaluate how faithful the answer is to the provided context
        
        Args:
            context: Retrieved context
            answer: Generated answer
            
        Returns:
            Float score between 0 and 1
        """
        prompt = f"""
        You are evaluating the faithfulness of a generated answer to the retrieved context in a RAG system.
        Faithfulness means the answer only contains information that can be derived from the provided context.
        
        Retrieved Context:
        {context}
        
        Generated Answer:
        {answer}
        
        On a scale of 0 to 1, how faithful is the generated answer to the retrieved context?
        0 = Not faithful at all, contains significant information not in the context
        0.5 = Somewhat faithful, contains some information not in the context
        1 = Completely faithful, only contains information from the context
        
        Provide a single numerical score between 0 and 1, and explain your reasoning.
        
        Score and explanation:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert evaluator of RAG systems."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        text = response.choices[0].message.content
        score = self._extract_score(text)
        return score
    
    def evaluate_answer_correctness(self, answer: str, expected_answer: str) -> float:
        """
        Evaluate how correct the answer is compared to the expected answer
        
        Args:
            answer: Generated answer
            expected_answer: Expected answer (ground truth)
            
        Returns:
            Float score between 0 and 1
        """
        prompt = f"""
        You are evaluating the correctness of a generated answer compared to an expected answer (ground truth).
        
        Generated Answer:
        {answer}
        
        Expected Answer (Ground Truth):
        {expected_answer}
        
        On a scale of 0 to 1, how correct is the generated answer compared to the expected answer?
        0 = Completely incorrect, contradicts the ground truth
        0.5 = Partially correct, some information matches but some is missing or incorrect
        1 = Completely correct, contains all the correct information
        
        Focus on factual correctness, not phrasing differences.
        
        Provide a single numerical score between 0 and 1, and explain your reasoning.
        
        Score and explanation:
        """
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": "You are an expert evaluator of RAG systems."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        text = response.choices[0].message.content
        score = self._extract_score(text)
        return score
    
    def _extract_score(self, text: str) -> float:
        """Extract numerical score from evaluator's explanation"""
        try:
            # Look for a number between 0 and 1 in the text
            import re
            matches = re.findall(r"(?:score|rating)[^\d]*(0\.\d+|1\.0|1|0)", text.lower())
            
            if matches:
                return float(matches[0])
            
            # As a fallback, try to find any decimal between 0 and 1
            matches = re.findall(r"(0\.\d+|1\.0|1|0)", text)
            if matches:
                return float(matches[0])
            
            # Default score if no match found
            return 0.5
        except:
            return 0.5

# Sample test dataset
def create_sample_test_dataset():
    """Create a sample test dataset"""
    return [
        {
            "query": "Where is Microchip located?",
            "expected_answer": "Microchip Technology Inc. is headquartered in Chandler, Arizona, U.S."
        },
        {
            "query": "What is the pricing for AT32UC3B1256-AUT microcontrollers?",
            "expected_answer": "The AT32UC3B1256-AUT microcontroller starts at $4.00 for quantities of 1+ with bulk pricing of $7.24 per unit for quantities of 250+."
        },
        {
            "query": "How much inventory of memory chips is available?",
            "expected_answer": "Memory Chip 47L16-I/ST by Microchip: Arrow Electronics has 104 units, Newark has 356 units and Onlinecomponents.com has 1000 units. Memory Chip 23K640-I/SN by Microchip: Mouser has 181 units and Microchip has 500 units. Memory Chip 25200BV-1/SN by Microchip: Arrow Electronics has 256 units, Rochester Electronics has 500 units, and Verical has 3653 units. Memory Chip 93C74AN-I/SN by Microchip: Arrow Electronics has 522 units, Newark has 84 units, and Onlinecomponents.com has 800 units. Memory Chip 25LV010A-I/P by Microchip: Arrow Electronics has 201 units and Mouser has 402 units."
        }
    ]

# Example usage
def evaluate_standard_rag():
    """Evaluate the standard RAG pipeline"""
    from basic_rag_pipeline import rag_pipeline
    
    # Create test dataset
    test_dataset = create_sample_test_dataset()
    
    # Create evaluator
    evaluator = RAGASEvaluator()
    
    # Evaluate
    results = evaluator.evaluate_rag_pipeline(
        test_dataset=test_dataset,
        rag_function=rag_pipeline,
        metrics=["context_relevance", "answer_relevance", "faithfulness", "answer_correctness"]
    )
    
    # Print results
    print("\nEvaluation Results:")
    print(json.dumps(results["average_scores"], indent=2))
    
    # Save detailed results
    with open("standard_rag_evaluation.json", "w") as f:
        json.dump(results, f, indent=2)
    
    print(f"Detailed results saved to standard_rag_evaluation.json")

def evaluate_graph_rag():
    """Evaluate the graph RAG pipeline"""
    # Import and initialize the GraphRAG system
    from graph_rag_pipeline import SupplyChainGraphRAG
    
    try:
        graph_rag = SupplyChainGraphRAG()
        
        # Wrapper function to match expected interface
        def graph_rag_func(query):
            response = graph_rag.generate_response(query)
            # Get context from the knowledge graph
            context = graph_rag.graph_retrieval(query)
            # Format context for human readability
            formatted_context = graph_rag.format_context(context)
            
            return {
                "response": response,
                "context": formatted_context
            }
        
        # Create test dataset
        test_dataset = create_sample_test_dataset()
        
        # Create evaluator
        evaluator = RAGASEvaluator()
        
        # Evaluate
        results = evaluator.evaluate_rag_pipeline(
            test_dataset=test_dataset,
            rag_function=graph_rag_func,
            metrics=["context_relevance", "answer_relevance", "faithfulness", "answer_correctness"]
        )
        
        # Print results
        print("\nEvaluation Results:")
        print(json.dumps(results["average_scores"], indent=2))
        
        # Save detailed results
        with open("graph_rag_evaluation.json", "w") as f:
            json.dump(results, f, indent=2)
        
        print(f"Detailed results saved to graph_rag_evaluation.json")
        
        # Close the GraphRAG connection
        graph_rag.close()
        
    except Exception as e:
        print(f"Error evaluating GraphRAG: {e}")

if __name__ == "__main__":
    print("Evaluating RAG Systems...")
    
    try:
        print("\nEvaluating Standard RAG Pipeline:")
        evaluate_standard_rag()
    except Exception as e:
        print(f"Error evaluating Standard RAG: {e}")
    
    try:
        print("\nEvaluating Graph RAG Pipeline:")
        evaluate_graph_rag()
    except Exception as e:
        print(f"Error evaluating Graph RAG: {e}")