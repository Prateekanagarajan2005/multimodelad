"""week4_manual_verification.py
Manual Pandas verification for agent accuracy testing.
Runs the same queries manually and compares results with agent output.
"""
import pandas as pd
from week4_pandas_agent import PandasAgent


def run_manual_pandas_tests():
    """Execute manual Pandas operations for verification."""
    print("=" * 80)
    print("Week 4: Manual Pandas Verification")
    print("=" * 80)
    
    csv_path = 'sample_sales_data.csv'
    df = pd.read_csv(csv_path)
    
    print("\nDataFrame Summary:")
    print(f"Shape: {df.shape}")
    print(f"\nFirst 5 rows:\n{df.head()}")
    
    # Manual operations
    manual_results = {
        "How many rows are in the dataset?": len(df),
        "What is the mean Revenue?": df['Revenue'].mean(),
        "What columns are in the dataset?": list(df.columns),
        "What is the total Units sold?": df['Units'].sum(),
        "What is the maximum Revenue?": df['Revenue'].max(),
        "What is the minimum Revenue?": df['Revenue'].min(),
    }
    
    print("\n" + "=" * 80)
    print("Manual Pandas Results:")
    print("=" * 80)
    
    for query, result in manual_results.items():
        print(f"\n[Query] {query}")
        print(f"[Result] {result}")
    
    return manual_results, df


def compare_agent_vs_manual():
    """Compare agent results with manual Pandas results."""
    print("\n" + "=" * 80)
    print("Agent vs. Manual Verification:")
    print("=" * 80)
    
    # Get manual results
    manual_results, df = run_manual_pandas_tests()
    
    # Get agent results
    print("\n\nRunning Agent Queries...")
    agent = PandasAgent('sample_sales_data.csv', verbose=False)
    
    test_results = []
    for query, manual_result in manual_results.items():
        print(f"\n[Query] {query}")
        
        # Agent response
        try:
            agent_response = agent.query(query)
            print(f"[Agent] {agent_response}")
        except Exception as e:
            agent_response = f"ERROR: {e}"
            print(f"[Agent] {agent_response}")
        
        # Manual result
        print(f"[Manual] {manual_result}")
        
        # Simple matching logic (case-insensitive substring match or value match)
        agent_response_str = str(agent_response).lower()
        manual_result_str = str(manual_result).lower()
        
        match = manual_result_str in agent_response_str or agent_response_str in manual_result_str
        
        status = "✓ MATCH" if match else "✗ MISMATCH"
        print(f"[Status] {status}")
        
        test_results.append({
            "query": query,
            "manual": manual_result,
            "agent": agent_response,
            "match": match
        })
    
    # Summary
    print("\n" + "=" * 80)
    print("Accuracy Summary:")
    print("=" * 80)
    
    matches = sum(1 for r in test_results if r["match"])
    total = len(test_results)
    accuracy = (matches / total) * 100 if total > 0 else 0
    
    print(f"Matched Results: {matches}/{total}")
    print(f"Accuracy: {accuracy:.1f}%")
    
    # Detailed report
    print("\nDetailed Report:")
    for r in test_results:
        status = "✓" if r["match"] else "✗"
        print(f"{status} {r['query']}")
        if not r["match"]:
            print(f"  Manual:  {r['manual']}")
            print(f"  Agent:   {r['agent']}")
    
    return test_results


if __name__ == "__main__":
    compare_agent_vs_manual()
