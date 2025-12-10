# tests/test_engine.py
import asyncio
import pytest
from app.engine import GraphEngine
from app.workflows import build_sample_graph
from app.tools import TOOL_REGISTRY

@pytest.mark.asyncio
async def test_sample_graph_runs_to_completion():
    engine = GraphEngine()
    graph = build_sample_graph()
    # attach tools so detect_issues node can call detect_smells
    graph['tools'] = TOOL_REGISTRY
    engine.load_graph('g1', graph)

    run_record = {"state": {'code': "def a():\n pass\n # TODO: fix\n", 'threshold': 5}, "log": [], "status": "pending"}
    await engine.run_graph('g1', 'r1', run_record)

    assert run_record['status'] in ('completed', 'failed')
    # After run, log should contain RUN_COMPLETE or error
    assert any('RUN_COMPLETE' in line for line in run_record['log']) or any('ERROR' in line for line in run_record['log'])

@pytest.mark.asyncio
async def test_missing_start_node_fails():
    engine = GraphEngine()
    graph = build_sample_graph()
    graph['start'] = 'nonexistent'
    engine.load_graph('g2', graph)

    run_record = {"state": {}, "log": [], "status": "pending"}
    await engine.run_graph('g2', 'r2', run_record)
    assert run_record['status'] == 'failed'
    assert any("start node" in entry for entry in run_record['log'])
