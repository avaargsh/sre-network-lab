"""Lesson 01: real StateGraph execution without an LLM."""
from operator import add
from typing import Annotated, TypedDict
from langgraph.graph import END, START, StateGraph

class State(TypedDict):
    value: int
    steps: Annotated[list[str], add]

def graph_for(mode):
    graph = StateGraph(State)
    graph.add_node("prepare", lambda s: {"value": s["value"] + 1, "steps": ["prepare"]})
    graph.add_node("left", lambda s: {"steps": ["left"]})
    graph.add_node("right", lambda s: {"steps": ["right"]})
    graph.add_node("finish", lambda s: {"steps": ["finish"]})
    graph.add_edge(START, "prepare")
    if mode == "serial":
        graph.add_edge("prepare", "left")
        graph.add_edge("left", "finish")
    elif mode == "parallel":
        graph.add_edge("prepare", "left")
        graph.add_edge("prepare", "right")
        graph.add_edge(["left", "right"], "finish")
    elif mode == "conditional":
        graph.add_conditional_edges("prepare", lambda s: "left" if s["value"] % 2 == 0 else "right",
                                    {"left": "left", "right": "right"})
        graph.add_edge("left", "finish")
        graph.add_edge("right", "finish")
    elif mode == "loop":
        graph.add_conditional_edges("prepare", lambda s: "again" if s["value"] < 3 else "stop",
                                    {"again": "prepare", "stop": "finish"})
    else:
        raise ValueError("unknown mode")
    graph.add_edge("finish", END)
    return graph.compile()

if __name__ == "__main__":
    import sys
    graph = graph_for(sys.argv[1] if len(sys.argv) > 1 else "parallel")
    print(graph.get_graph().draw_mermaid())
    for event in graph.stream({"value": 0, "steps": []}, stream_mode="updates"):
        print(event)
