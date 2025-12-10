# app/engine.py
import asyncio
from typing import Callable, Dict, Any

class GraphEngine:
    def __init__(self):
        self.graphs: Dict[str, dict] = {}  # graph_id -> graph dict

    def load_graph(self, graph_id: str, graph: dict):
        # Basic validation could be added here
        if not isinstance(graph, dict):
            raise ValueError("graph must be a dict")
        self.graphs[graph_id] = graph

    async def run_graph(self, graph_id: str, run_id: str, run_record: dict):
        # run_record must be a dict with keys: state, log, status
        if graph_id not in self.graphs:
            run_record['status'] = 'failed'
            run_record['log'].append(f"graph '{graph_id}' not found")
            return

        graph = self.graphs[graph_id]
        nodes = graph.get('nodes', {})
        edges = graph.get('edges', {})
        start = graph.get('start')
        if start not in nodes:
            run_record['status'] = 'failed'
            run_record['log'].append(f"start node '{start}' not in nodes")
            return

        current = start
        visited = 0
        # simple loop control to prevent infinite loops
        MAX_STEPS = graph.get('max_steps', 100)

        run_record['status'] = 'running'

        while current and visited < MAX_STEPS:
            visited += 1
            node = nodes[current]
            run_record['log'].append(f"RUNNING node: {current}")
            # execute node function
            try:
                func = self._resolve_node(node)
                # support async functions
                if asyncio.iscoroutinefunction(func):
                    state_update = await func(run_record['state'], graph.get('tools', {}))
                else:
                    # run sync in threadpool
                    loop = asyncio.get_running_loop()
                    state_update = await loop.run_in_executor(None, func, run_record['state'], graph.get('tools', {}))
                # func returns (new_state, next_node) or just new_state
                if isinstance(state_update, tuple) and len(state_update) == 2:
                    run_record['state'] = state_update[0]
                    next_node = state_update[1]
                else:
                    run_record['state'] = state_update
                    next_node = edges.get(current)

                run_record['log'].append(f"FINISHED node: {current} -> next: {next_node}")
                # branching logic: if node returned explicit next_node, use it; else use edges mapping
                current = next_node
                # stop condition if current is None or 'end'
                if current == 'end' or current is None:
                    break
            except Exception as e:
                run_record['log'].append(f"ERROR at node {current}: {e}")
                run_record['status'] = 'failed'
                return

        if visited >= MAX_STEPS:
            run_record['log'].append('MAX_STEPS_REACHED')
            run_record['status'] = 'failed'
        else:
            run_record['log'].append('RUN_COMPLETE')
            run_record['status'] = 'completed'

    def _resolve_node(self, node_def: dict) -> Callable:
        # node_def may be {"type": "tool", "name": "func_name"} or {"type": "python", "name": "node_name"}
        typ = node_def.get('type')
        if typ == 'tool':
            # tool functions are passed inside the graph dict under 'tools'
            name = node_def['name']
            def _missing(*args, **kwargs):
                raise KeyError(f"Tool {name} not provided in graph tools")
            # return a wrapper that looks up tool at runtime
            def wrapper(state, tools):
                if name not in tools:
                    return _missing()
                return tools[name](state, tools)
            return wrapper
        elif typ == 'python':
            # built-in nodes are referenced by name in a global registry
            name = node_def['name']
            from app.workflows import NODE_REGISTRY
            if name not in NODE_REGISTRY:
                raise KeyError(f"Node {name} not found in NODE_REGISTRY")
            return NODE_REGISTRY[name]
        else:
            raise KeyError('Unknown node type')
