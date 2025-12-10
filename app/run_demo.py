# app/run_demo.py
import asyncio
from uuid import uuid4

# Use absolute imports (works when package is importable)
from app.main import engine
from app.tools import TOOL_REGISTRY
from app.workflows import build_sample_graph

async def demo_flow():
    graph = build_sample_graph()
    graph['tools'] = TOOL_REGISTRY
    # register the graph under a demo id and load into engine
    demo_id = 'demo_graph'
    engine.load_graph(demo_id, graph)
    initial_state = {
        'code': "def foo():\n    pass\n# TODO: fix eval usage eval('2+2')\n",
        'threshold': 8
    }
    run_id = str(uuid4())
    run_record = {"state": dict(initial_state), "log": [], "status": "pending"}
    print(f"Starting demo run: {run_id}")
    await engine.run_graph(demo_id, run_id, run_record)
    print("Run status:", run_record['status'])
    print("Final state:", run_record['state'])
    print("Log:\n", "\n".join(run_record['log']))
    return run_record

if __name__ == '__main__':
    # If executed directly as a script (python app/run_demo.py), ensure project root is on sys.path
    import sys
    from pathlib import Path
    project_root = Path(__file__).resolve().parents[1]
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))
    # Run the demo
    asyncio.run(demo_flow())
