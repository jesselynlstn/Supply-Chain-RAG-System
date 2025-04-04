# compare_rag_implementations.py

import json
import os
import pandas as pd
import matplotlib.pyplot as plt
from typing import Dict, List, Any
from ragas_evaluator import RAGASEvaluator, create_sample_test_dataset

def load_evaluation_results(filepath: str) -> Dict[str, Any]:
    """Load evaluation results from a JSON file"""
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Results file not found: {filepath}")
        return {"average_scores": {}, "results": []}

def compare_rag_systems():
    """Compare different RAG implementations"""
    # Load evaluation results
    standard_rag_results = load_evaluation_results("standard_rag_evaluation.json")
    graph_rag_results = load_evaluation_results("graph_rag_evaluation.json")
    
    # Create comparison dataframe
    systems = ["Standard RAG", "Graph RAG"]
    metrics = ["context_relevance", "answer_relevance", "faithfulness", "answer_correctness"]
    
    data = {
        "Standard RAG": standard_rag_results["average_scores"],
        "Graph RAG": graph_rag_results["average_scores"]
    }
    
    # Convert to DataFrame for easy comparison
    df = pd.DataFrame(data).T
    
    # Sort columns for consistent display
    if not df.empty and len(df.columns) > 0:
        df = df[sorted(df.columns)]
    
    # Print comparison table
    print("\nRAG Systems Comparison:")
    print(df.to_string())
    
    # Calculate overall scores (average of all metrics)
    if not df.empty:
        df["overall_score"] = df.mean(axis=1)
        print("\nOverall Scores:")
        print(df["overall_score"].to_string())
    
    # Create visualizations
    if not df.empty and len(df.columns) > 0:
        # Bar chart comparing metrics across systems
        ax = df.plot(kind="bar", figsize=(10, 6), alpha=0.7)
        plt.title("RAG Systems Performance Comparison")
        plt.ylabel("Score (0-1)")
        plt.ylim(0, 1.1)
        plt.grid(axis="y", linestyle="--", alpha=0.7)
        plt.legend(title="Metrics")
        plt.tight_layout()
        plt.savefig("rag_comparison.png")
        print("\nComparison chart saved to rag_comparison.png")
    
    # Detailed per-query analysis
    print("\nDetailed Analysis by Query:")
    
    # Get all queries from both systems
    queries = set()
    for results in [standard_rag_results, graph_rag_results]:
        for item in results.get("results", []):
            queries.add(item.get("query", ""))
    
    # Build query-level comparison
    query_data = {}
    
    # Process standard RAG results
    for item in standard_rag_results.get("results", []):
        query = item.get("query", "")
        if query not in query_data:
            query_data[query] = {"Standard RAG": {}, "Graph RAG": {}}
        query_data[query]["Standard RAG"] = item.get("metrics", {})
    
    # Process graph RAG results
    for item in graph_rag_results.get("results", []):
        query = item.get("query", "")
        if query not in query_data:
            query_data[query] = {"Standard RAG": {}, "Graph RAG": {}}
        query_data[query]["Graph RAG"] = item.get("metrics", {})
    
    # Print per-query results
    for query, systems_metrics in query_data.items():
        print(f"\nQuery: {query}")
        query_df = pd.DataFrame(systems_metrics).T
        print(query_df.to_string())
    
    return df

