# AI Agent

An autonomous AI agent powered by Google's Gemini API that uses function calling to interact with the filesystem and execute Python code. The agent operates in an agentic loop, autonomously deciding which tools to call until a task is complete.

## How It Works

1. User provides a natural language prompt
2. The agent enters a loop (up to 20 iterations), sending the prompt to Gemini 2.5 Flash
3. The LLM generates function calls as needed to accomplish the task
4. The agent executes each function and feeds results back to the LLM
5. The loop continues until the LLM produces a final text response

### Available Tools

| Tool | Description |
|------|-------------|
| `get_files_info` | List files in a directory with metadata (size, type) |
| `get_file_content` | Read file contents (up to 10,000 characters) |
| `write_file` | Create or overwrite files, auto-creating parent directories |
| `run_python_file` | Execute Python scripts with optional arguments (30s timeout) |

All file operations are sandboxed to the `./calculator` working directory with path traversal protection.

## Project Structure

```
.
├── main.py                 # Agent entry point and agentic loop
├── prompt.py               # System prompt definition
├── functions/
│   ├── call_function.py    # Function call dispatcher
│   ├── get_files_info.py   # Directory listing
│   ├── get_file_content.py # File reading
│   ├── run_python_file.py  # Python execution
│   └── write_file.py       # File writing
├── calculator/             # Sandboxed working directory
│   ├── main.py             # Calculator CLI
│   ├── tests.py            # Calculator tests
│   └── pkg/
│       ├── calculator.py   # Expression evaluator with operator precedence
│       └── render.py       # JSON output formatter
└── test_*.py               # Unit tests for agent functions
```

## Setup

**Requirements:** Python 3.13+, [uv](https://docs.astral.sh/uv/)

```bash
# Install dependencies
uv sync

# Set your Gemini API key
echo "GEMINI_API_KEYS=your-api-key" > .env
```

## Usage

```bash
# Run the agent with a task
python main.py "What files are in the calculator directory?"

# Enable verbose output to see function calls
python main.py "Run the calculator tests" --verbose
```

### Calculator

The project includes a calculator application as the agent's sandbox environment. It supports `+`, `-`, `*`, `/` with correct operator precedence.

```bash
cd calculator
python main.py "2 * 3 + 4"
# {"expression": "2 * 3 + 4", "result": 10}
```

## Running Tests

```bash
# Agent function tests
python -m unittest test_get_files_info.py test_get_file_content.py test_write_file.py test_run_python_file.py

# Calculator tests
python -m unittest calculator/tests.py
```
