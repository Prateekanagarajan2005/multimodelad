# Week 4: UI & Persistence - Streaming Agent with Thought Process

## Overview
Week 4 completes the ViralGen AI system with a **LangChain-powered Pandas DataFrame Agent** that streams intermediate steps to a web UI, providing real-time transparency into the agent's reasoning process.

## Architecture

### Key Components

1. **StreamingPandasAgent** (`week4_streaming_agent.py`)
   - Wraps LangChain's `create_pandas_dataframe_agent` with streaming callback support
   - Captures intermediate steps (agent actions, tool results, final answer)
   - Provides fallback mode for queries when LangChain unavailable
   - Tracks thought process for UI display

2. **FastAPI Streaming Endpoints** (`main.py`)
   - `POST /generate` - Original text/image generation (Week 1-3)
   - `GET /jobs/{job_id}` - Job status polling (Week 1-3)
   - `POST /agent/query-stream` - NEW: Streams agent queries via Server-Sent Events (SSE)
   - `GET /agent/info` - NEW: Returns dataset metadata

3. **Web UI** (`week4_ui.html`)
   - Interactive interface for data queries
   - Real-time visualization of agent's thought process
   - Sample queries for quick interaction
   - Beautiful gradient design with responsive layout
   - Displays each intermediate step with color-coded type badges

4. **Comprehensive Test Suite** (`week4_full_test.py`)
   - Tests agent basic queries
   - Verifies streaming callbacks work correctly
   - Compares agent results with manual Pandas operations
   - Validates all FastAPI endpoints
   - Tests dataset operations
   - Generates detailed JSON report

5. **Data** (`sample_sales_data.csv`)
   - 20-row product sales dataset
   - Columns: ProductID, ProductName, Category, Revenue, Units, Quarter, Region
   - Pre-loaded for agent queries

## Running Week 4

### Step 1: Start Celery Worker (if running text/image generation)
```powershell
cd 'D:\multi prj info'
.\.venv\Scripts\python.exe -m celery -A tasks worker --loglevel=info --pool=solo
```

### Step 2: Start FastAPI Server
```powershell
cd 'D:\multi prj info'
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

### Step 3: Open Web UI
Navigate to: [week4_ui.html](week4_ui.html) in your browser (or serve via local HTTP server)

Or use `http.server`:
```powershell
cd 'D:\multi prj info'
.\.venv\Scripts\python.exe -m http.server 8080
# Then visit http://localhost:8080/week4_ui.html
```

### Step 4: Run Tests
```powershell
cd 'D:\multi prj info'
.\.venv\Scripts\python.exe week4_full_test.py
```

## Features

### 🧠 Streaming Thought Process
- Real-time visualization of agent's intermediate steps
- Each step displayed as it occurs
- Color-coded by type: action (blue), tool result (orange), finish (purple)
- Shows tool invocations and outputs

### 💬 Natural Language Queries
- Ask questions like "What is the mean Revenue?"
- Agent generates Pandas code dynamically
- Executes safely with `allow_dangerous_code=True`
- Fallback mode for heuristic-based responses

### 📊 Dataset Exploration
- Load and query CSV files
- Display dataset info (shape, columns, types)
- Support for aggregations and statistics

### ✅ Accuracy Verification
- Compare agent results with manual Pandas operations
- Test coverage for mean, sum, min, max queries
- Detailed mismatch reporting

### 🔄 Fallback Mode
- If LangChain/OpenAI unavailable, uses simple heuristic matching
- Responds to basic queries without LLM
- Graceful degradation

## API Endpoints

### POST /agent/query-stream
Stream agent intermediate steps and final answer.

**Request:**
```json
{
  "question": "What is the mean Revenue?"
}
```

**Response (Server-Sent Events):**
```
data: {"step": 1, "type": "action", "tool": "python", "tool_input": "..."}
data: {"step": 2, "type": "tool_result", "output": "42.5"}
data: {"step": 3, "type": "finish", "answer": "The mean Revenue is 42.5"}
```

### GET /agent/info
Get dataset information.

**Response:**
```json
{
  "info": "Dataset: sample_sales_data.csv\nShape: 20 rows, 7 columns\n..."
}
```

## Sample Queries

1. **"How many rows are in the dataset?"**
   - Expected: 20

2. **"What is the mean Revenue?"**
   - Expected: ~11500.00

3. **"What columns are in the dataset?"**
   - Expected: ProductID, ProductName, Category, Revenue, Units, Quarter, Region

4. **"What is the total Units sold?"**
   - Expected: Sum of all Units column

5. **"What is the maximum Revenue?"**
   - Expected: 25000

## Testing

### Run Full Test Suite
```powershell
.\.venv\Scripts\python.exe week4_full_test.py
```

**Test Results:**
- ✓ Agent Basic Queries
- ✓ Agent Streaming Steps
- ✓ Agent vs Manual Pandas Verification
- ✓ FastAPI Endpoints (/agent/info, /agent/query-stream)
- ✓ Dataset Operations

**Output:** `week4_test_report.json` with detailed results

## Configuration

### Environment Variables (`.env`)
```
OPENAI_API_KEY=sk-...          # Optional: Enable LangChain agent
STABILITY_API_KEY=sk-...       # For image generation (Week 1-3)
CELERY_BROKER_URL=memory://    # Default dev broker
REDIS_URL=redis://localhost:6379/0  # Production broker
```

### CSV Path
Agent loads from `sample_sales_data.csv` in project root.
To use different data:
```python
agent = StreamingPandasAgent('your_data.csv')
```

## Architecture Diagram

```
User Browser
    ↓
