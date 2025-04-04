# run_ragas_evaluation.py

import argparse
import json
import os
import sys
from typing import Dict, List, Any, Optional
import pandas as pd
from dotenv import load_dotenv


import sys
import os
from pathlib import Path

# Get the current directory
current_dir = Path(__file__).parent.absolute()
# Get the parent directory (04_rag_and_mcp_server) 
#to allow this module to recognise the module ''basic_rag_pipeline' and 'graph_rag_pipeline'
parent_dir = current_dir.parent
# Add the parent directory to sys.path
sys.path.append(str(parent_dir))

# Load environment variables
load_dotenv()

# Set up command line arguments
parser = argparse.ArgumentParser(description="Run RAGAS evaluation on RAG systems")
parser.add_argument("--system", choices=["standard", "graph", "both"], default="both",
                    help="Which RAG system to evaluate")
parser.add_argument("--dataset", default="supply_chain_test_dataset.json",
                    help="Path to test dataset JSON file")
parser.add_argument("--metrics", nargs="+", 
                    default=["context_relevance", "answer_relevance", "faithfulness", "answer_correctness"],
                    help="Metrics to evaluate")
parser.add_argument("--report", default="rag_evaluation_report.md",
                    help="Path to save the evaluation report")
parser.add_argument("--verbose", action="store_true",
                    help="Print verbose output")

def main():
    """Main function to run RAGAS evaluation"""
    args = parser.parse_args()
    
    # Import the necessary modules
    try:
        from ragas_evaluator import RAGASEvaluator
        from supply_chain_test_dataset import load_test_dataset
        from compare_rag_implementations import compare_rag_systems, generate_comprehensive_report
    except ImportError as e:
        print(f"Error importing required modules: {e}")
        print("Make sure you have the following files in the current directory:")
        print("  - ragas_evaluator.py")
        print("  - supply_chain_test_dataset.py")
        print("  - compare_rag_implementations.py")
        sys.exit(1)
    
    # Load test dataset
    print(f"Loading test dataset from {args.dataset}...")
    try:
        test_dataset = load_test_dataset(args.dataset)
        print(f"Loaded {len(test_dataset)} test cases")
    except Exception as e:
        print(f"Error loading test dataset: {e}")
        sys.exit(1)
    
    # Create RAGAS evaluator
    try:
        evaluator = RAGASEvaluator()
    except Exception as e:
        print(f"Error creating RAGAS evaluator: {e}")
        print("Make sure you have set the OPENAI_API_KEY environment variable")
        sys.exit(1)
    
    # Evaluate Standard RAG if requested
    if args.system in ["standard", "both"]:
        print("\nEvaluating Standard RAG...")
        try:
            from basic_rag_pipeline import rag_pipeline
            
            # Evaluate
            print("Running evaluation...")
            results = evaluator.evaluate_rag_pipeline(
                test_dataset=test_dataset,
                rag_function=rag_pipeline,
                metrics=args.metrics,
                verbose=args.verbose
            )
            
            # Print results
            print("\nStandard RAG Evaluation Results:")
            print(json.dumps(results["average_scores"], indent=2))
            
            # Save detailed results
            with open("standard_rag_evaluation.json", "w") as f:
                json.dump(results, f, indent=2)
            
            print(f"Detailed results saved to standard_rag_evaluation.json")
            
        except Exception as e:
            print(f"Error evaluating Standard RAG: {e}")
    
    # Evaluate Graph RAG if requested
    if args.system in ["graph", "both"]:
        print("\nEvaluating Graph RAG...")
        try:
            from graph_rag_pipeline import SupplyChainGraphRAG
            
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
            
            # Evaluate
            print("Running evaluation...")
            results = evaluator.evaluate_rag_pipeline(
                test_dataset=test_dataset,
                rag_function=graph_rag_func,
                metrics=args.metrics,
                verbose=args.verbose
            )
            
            # Print results
            print("\nGraph RAG Evaluation Results:")
            print(json.dumps(results["average_scores"], indent=2))
            
            # Save detailed results
            with open("graph_rag_evaluation.json", "w") as f:
                json.dump(results, f, indent=2)
            
            print(f"Detailed results saved to graph_rag_evaluation.json")
            
            # Close the GraphRAG connection
            graph_rag.close()
            
        except Exception as e:
            print(f"Error evaluating Graph RAG: {e}")
    
    # Compare systems if both were evaluated
    if args.system == "both":
        print("\nComparing RAG Systems...")
        try:
            compare_rag_systems()
            generate_comprehensive_report()
            print(f"Comprehensive report saved to {args.report}")
        except Exception as e:
            print(f"Error comparing RAG systems: {e}")
    
    print("\nEvaluation complete!")

if __name__ == "__main__":
    main()