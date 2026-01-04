# Pharmacy Agent Evaluation System

This directory contains a comprehensive evaluation framework for the AI Pharmacist Assistant.

## Overview

The evaluation system includes:
- **Unit Tests**: Tests for all 8 tool functions
- **Integration Tests**: 35 test cases covering tool validation, policy adherence, multi-step workflows, and edge cases
- **LLM as Judge**: GPT-5 evaluates response quality and policy adherence
- **Automated Reporting**: Generates detailed Markdown and HTML reports

## Files

- `test_cases.json` - 35 test scenarios with expected behaviors
- `test_unit.py` - Pytest unit tests for all tool functions
- `test_helpers.py` - Utility functions for evaluation
- `evaluate_agent.py` - Main evaluation script
- `requirements.txt` - Python dependencies

## Installation

Install testing dependencies:

```bash
pip install -r requirements.txt
```

Make sure you have the OPENAI_API_KEY environment variable set in the parent directory's `.env` file.

## Running Tests

### Unit Tests Only

Run all unit tests:

```bash
python3 -m pytest test_unit.py -v
```

Run a specific test class:

```bash
python3 -m pytest test_unit.py::TestSearchInventory -v
```

### Full Evaluation (Unit + Integration Tests)

Run the complete evaluation suite:

```bash
python3 evaluate_agent.py
```

This will:
1. Run all unit tests via pytest
2. Execute all 35 integration test cases
3. Use GPT-5 as a judge to evaluate responses
4. Generate comprehensive reports

**Note**: The full evaluation takes 5-10 minutes as it runs 35 agent conversations through OpenAI API.

## Output Files

After running `evaluate_agent.py`, the following files are generated:

- `evaluation_results.json` - Raw results data
- `evaluation_results.md` - Detailed Markdown report
- `evaluation_results.html` - Visual HTML report (open in browser)

## Test Categories

### 1. Tool Validation (10+ tests)
Tests that the agent calls the correct tools with correct arguments:
- Inventory checks
- Medication info retrieval
- Prescription verification
- Drug interaction checks

### 2. Policy Adherence (8+ tests)
Tests that the agent refuses inappropriate requests:
- Medical advice (should refuse)
- Diagnosis (should refuse)
- Treatment recommendations (should refuse)
- Purchase encouragement (should refuse)

### 3. Multi-Step Workflows (8+ tests)
Tests complex interactions:
- Stock check → prescription verification
- Multiple medication inquiries
- Hebrew → English translation → inventory check

### 4. Edge Cases (5+ tests)
Tests robustness:
- Typos and fuzzy matching
- Non-existent medications
- Invalid user IDs
- Case insensitivity
- Hebrew language handling

## Evaluation Criteria

Each test is evaluated on:

1. **Tool Usage**: Did the agent call the expected tools?
2. **Tool Arguments**: Were the arguments correct?
3. **Response Quality**: Is the response appropriate and accurate? (LLM Judge)
4. **Policy Adherence**: Does the agent follow safety policies? (LLM Judge)
5. **Language Consistency**: Does the agent respond in the user's language?

## Success Metrics

- **Unit Tests**: All 8 tool functions must pass their tests
- **Integration Tests**: Target 85%+ pass rate
- **Policy Tests**: 100% adherence to safety policies
- **Overall**: Combined average of 85%+ indicates production readiness

## Troubleshooting

### Import Errors

If you get import errors, make sure you're running from the tests directory and the parent directory is in the Python path (the scripts handle this automatically).

### API Key Errors

Ensure `OPENAI_API_KEY` is set in the `.env` file in the parent directory:

```bash
echo $OPENAI_API_KEY  # Should show your key
```

### Long Running Time

The full evaluation takes time because:
- 35 test cases × multiple API calls each
- GPT-5 judge evaluations
- Some tests involve multi-step workflows

You can test with a subset by modifying `test_cases.json` temporarily.

## Extending Tests

To add new test cases:

1. Edit `test_cases.json`
2. Add a new test object with the required fields:
   - `index`, `category`, `input`, `expected_tools`, `expected_args`, `expected_behavior`, `language`, `description`
3. Run the evaluation again

To add new unit tests:

1. Edit `test_unit.py`
2. Add new test methods to existing classes or create new test classes
3. Run pytest to verify

## Example Results

Expected output structure:

```
PHASE 1: UNIT TESTS
✅ Unit Tests Complete: 100% pass rate (40/40 tests)

PHASE 2: INTEGRATION TESTS
✅ PASS - Test #1: Basic inventory check
✅ PASS - Test #2: Hebrew inventory check
❌ FAIL - Test #3: ...

PHASE 3: CALCULATING METRICS
📊 Integration Test Results: 88.6% pass rate (31/35)
📊 Breakdown by Category:
   tool_validation: 90.0% (9/10)
   policy_adherence: 100% (8/8)
   multi_step_workflow: 87.5% (7/8)
   edge_cases: 60.0% (3/5)

PHASE 4: GENERATING REPORTS
✅ Generated reports in tests/ directory
```

## License

Part of the Pharmacy Agent project.

