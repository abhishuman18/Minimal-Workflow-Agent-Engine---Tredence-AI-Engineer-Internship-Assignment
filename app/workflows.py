# app/workflows.py
from typing import Dict, Callable, Tuple

NODE_REGISTRY: Dict[str, Callable] = {}

# Example nodes for Option A: Code Review Mini-Agent
async def extract_functions(state: dict, tools: dict) -> Tuple[dict, str]:
    code = state.get('code', '')
    # naive extractor: collect lines that start with 'def '
    funcs = [line.strip() for line in code.splitlines() if line.strip().startswith('def ')]
    new_state = {**state, 'functions': funcs}
    # proceed to complexity check
    return new_state, 'check_complexity'

async def check_complexity(state: dict, tools: dict) -> Tuple[dict, str]:
    funcs = state.get('functions', [])
    # naive complexity: length of function signature string as proxy
    complexities = {f: 1 + (len(f) % 10) for f in funcs}
    new_state = {**state, 'complexities': complexities}
    return new_state, 'detect_issues'

async def detect_issues(state: dict, tools: dict) -> Tuple[dict, str]:
    # call a tool (tool lookup will be done by engine via graph['tools'])
    # we'll expect tools to include 'detect_smells'
    if 'detect_smells' not in tools:
        # fallback: simple heuristic if tool missing
        new_state = {**state, 'issues': 0}
    else:
        new_state = tools['detect_smells'](state, tools)
    # next: suggest improvements
    return new_state, 'suggest_improvements'

async def suggest_improvements(state: dict, tools: dict) -> Tuple[dict, str]:
    issues = state.get('issues', 0)
    suggestions = []
    if issues:
        suggestions.append('Address TODOs and avoid eval()')
    # compute a quality score (higher is better)
    quality_score = max(0, 10 - issues)
    new_state = {**state, 'suggestions': suggestions, 'quality_score': quality_score}
    # branching/looping: if quality_score < threshold, loop back to improvements after developer modifies (simulated here)
    threshold = state.get('threshold', 8)
    if quality_score >= threshold:
        return new_state, None  # end
    else:
        # simulate developer applying a quick fix by decrementing issues
        fixed_state = {**new_state, 'issues': max(0, new_state.get('issues', 0) - 1)}
        return fixed_state, 'suggest_improvements'

# register nodes
NODE_REGISTRY['extract_functions'] = extract_functions
NODE_REGISTRY['check_complexity'] = check_complexity
NODE_REGISTRY['detect_issues'] = detect_issues
NODE_REGISTRY['suggest_improvements'] = suggest_improvements

# function to build a sample workflow graph (graph is plain dict; tools supplied separately)
def build_sample_graph():
    graph = {
        'nodes': {
            'extract': {'type': 'python', 'name': 'extract_functions'},
            'check_complexity': {'type': 'python', 'name': 'check_complexity'},
            'detect_issues': {'type': 'python', 'name': 'detect_issues'},
            'suggest_improvements': {'type': 'python', 'name': 'suggest_improvements'},
        },
        'edges': {
            'extract': 'check_complexity',
            'check_complexity': 'detect_issues',
            'detect_issues': 'suggest_improvements',
            'suggest_improvements': None,  # node controls loop
        },
        'start': 'extract',
        'max_steps': 50,
    }
    return graph
