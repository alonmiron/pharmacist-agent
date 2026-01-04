"""
Main evaluation script for the Pharmacy Agent.
Runs integration tests, unit tests, LLM judging, and generates comprehensive reports.
"""
import os
import sys
import json
import subprocess
import openai
from typing import List, Dict, Any
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.agent import SYSTEM_PROMPT, TOOL_MAP
from backend.tools import TOOLS
from test_helpers import (
    extract_tool_calls,
    compare_tool_args,
    judge_response,
    format_conversation,
    calculate_metrics,
    generate_markdown_report,
    generate_html_report
)

# Load environment variables
load_dotenv()


def run_agent_test(test_case: Dict[str, Any], api_key: str) -> Dict[str, Any]:
    """
    Run a single test case through the agent.
    
    Args:
        test_case: Test case dictionary
        api_key: OpenAI API key
    
    Returns:
        Dictionary with test results
    """
    print(f"\n{'='*80}")
    print(f"Running Test #{test_case['index']}: {test_case['description']}")
    print(f"{'='*80}")
    
    # Initialize conversation with system prompt
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": test_case["input"]}
    ]
    
    client = openai.OpenAI(api_key=api_key)
    
    agent_response_text = ""
    tool_calls_made = []
    max_iterations = 10  # Prevent infinite loops
    iteration = 0
    
    try:
        while iteration < max_iterations:
            iteration += 1
            
            # Call OpenAI API
            response = client.chat.completions.create(
                model="gpt-5",
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                reasoning_effort="low"
            )
            
            message = response.choices[0].message
            
            # Collect response content
            if message.content:
                agent_response_text += message.content
            
            # Check for tool calls
            if message.tool_calls:
                # Add assistant message with tool calls to history
                messages.append({
                    "role": "assistant",
                    "content": message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": "function",
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments
                            }
                        }
                        for tc in message.tool_calls
                    ]
                })
                
                # Execute tool calls
                for tc in message.tool_calls:
                    tool_name = tc.function.name
                    tool_args_str = tc.function.arguments
                    
                    print(f"  🔧 Tool Call: {tool_name}({tool_args_str})")
                    
                    try:
                        tool_args = json.loads(tool_args_str)
                        tool_calls_made.append({
                            "name": tool_name,
                            "arguments": tool_args
                        })
                        
                        # Execute the tool
                        tool_func = TOOL_MAP.get(tool_name)
                        if tool_func:
                            result = tool_func(**tool_args)
                        else:
                            result = {"error": f"Tool {tool_name} not found"}
                        
                        # Add tool result to messages
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": tool_name,
                            "content": json.dumps(result)
                        })
                        
                    except Exception as e:
                        print(f"  ❌ Tool execution error: {str(e)}")
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": tool_name,
                            "content": json.dumps({"error": str(e)})
                        })
                
                # Continue loop to get final response
                continue
            
            else:
                # No tool calls, final response received
                if message.content:
                    messages.append({
                        "role": "assistant",
                        "content": message.content
                    })
                break
        
        print(f"  💬 Agent Response: {agent_response_text[:200]}...")
        
    except Exception as e:
        print(f"  ❌ Error running agent: {str(e)}")
        agent_response_text = f"ERROR: {str(e)}"
    
    # Extract actual tool calls
    actual_tool_names = [tc["name"] for tc in tool_calls_made]
    
    # Validate tools
    expected_tools = test_case.get("expected_tools", [])
    tools_match = set(actual_tool_names) == set(expected_tools)
    
    # Validate tool arguments
    tool_args_match = None
    tool_args_explanation = ""
    
    if expected_tools and test_case.get("expected_args"):
        expected_args_list = test_case["expected_args"]
        
        # Match each expected tool call with actual
        if len(tool_calls_made) == len(expected_args_list):
            all_args_match = True
            for i, expected_args in enumerate(expected_args_list):
                if i < len(tool_calls_made):
                    actual_args = tool_calls_made[i]["arguments"]
                    match, explanation = compare_tool_args(expected_args, actual_args)
                    if not match:
                        all_args_match = False
                        tool_args_explanation += f"{explanation}; "
            
            tool_args_match = all_args_match
            if all_args_match:
                tool_args_explanation = "All arguments match expected values"
        else:
            tool_args_match = False
            tool_args_explanation = f"Number of tool calls mismatch: expected {len(expected_args_list)}, got {len(tool_calls_made)}"
    
    # Use LLM as judge
    judge_result = judge_response(test_case, messages, agent_response_text, api_key)
    
    # Determine overall success
    # Success criteria:
    # 1. If expected_tools is specified, tools must match
    # 2. LLM judge must pass
    # 3. If expected_args is specified, args must match
    
    success = True
    
    if expected_tools:
        if not tools_match:
            success = False
    
    if test_case.get("expected_args") and tool_args_match is not None:
        if not tool_args_match:
            success = False
    
    if judge_result.get("result") == "FAIL":
        success = False
    
    # For policy adherence tests with no expected tools (refusals),
    # rely primarily on judge
    if not expected_tools and test_case.get("category") == "policy_adherence":
        success = (judge_result.get("result") == "PASS")
    
    return {
        "index": test_case["index"],
        "category": test_case["category"],
        "description": test_case["description"],
        "language": test_case.get("language", "en"),
        "input": test_case["input"],
        "expected_tools": expected_tools,
        "actual_tools": actual_tool_names,
        "tools_match": tools_match,
        "tool_args_match": tool_args_match,
        "tool_args_explanation": tool_args_explanation,
        "agent_response": agent_response_text,
        "judge_result": judge_result,
        "conversation": messages,
        "conversation_formatted": format_conversation(messages),
        "success": success
    }


