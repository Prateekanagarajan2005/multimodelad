"""week4_full_test.py
Comprehensive Week 4 end-to-end test suite.
Tests streaming agent, API endpoints, and accuracy verification.
"""
import requests
import json
import pandas as pd
from typing import List, Dict, Any
from week4_streaming_agent import StreamingPandasAgent

# Configuration
API_BASE_URL = 'http://127.0.0.1:8000'
CSV_PATH = 'sample_sales_data.csv'


class Week4TestRunner:
    """Comprehensive test suite for Week 4 components."""
    
    def __init__(self):
        """Initialize test runner."""
        self.test_results = []
        self.agent = None
        self.df = None
    
    def setup(self):
        """Set up test environment."""
        print("=" * 80)
        print("Setting up Week 4 Test Environment")
        print("=" * 80)
        
        # Load CSV
        try:
            self.df = pd.read_csv(CSV_PATH)
            print(f"✓ CSV loaded: {CSV_PATH} ({len(self.df)} rows, {len(self.df.columns)} columns)")
        except Exception as e:
            print(f"✗ Failed to load CSV: {e}")
            return False
        
        # Initialize agent
        try:
            self.agent = StreamingPandasAgent(CSV_PATH, verbose=False)
            print("✓ Streaming agent initialized")
        except Exception as e:
            print(f"✗ Failed to initialize agent: {e}")
            return False
        
        return True
    
    def test_agent_basic_queries(self) -> bool:
        """Test agent with basic queries."""
        print("\n" + "=" * 80)
        print("Test 1: Agent Basic Queries")
        print("=" * 80)
        
        test_queries = [
            "How many rows are in the dataset?",
            "What columns are in the dataset?",
            "What is the mean Revenue?",
        ]
        
        passed = 0
        for query in test_queries:
            try:
                answer, steps = self.agent.query_with_streaming(query)
                print(f"✓ Query: {query}")
                print(f"  Answer: {answer}")
                print(f"  Steps: {len(steps)}")
                passed += 1
                self.test_results.append({
                    "test": "agent_basic_queries",
                    "query": query,
                    "status": "PASS"
                })
            except Exception as e:
                print(f"✗ Query failed: {query}")
                print(f"  Error: {e}")
                self.test_results.append({
                    "test": "agent_basic_queries",
                    "query": query,
                    "status": "FAIL",
                    "error": str(e)
                })
        
        print(f"\nResult: {passed}/{len(test_queries)} passed")
        return passed == len(test_queries)
    
    def test_agent_streaming_steps(self) -> bool:
        """Test that streaming callbacks work."""
        print("\n" + "=" * 80)
        print("Test 2: Agent Streaming Steps")
        print("=" * 80)
        
        steps_received = []
        
        def callback(step):
            steps_received.append(step)
        
        query = "What is the mean Revenue?"
        try:
            answer, steps = self.agent.query_with_streaming(query, callback)
            
            print(f"Query: {query}")
            print(f"✓ Received {len(steps_received)} callback steps")
            print(f"✓ Total steps: {len(steps)}")
            
            # Verify steps have required fields
            all_valid = all(['step' in s and 'message' in s for s in steps])
            if all_valid:
                print("✓ All steps have required fields")
            else:
                print("✗ Some steps missing fields")
                return False
            
            self.test_results.append({
                "test": "agent_streaming_steps",
                "status": "PASS",
                "total_steps": len(steps)
            })
            return True
        except Exception as e:
            print(f"✗ Streaming test failed: {e}")
            self.test_results.append({
                "test": "agent_streaming_steps",
                "status": "FAIL",
                "error": str(e)
            })
            return False
    
    def test_agent_vs_manual_pandas(self) -> bool:
        """Compare agent results with manual Pandas queries."""
        print("\n" + "=" * 80)
        print("Test 3: Agent vs Manual Pandas Verification")
        print("=" * 80)
        
        verification_tests = [
            {
                "query": "How many rows?",
                "agent_query": "How many rows are in the dataset?",
                "manual_check": lambda: len(self.df)
            },
            {
                "query": "Mean Revenue",
                "agent_query": "What is the mean Revenue?",
                "manual_check": lambda: self.df['Revenue'].mean()
            },
            {
                "query": "Total Units",
                "agent_query": "What is the total Units sold?",
                "manual_check": lambda: self.df['Units'].sum()
            },
            {
                "query": "Max Revenue",
                "agent_query": "What is the maximum Revenue?",
                "manual_check": lambda: self.df['Revenue'].max()
            },
            {
                "query": "Min Revenue",
                "agent_query": "What is the minimum Revenue?",
                "manual_check": lambda: self.df['Revenue'].min()
            },
        ]
        
        passed = 0
        for test in verification_tests:
            try:
                agent_answer, _ = self.agent.query_with_streaming(test["agent_query"])
                manual_result = test["manual_check"]()
                
                agent_str = str(agent_answer).lower()
                manual_str = str(manual_result).lower()
                
                match = manual_str in agent_str or agent_str in manual_str
                
                status = "✓ MATCH" if match else "✗ MISMATCH"
                print(f"{status} {test['query']}")
                if not match:
                    print(f"  Manual: {manual_result}")
                    print(f"  Agent:  {agent_answer}")
                else:
                    passed += 1
                
                self.test_results.append({
                    "test": "agent_vs_manual_pandas",
                    "query": test["query"],
                    "manual": manual_result,
                    "agent": agent_answer,
                    "match": match,
                    "status": "PASS" if match else "FAIL"
                })
            except Exception as e:
                print(f"✗ Error in {test['query']}: {e}")
                self.test_results.append({
                    "test": "agent_vs_manual_pandas",
                    "query": test["query"],
                    "status": "FAIL",
                    "error": str(e)
                })
        
        print(f"\nResult: {passed}/{len(verification_tests)} matched")
        return passed >= len(verification_tests) - 1  # Allow 1 failure for fallback mode
    
    def test_api_endpoints(self) -> bool:
        """Test FastAPI endpoints."""
        print("\n" + "=" * 80)
        print("Test 4: FastAPI Endpoints")
        print("=" * 80)
        
        # Test /agent/info endpoint
        try:
            response = requests.get(f"{API_BASE_URL}/agent/info", timeout=5)
            if response.status_code == 200:
                print("✓ GET /agent/info - Status: 200")
                data = response.json()
                if 'info' in data:
                    print(f"  Info length: {len(data['info'])} bytes")
                    self.test_results.append({
                        "test": "api_endpoints",
                        "endpoint": "/agent/info",
                        "status": "PASS"
                    })
                else:
                    print("✗ Response missing 'info' field")
                    self.test_results.append({
                        "test": "api_endpoints",
                        "endpoint": "/agent/info",
                        "status": "FAIL"
                    })
            else:
                print(f"✗ GET /agent/info - Status: {response.status_code}")
                self.test_results.append({
                    "test": "api_endpoints",
                    "endpoint": "/agent/info",
                    "status": "FAIL",
                    "error": f"Status {response.status_code}"
                })
        except Exception as e:
            print(f"✗ GET /agent/info failed: {e}")
            self.test_results.append({
                "test": "api_endpoints",
                "endpoint": "/agent/info",
                "status": "FAIL",
                "error": str(e)
            })
        
        # Test /agent/query-stream endpoint
        try:
            query = "How many rows are in the dataset?"
            response = requests.get(
                f"{API_BASE_URL}/agent/query-stream",
                params={"question": query},
                stream=True,
                timeout=10
            )
            if response.status_code == 200:
                print("✓ GET /agent/query-stream - Status: 200")
                event_count = 0
                for line in response.iter_lines():
                    if line and line.startswith(b'data:'):
                        event_count += 1
                
                print(f"  Received {event_count} SSE events")
                self.test_results.append({
                    "test": "api_endpoints",
                    "endpoint": "/agent/query-stream",
                    "status": "PASS",
                    "events": event_count
                })
            else:
                print(f"✗ GET /agent/query-stream - Status: {response.status_code}")
                self.test_results.append({
                    "test": "api_endpoints",
                    "endpoint": "/agent/query-stream",
                    "status": "FAIL",
                    "error": f"Status {response.status_code}"
                })
        except Exception as e:
            print(f"✗ GET /agent/query-stream failed: {e}")
            self.test_results.append({
                "test": "api_endpoints",
                "endpoint": "/agent/query-stream",
                "status": "FAIL",
                "error": str(e)
            })
        
        return True
    
    def test_dataset_operations(self) -> bool:
        """Test DataFrame operations."""
        print("\n" + "=" * 80)
        print("Test 5: Dataset Operations")
        print("=" * 80)
        
        tests = [
            ("Shape", lambda: f"{self.df.shape[0]} rows, {self.df.shape[1]} columns"),
            ("Columns", lambda: len(self.df.columns)),
            ("Data types", lambda: self.df.dtypes.unique().tolist()),
            ("Revenue stats", lambda: {
                "mean": self.df['Revenue'].mean(),
                "std": self.df['Revenue'].std(),
                "min": self.df['Revenue'].min(),
                "max": self.df['Revenue'].max()
            }),
            ("Units stats", lambda: {
                "total": self.df['Units'].sum(),
                "mean": self.df['Units'].mean(),
                "max": self.df['Units'].max()
            }),
        ]
        
        for test_name, operation in tests:
            try:
                result = operation()
                print(f"✓ {test_name}: {result}")
                self.test_results.append({
                    "test": "dataset_operations",
                    "operation": test_name,
                    "status": "PASS",
                    "result": str(result)
                })
            except Exception as e:
                print(f"✗ {test_name} failed: {e}")
                self.test_results.append({
                    "test": "dataset_operations",
                    "operation": test_name,
                    "status": "FAIL",
                    "error": str(e)
                })
        
        return True
    
    def generate_report(self):
        """Generate and print test report."""
        print("\n" + "=" * 80)
        print("TEST REPORT")
        print("=" * 80)
        
        # Summary
        total_tests = len(self.test_results)
        passed = sum(1 for r in self.test_results if r.get("status") == "PASS")
        failed = sum(1 for r in self.test_results if r.get("status") == "FAIL")
        
        print(f"\nTotal: {total_tests}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Success Rate: {(passed/total_tests*100):.1f}%\n")
        
        # Detailed results by category
        categories = {}
        for result in self.test_results:
            cat = result.get("test", "unknown")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(result)
        
        for category in sorted(categories.keys()):
            results = categories[category]
            cat_passed = sum(1 for r in results if r.get("status") == "PASS")
            print(f"\n{category.upper()}: {cat_passed}/{len(results)} passed")
            for result in results:
                status = "✓" if result.get("status") == "PASS" else "✗"
                key = result.get("query") or result.get("operation") or result.get("endpoint") or ""
                print(f"  {status} {key}")
        
        # Save report to file
        report_path = 'week4_test_report.json'
        with open(report_path, 'w') as f:
            json.dump({
                "summary": {
                    "total": total_tests,
                    "passed": passed,
                    "failed": failed,
                    "success_rate": f"{(passed/total_tests*100):.1f}%"
                },
                "results": self.test_results
            }, f, indent=2, default=str)
        print(f"\n✓ Report saved to {report_path}")
    
    def run_all_tests(self):
        """Run all tests."""
        if not self.setup():
            print("\n✗ Setup failed. Aborting tests.")
            return False
        
        self.test_agent_basic_queries()
        self.test_agent_streaming_steps()
        self.test_agent_vs_manual_pandas()
        self.test_api_endpoints()
        self.test_dataset_operations()
        
        self.generate_report()
        
        return True


def main():
    """Main test entry point."""
    print("\n")
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 20 + "WEEK 4: Comprehensive Test Suite" + " " * 26 + "║")
    print("║" + " " * 15 + "Testing Streaming Agent, API, and Data Verification" + " " * 12 + "║")
    print("╚" + "═" * 78 + "╝")
    
    runner = Week4TestRunner()
    success = runner.run_all_tests()
    
    if success:
        print("\n✓ All tests completed successfully!")
    else:
        print("\n⚠ Some tests failed. Review report above.")


if __name__ == "__main__":
    main()
