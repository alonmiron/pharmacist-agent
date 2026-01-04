# Pharmacist AI Agent - Home Assignment

An AI-powered pharmacist assistant for a retail pharmacy chain, built with a Python (FastAPI) backend and a React (Vite) frontend.

## Features
- **Real-time Streaming**: Responses are streamed letter by letter for a natural feel.
- **Tool Calling**: The agent can check inventory, medication info, and prescriptions using a synthetic database.
- **Multi-step Flows**: Handles complex interactions like verifying prescriptions after checking stock.
- **Safety Policies**: Strictly follows policies to avoid medical advice or diagnosis.
- **Language Support**: Supports Hebrew and English.
- **Dockerized**: Easy to run using Docker.

## Architecture
- **Backend**: Python 3.11, FastAPI, OpenAI API (Vanilla).
- **Frontend**: React 18, Vite, TypeScript, Tailwind CSS, Lucide Icons.
- **Database**: Synthetic JSON-like structure in `backend/database.py`.

## Multi-Step Flow Examples
1. **Prescription Verification**: Checking stock -> identifying prescription requirement -> verifying user prescription.
2. **Medication Inquiry**: Fetching active ingredients and usage instructions factually.
3. **Inventory Management**: Checking multiple items and reporting their availability status.

## How to Run

### Using Docker (Recommended)
1. Ensure you have Docker installed.
2. Create a `.env` file in the root directory and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your_key_here
   ```
3. Build and run the container:
   ```bash
   docker build -t pharmacist-agent .
   docker run -p 8000:8000 --env-file .env pharmacist-agent
   ```
4. Open your browser at `http://localhost:8000`.


### FOR TESTS DON"T FORGET TO CREAT AN ENV FILE IN THE TEST FOLDER

### Manual Setup (Development)

#### Backend
1. `cd backend`
2. `pip install -r requirements.txt`
3. `export OPENAI_API_KEY=your_key_here` (or use a `.env` file)
4. `python main.py`

#### Frontend
1. `cd frontend`
2. `npm install`
3. `npm run dev`
4. Access the UI at `http://localhost:5173`.

## Evaluation System

A comprehensive evaluation framework has been implemented to assess the agent's performance across multiple dimensions:

- **📊 35 Integration Tests**: Tool validation, policy adherence, multi-step workflows, edge cases
- **🧪 34 Unit Tests**: Complete coverage of all 8 tool functions (100% pass rate)
- **⚖️ LLM as Judge**: GPT-5 evaluates response quality and policy compliance
- **📝 Automated Reports**: Generates detailed Markdown and HTML reports

### Quick Start

```bash
cd tests
pip install -r requirements.txt
python3 evaluate_agent.py
```

See [`tests/QUICKSTART.md`](tests/QUICKSTART.md) for detailed instructions.

### Test Categories

1. **Tool Validation**: Correct function calls and arguments
2. **Policy Adherence**: Safety policies (no medical advice, diagnosis)
3. **Multi-Step Workflows**: Complex user interactions
4. **Edge Cases**: Typos, invalid inputs, Hebrew language

## Implementation Decisions
- **SSE (Server-Sent Events)**: Chosen for streaming text and tool call metadata to the frontend.
- **State-less Agent**: Each request sends the message history to maintain context without backend session state, as per requirements.
- **Tailwind CSS**: Used for a modern, responsive UI with clear visualization of agent actions (tool calls).