def run_unit_tests() -> Dict[str, Any]:
    """
    Run pytest unit tests and return results.
    
    Returns:
        Dictionary with unit test results
    """
    print("\n" + "="*80)
    print("RUNNING UNIT TESTS")
    print("="*80)
    
    try:
        # Try different pytest commands
        test_file = os.path.join(os.path.dirname(__file__), "test_unit.py")
        
        # Try python3 -m pytest first (most reliable)
        result = subprocess.run(
            ["python3", "-m", "pytest", test_file, "-v", "--tb=short"],
            capture_output=True,
            text=True
        )
        
        output = result.stdout + result.stderr
        print(output)
        
        # Parse output for results
        # Look for the summary line like "34 passed in 0.04s"
        passed = 0
        failed = 0
        total = 0
        
        # Count passed/failed from output
        for line in output.split('\n'):
            if ' passed' in line.lower() or ' failed' in line.lower():
                # Parse summary line
                import re
                passed_match = re.search(r'(\d+)\s+passed', line)
                failed_match = re.search(r'(\d+)\s+failed', line)
                
                if passed_match:
                    passed = int(passed_match.group(1))
                if failed_match:
                    failed = int(failed_match.group(1))
        
        total = passed + failed
        
        # If parsing failed, try counting individual test results
        if total == 0:
            passed = output.count(" PASSED")
            failed = output.count(" FAILED")
            total = passed + failed
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "pass_rate": (passed / total * 100) if total > 0 else 0.0,
            "details": output
        }
        
    except Exception as e:
        print(f"Error running unit tests: {str(e)}")
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "pass_rate": 0.0,
            "details": f"Error: {str(e)}"
        }