def generate_comprehensive_report():
    """Generate a comprehensive report of the RAG evaluation"""
    # Load evaluation results
    standard_rag_results = load_evaluation_results("standard_rag_evaluation.json")
    graph_rag_results = load_evaluation_results("graph_rag_evaluation.json")
    
    # Create report
    report = "# RAG Systems Evaluation Report\n\n"
    
    # Overall scores
    report += "## Overall Performance\n\n"
    
    # Create comparison dataframe
    comparison_data = {
        "Standard RAG": standard_rag_results["average_scores"],
        "Graph RAG": graph_rag_results["average_scores"]
    }
    
    # Convert to DataFrame for easy comparison
    df = pd.DataFrame(comparison_data).T
    
    # Sort columns for consistent display
    if not df.empty and len(df.columns) > 0:
        df = df[sorted(df.columns)]
        df["overall_score"] = df.mean(axis=1)
        
        # Add to report
        report += "### Metric Averages\n\n"
        report += df.to_markdown() + "\n\n"
        
        # Determine the best system
        best_system = df["overall_score"].idxmax()
        report += f"The best performing system is **{best_system}** with an overall score of {df.loc[best_system, 'overall_score']:.2f}.\n\n"
    
    # Per-query analysis
    report += "## Per-Query Analysis\n\n"
    
    # Get all queries from both systems
    queries = set()
    for results in [standard_rag_results, graph_rag_results]:
        for item in results.get("results", []):
            queries.add(item.get("query", ""))
    
    # Build query-level comparison
    for query in queries:
        report += f"### Query: {query}\n\n"
        
        # Get results for each system
        standard_query_result = next((item for item in standard_rag_results.get("results", []) if item.get("query") == query), None)
        graph_query_result = next((item for item in graph_rag_results.get("results", []) if item.get("query") == query), None)
        
        if standard_query_result and graph_query_result:
            # Responses
            report += "#### Standard RAG Response:\n"
            report += f"```\n{standard_query_result.get('response', 'No response')}\n```\n\n"
            
            report += "#### Graph RAG Response:\n"
            report += f"```\n{graph_query_result.get('response', 'No response')}\n```\n\n"
            
            # Expected answer if available
            if "expected_answer" in standard_query_result:
                report += "#### Expected Answer:\n"
                report += f"```\n{standard_query_result.get('expected_answer', 'No expected answer')}\n```\n\n"
            
            # Metrics comparison
            report += "#### Metrics Comparison:\n\n"
            
            metrics_data = {
                "Standard RAG": standard_query_result.get("metrics", {}),
                "Graph RAG": graph_query_result.get("metrics", {})
            }
            
            metrics_df = pd.DataFrame(metrics_data).T
            report += metrics_df.to_markdown() + "\n\n"
            
            # Determine winner for this query
            if not metrics_df.empty:
                metrics_df["avg"] = metrics_df.mean(axis=1)
                winner = metrics_df["avg"].idxmax()
                report += f"For this query, **{winner}** performs better with an average score of {metrics_df.loc[winner, 'avg']:.2f}.\n\n"
        
        report += "---\n\n"
    
    # Recommendations
    report += "## Recommendations\n\n"
    
    if not df.empty:
        # Analyze strengths and weaknesses
        standard_strengths = []
        graph_strengths = []
        
        for metric in df.columns:
            if metric == "overall_score":
                continue
                
            if df.loc["Standard RAG", metric] > df.loc["Graph RAG", metric]:
                standard_strengths.append(metric)
            else:
                graph_strengths.append(metric)
        
        # Generate recommendations
        report += "### Strengths and Weaknesses\n\n"
        
        if standard_strengths:
            report += f"**Standard RAG Strengths**: {', '.join(standard_strengths)}\n\n"
        
        if graph_strengths:
            report += f"**Graph RAG Strengths**: {', '.join(graph_strengths)}\n\n"
        
        # Overall recommendation
        report += "### Recommended System\n\n"
        
        if df.loc["Standard RAG", "overall_score"] > df.loc["Graph RAG", "overall_score"]:
            report += "Based on the evaluation, the **Standard RAG** system is recommended for general use as it scored higher overall.\n\n"
        elif df.loc["Graph RAG", "overall_score"] > df.loc["Standard RAG", "overall_score"]:
            report += "Based on the evaluation, the **Graph RAG** system is recommended for general use as it scored higher overall.\n\n"
        else:
            report += "Both systems performed equally well overall. Consider using **Graph RAG** for relationship-heavy queries and **Standard RAG** for general information retrieval.\n\n"
    
    # Save report
    with open("rag_evaluation_report.md", "w") as f:
        f.write(report)
    
    print(f"Comprehensive report saved to rag_evaluation_report.md")

if __name__ == "__main__":
    print("Comparing RAG Implementations...")
    
    # Run comparison
    results_df = compare_rag_systems()
    
    # Generate comprehensive report
    if not results_df.empty:
        generate_comprehensive_report()