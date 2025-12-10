# tests/test_demo.py
import pytest
import asyncio
from app.run_demo import demo_flow

@pytest.mark.asyncio
async def test_demo_flow_runs():
    run_record = await demo_flow()
    assert isinstance(run_record, dict)
    assert 'status' in run_record
    assert 'log' in run_record
