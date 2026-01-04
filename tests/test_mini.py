"""
Quick test of the evaluation system with a mini test set.
"""
import os
import sys
import json
from dotenv import load_dotenv

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from test_helpers import calculate_metrics
from evaluate_agent import run_agent_test, run_unit_tests

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY not found")
        return
    
    print("🧪 Running mini evaluation test...\n")
    
    # Load mini test cases
    with open("test_cases_mini.json", "r") as f:
        test_cases = json.load(f)
    
    print(f"📋 Running {len(test_cases)} test cases\n")
    
    results = []
    for test_case in test_cases:
        print(f"Running Test #{test_case['index']}: {test_case['description']}")
        result = run_agent_test(test_case, api_key)
        results.append(result)
        
        status = "✅ PASS" if result["success"] else "❌ FAIL"
        print(f"{status}\n")
    
    metrics = calculate_metrics(results)
    
    print(f"\n📊 Results:")
    print(f"   Total: {metrics['total_tests']}")
    print(f"   Passed: {metrics['passed']}")
    print(f"   Failed: {metrics['failed']}")
    print(f"   Pass Rate: {metrics['pass_rate']:.1f}%")
    
    print("\n✅ Mini evaluation test completed successfully!")

if __name__ == "__main__":
    main()

