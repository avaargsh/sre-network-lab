"""Lesson 06: real ToolNode, scripted model decision (no live model)."""
from typing import TypedDict
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool
from langgraph.graph import START, END, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

@tool
def lookup(topic: str) -> str:
    """Read a synthetic topic."""
    return f"fixture:{topic}"

@tool
def add_numbers(a: int, b: int) -> int:
    """Add two integers, no side effect."""
    return a+b

class State(MessagesState):
    rounds: int

def build_react(decide=None, max_rounds=2):
    def scripted(s):
        if not any(isinstance(m, ToolMessage) for m in s["messages"]):
            return AIMessage(content="",tool_calls=[
                {"name":"lookup","args":{"topic":"VPN"},"id":"read-1"},
                {"name":"add_numbers","args":{"a":2,"b":3},"id":"math-1"}])
        return AIMessage(content="; ".join(str(m.content) for m in s["messages"] if isinstance(m, ToolMessage)))
    model = decide or scripted
    def choose(s):
        if s.get("rounds",0)>=max_rounds:
            return {"messages":[AIMessage(content="工具调用预算耗尽")]}
        return {"messages":[model(s)],"rounds":s.get("rounds",0)+1}
    graph=StateGraph(State)
    graph.add_node("model",choose)
    graph.add_node("tools",ToolNode([lookup,add_numbers]))
    graph.add_edge(START,"model")
    graph.add_conditional_edges("model",lambda s:"tools" if s["messages"][-1].tool_calls else "done",
                                {"tools":"tools","done":END})
    graph.add_edge("tools","model")
    return graph.compile()

if __name__=="__main__":
    print(build_react().invoke({"messages":[("user","查询 VPN 并计算 2+3")],"rounds":0})["messages"][-1].content)
