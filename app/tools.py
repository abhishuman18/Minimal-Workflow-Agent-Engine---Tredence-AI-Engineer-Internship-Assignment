# app/tools.py
from typing import Dict, Callable

TOOL_REGISTRY: Dict[str, Callable] = {}

# example tool
def detect_smells(state: dict, tools: Dict[str, Callable]):
    code = state.get('code', '')
    # dumb heuristic
    issues = code.count('TODO') + (1 if 'eval(' in code else 0)
    return {**state, 'issues': issues}

TOOL_REGISTRY['detect_smells'] = detect_smells

# more tools can be registered programmatically
def register_tool(name: str, func: Callable):
    TOOL_REGISTRY[name] = func