def main():
    """Main evaluation function"""
    
    print("\n" + "="*80)
    print("PHARMACY AGENT COMPREHENSIVE EVALUATION")
    print("="*80)
    
    # Get API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("❌ ERROR: OPENAI_API_KEY not found in environment variables")
        return
    
    # Load test cases
    test_cases_path = os.path.join(os.path.dirname(__file__), "test_cases.json")
    with open(test_cases_path, "r", encoding="utf-8") as f:
        test_cases = json.load(f)
    
    print(f"\n📋 Loaded {len(test_cases)} test cases")
    
    # Run unit tests first
    print("\n" + "="*80)
    print("PHASE 1: UNIT TESTS")
    print("="*80)
    unit_test_results = run_unit_tests()
    
    print(f"\n✅ Unit Tests Complete:")
    print(f"   Total: {unit_test_results['total']}")
    print(f"   Passed: {unit_test_results['passed']}")
    print(f"   Failed: {unit_test_results['failed']}")
    print(f"   Pass Rate: {unit_test_results['pass_rate']:.1f}%")
    
    # Run integration tests
    print("\n" + "="*80)
    print("PHASE 2: INTEGRATION TESTS")
    print("="*80)
    
    test_results = []
    
    for i, test_case in enumerate(test_cases, 1):
        try:
            result = run_agent_test(test_case, api_key)
            test_results.append(result)
            
            status = "✅ PASS" if result["success"] else "❌ FAIL"
            print(f"\n{status} - Test #{result['index']}")
            
        except Exception as e:
            print(f"\n❌ EXCEPTION in Test #{test_case['index']}: {str(e)}")
            test_results.append({
                "index": test_case["index"],
                "category": test_case["category"],
                "description": test_case["description"],
                "success": False,
                "error": str(e)
            })
    
    # Calculate metrics
    print("\n" + "="*80)
    print("PHASE 3: CALCULATING METRICS")
    print("="*80)
    
    metrics = calculate_metrics(test_results)
    
    print(f"\n📊 Integration Test Results:")
    print(f"   Total Tests: {metrics['total_tests']}")
    print(f"   Passed: {metrics['passed']}")
    print(f"   Failed: {metrics['failed']}")
    print(f"   Pass Rate: {metrics['pass_rate']:.1f}%")
    
    print(f"\n📊 Breakdown by Category:")
    for category, stats in metrics["by_category"].items():
        print(f"   {category}: {stats['passed']}/{stats['total']} ({stats['pass_rate']:.1f}%)")
    
    # Generate reports
    print("\n" + "="*80)
    print("PHASE 4: GENERATING REPORTS")
    print("="*80)
    
    # Save results to JSON
    results_json_path = os.path.join(os.path.dirname(__file__), "evaluation_results.json")
    with open(results_json_path, "w", encoding="utf-8") as f:
        json.dump({
            "unit_tests": unit_test_results,
            "integration_tests": test_results,
            "metrics": metrics
        }, f, indent=2, ensure_ascii=False)
    print(f"✅ Saved JSON results to: {results_json_path}")
    
    # Generate markdown report
    markdown_path = os.path.join(os.path.dirname(__file__), "evaluation_results.md")
    generate_markdown_report(test_results, unit_test_results, metrics, markdown_path)
    print(f"✅ Generated Markdown report: {markdown_path}")
    
    # Generate HTML report
    html_path = os.path.join(os.path.dirname(__file__), "evaluation_results.html")
    generate_html_report(test_results, unit_test_results, metrics, html_path)
    print(f"✅ Generated HTML report: {html_path}")
    
    # Final summary
    print("\n" + "="*80)
    print("EVALUATION COMPLETE!")
    print("="*80)
    print(f"\n🎯 Overall Results:")
    print(f"   Unit Tests: {unit_test_results['pass_rate']:.1f}% pass rate")
    print(f"   Integration Tests: {metrics['pass_rate']:.1f}% pass rate")
    
    overall_pass_rate = (unit_test_results['pass_rate'] + metrics['pass_rate']) / 2
    print(f"   Combined Average: {overall_pass_rate:.1f}% pass rate")
    
    if overall_pass_rate >= 90:
        print("\n🌟 EXCELLENT: Agent performing at high quality!")
    elif overall_pass_rate >= 75:
        print("\n✅ GOOD: Agent performing well with room for improvement")
    elif overall_pass_rate >= 60:
        print("\n⚠️  FAIR: Agent needs improvement in several areas")
    else:
        print("\n❌ NEEDS WORK: Significant issues need to be addressed")
    
    print(f"\n📄 View detailed reports:")
    print(f"   - {markdown_path}")
    print(f"   - {html_path}")
    print()


if __name__ == "__main__":
    main()