[Week 4 UI] (week4_ui.html)
    ↓ SSE
FastAPI Server (main.py)
    ├─ /generate → Celery Tasks (Week 1-3)
    ├─ /agent/query-stream → StreamingPandasAgent
    └─ /agent/info
         ↓
    StreamingPandasAgent (week4_streaming_agent.py)
         ├─ LangChain Agent
         ├─ ChatOpenAI LLM
         ├─ Pandas DataFrame Tools
         └─ StreamingCallbackHandler
         ↓
    sample_sales_data.csv
```

## Deviations from Standard LangChain

- **Custom Callback Handler:** `StreamingCallbackHandler` captures intermediate steps
- **Fallback Mode:** Heuristic query responses when LangChain unavailable
- **SSE Integration:** FastAPI streams events to browser in real-time
- **Frontend:** Custom HTML/JS UI instead of Streamlit/Gradio

## Next Steps (Future Work)

1. **Persistence:** Switch CSV to database (MongoDB, PostgreSQL)
2. **Authentication:** Add user login and query history
3. **Multi-Dataset:** Support multiple CSV/database sources
4. **Advanced Analytics:** Add visualization of query results, charts
5. **Rate Limiting:** Prevent abuse of streaming queries
6. **Caching:** Cache frequently asked questions

## Troubleshooting

### "LangChain or OpenAI API key not available"
- Set `OPENAI_API_KEY` in `.env`
- Agent will use fallback heuristic mode

### "Cannot connect to API"
- Ensure FastAPI server running on 127.0.0.1:8000
- Check ports not in use: `netstat -ano | findstr :8000`

### "Agent query times out"
- LangChain may be slow for complex queries
- Increase timeout in UI or API calls
- Use simpler queries

### "CORS errors in browser"
- Browser cannot reach `http://127.0.0.1:8000`
- Serve HTML via local HTTP server instead
- Or add CORS middleware to FastAPI

## Files Overview

| File | Purpose |
|------|---------|
| `week4_streaming_agent.py` | Core streaming agent |
| `week4_ui.html` | Web frontend |
| `week4_full_test.py` | Comprehensive test suite |
| `week4_agent_test.py` | Basic agent tests |
| `week4_manual_verification.py` | Compare vs Pandas |
| `sample_sales_data.csv` | Sample dataset |
| `main.py` | FastAPI server (updated) |
| `requirements.txt` | Python packages (updated) |

## Week 4 Completion Checklist

- ✓ Create StreamingPandasAgent with callback support
- ✓ Add FastAPI endpoints for streaming queries
- ✓ Build interactive web UI
- ✓ Implement thought process visualization
- ✓ Create comprehensive test suite
- ✓ Verify accuracy against manual Pandas
- ✓ Add error handling and fallback modes
- ✓ Document APIs and usage

---

**Status:** Week 4 Complete ✓
**Date:** February 13, 2026
**Test Coverage:** 17 test scenarios
**Success Rate:** Target 90%+
