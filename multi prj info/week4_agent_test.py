"""week4_agent_test.py
Test the LangChain Pandas DataFrame Agent with sample queries.
"""
import sys
from week4_pandas_agent import PandasAgent


def run_agent_tests():
    """Run agent tests with sample queries."""
    print("=" * 80)
    print("Week 4: LangChain Pandas DataFrame Agent Tests")
    print("=" * 80)
    
    # Initialize agent
    csv_path = 'sample_sales_data.csv'
    agent = PandasAgent(csv_path, verbose=False)
    
    print("\nDataframe Info:")
    print(agent.get_dataframe_info())
    
    # Test queries
    test_queries = [
        "How many rows are in the dataset?",
        "What is the mean Revenue?",
        "What columns are in the dataset?",
        "What is the total Units sold?",
        "What is the maximum Revenue?",
        "What is the minimum Revenue?",
    ]
    
    print("\n" + "=" * 80)
    print("Test Results:")
    print("=" * 80)
    
    results = []
    for i, query in enumerate(test_queries, 1):
        print(f"\n[Query {i}] {query}")
        try:
            response = agent.query(query)
            print(f"[Response] {response}")
            results.append({
                "query": query,
                "response": response,
                "status": "SUCCESS"
            })
        except Exception as e:
            print(f"[Error] {e}")
            results.append({
                "query": query,
                "response": str(e),
                "status": "FAILED"
            })
    
    print("\n" + "=" * 80)
    print("Summary:")
    print("=" * 80)
    passed = sum(1 for r in results if r["status"] == "SUCCESS")
    failed = sum(1 for r in results if r["status"] == "FAILED")
    print(f"Passed: {passed}/{len(results)}")
    print(f"Failed: {failed}/{len(results)}")
    
    return results


if __name__ == "__main__":
    results = run_agent_tests()
