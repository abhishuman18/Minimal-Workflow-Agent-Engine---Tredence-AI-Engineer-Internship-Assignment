from fastapi import FastAPI

app = FastAPI()


@app.get("/")
async def root():
    return {"message": "Hello World"}


@app.get("/hello/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}

# app/main.py
from uuid import uuid4

# Create the in-memory stores and engine factory. These do NOT import FastAPI.
from app.engine import GraphEngine
from app.workflows import build_sample_graph
from app.tools import TOOL_REGISTRY

engine = GraphEngine()
SAMPLE_GRAPH_ID = 'sample_code_review'
engine.load_graph(SAMPLE_GRAPH_ID, build_sample_graph())

GRAPHS = {SAMPLE_GRAPH_ID: build_sample_graph()}
RUNS = {}

# expose a helper to run graphs programmatically (used by demo and tests)
async def run_graph_programmatically(graph_id: str, initial_state: dict):
    run_id = str(uuid4())
    RUNS[run_id] = {"state": dict(initial_state), "log": [], "status": "pending"}
    await engine.run_graph(graph_id, run_id, RUNS[run_id])
    return run_id, RUNS[run_id]

# Attempt to create FastAPI app lazily. If import fails, create_fastapi_app will raise ImportError.
def create_fastapi_app():
    try:
        from fastapi import FastAPI, BackgroundTasks, HTTPException
        from pydantic import BaseModel
    except Exception as e:
        # Re-raise with a clearer message for the developer
        raise ImportError("FastAPI (or one of its dependencies) failed to import. "
                          "This environment may lack SSL support. Original error: " + str(e)) from e

    app = FastAPI(title="Minimal Workflow Engine")

    class CreateGraphRequest(BaseModel):
        graph: dict

    class RunGraphRequest(BaseModel):
        graph_id: str
        initial_state: dict = {}

    @app.post('/graph/create')
    async def create_graph(req: CreateGraphRequest):
        graph_id = str(uuid4())
        GRAPHS[graph_id] = req.graph
        # register nodes from graph into engine
        engine.load_graph(graph_id, req.graph)
        return {"graph_id": graph_id}

    @app.post('/graph/run')
    async def run_graph(req: RunGraphRequest, background_tasks: BackgroundTasks):
        graph_id = req.graph_id
        if graph_id not in GRAPHS:
            raise HTTPException(status_code=404, detail="Graph not found")
        run_id = str(uuid4())
        RUNS[run_id] = {"state": req.initial_state, "log": [], "status": "pending"}
        # start in background
        background_tasks.add_task(engine.run_graph, graph_id, run_id, RUNS[run_id])
        return {"run_id": run_id}

    @app.get('/graph/state/{run_id}')
    async def graph_state(run_id: str):
        if run_id not in RUNS:
            raise HTTPException(status_code=404, detail="Run not found")
        return RUNS[run_id]

    return app
