This repository contains my submission for the Tredence AI Engineer Intern assignment.
The goal of this task is to implement a minimal workflow engine, capable of executing graph-based nodes, maintaining state, supporting branching/looping, and running tool-based logic, similar to how AI Agents coordinate tasks.

This implementation includes:

A reusable Graph Engine

Support for Python nodes and tool nodes

State passing, logging, and looping logic

A fully working demo workflow simulating a mini code-review agent

Optional FastAPI server wrapper

Unit tests for engine behavior

📦 Project Structure
app/
│── engine.py          # Core workflow engine
│── tools.py           # Tool registry + built-in tools
│── workflows.py       # Node registry + sample workflow
│── main.py            # FastAPI app factory (optional)
│── run_demo.py        # CLI demo runner (primary execution for assignment)
tests/
│── test_engine.py
│── test_demo.py
│── test_tools.py
│── conftest.py
README.md

✅ Requirements

Install the minimal requirements:

pip install pytest pytest-asyncio


Optional (only if you want to run the API):

pip install fastapi uvicorn pydantic

▶️ How to Run the Assignment (Recommended Method)

The demo runner is the official evaluation path for this assignment.
It requires no FastAPI, no SSL, and works in all environments.

Run the engine:
python -m app.run_demo

Expected output example:
Starting demo run: <uuid>
Run status: completed
Final state: {...}
Log:
 RUNNING node: extract
 FINISHED node: extract -> next: check_complexity
 RUNNING node: check_complexity
 ...
 RUN_COMPLETE


This demonstrates:

Node execution order

State updates

Logging

Loop/branch handling

Final output generation

This satisfies the requirements for the assignment.

🌐 (Optional) FastAPI Server Mode

If your environment supports FastAPI + SSL, you can run the API server:

Start server:
python -m uvicorn app.main:create_fastapi_app --factory --reload --port 8000

Open interactive API docs:
http://127.0.0.1:8000/docs


Available endpoints:

Endpoint	Method	Description
/graph/create	POST	Register a new graph
/graph/run	POST	Start execution of a graph
/graph/state/{run_id}	GET	Poll run status + logs
Optional root redirect (if enabled):
http://127.0.0.1:8000/


This will redirect to /docs.

🧠 How the Workflow Engine Works
1. Graph Representation

A graph contains:

{
  "nodes": {...},
  "edges": {...},
  "start": "extract",
  "max_steps": 50,
  "tools": {...}
}

2. Node Execution

Nodes can be:

Python nodes from a global NODE_REGISTRY

Tool nodes from dynamic tool dictionary

Each node receives:

(state, tools)


and returns either:

new_state


or

(new_state, next_node)

3. Logging

Every node execution is logged:

RUNNING node: detect_issues
FINISHED node: detect_issues -> next: suggest_improvements

4. Looping / Branching

Nodes can return custom next_node or fall back to graph edges.
A loop protection mechanism prevents infinite cycles.

🧪 Running Tests

To validate all components:

pytest -q


Tests cover:

Graph execution

Error handling

Demo workflow

Tool behavior

🔍 Example Workflow: Mini Code-Review Agent

The provided workflow performs:

Function extraction

Complexity scoring

Issue detection (TODOs, eval usage, etc.)

Code improvement suggestions

Looping until quality threshold is met

State evolves like:

{
  "functions": ["def foo():"],
  "complexities": {"def foo():": 1},
  "issues": 2,
  "suggestions": ["Address TODOs and avoid eval()"],
  "quality_score": 8
}

📝 Notes for Evaluators

This submission demonstrates:

Understanding of workflow/agent execution

Ability to design modular systems

Correct async behavior

State propagation

Tool registry + node registry

Graph-based execution flow

Testing discipline

Optional FastAPI integration

The CLI demo (python -m app.run_demo) provides a clean, reproducible execution path for evaluation.

🙌 Acknowledgements

This project was developed as part of the Tredence AI Engineering Internship Assignment.
Developer: Abhishuman Roy (abhishuman18)



Feel free to explore, test, and extend the workflow engine!
