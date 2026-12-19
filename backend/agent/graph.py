
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import ToolMessage
from backend.agent.state import HelpdeskState
from backend.agent.nodes import (
    guardrail_node,
    agent_node,
    response_node
)

def route_after_guardrail(state:HelpdeskState):
    if state.get("blocked",False):
        return "response"
    return "agent"

def route_after_agent(state:HelpdeskState):
    last_message=state["messages"][-1]
    if getattr(last_message, "tool_calls", []):
        return "tools"

    return "response"

def collect_sources(state: HelpdeskState):
    sources = list(state.get("sources", []))

    for message in state["messages"]:
        if isinstance(message, ToolMessage):
            content = str(message.content)

            if "Sources:" in content:
                source_text = content.split("Sources:", 1)[1].strip()

                try:
                    import ast
                    parsed_sources = ast.literal_eval(source_text)

                    if isinstance(parsed_sources, list):
                        sources.extend(parsed_sources)

                except (ValueError, SyntaxError):
                    pass

    return {"sources": sources}

# Graph 
def build_graph(tools,model):
    builder = StateGraph(HelpdeskState)

    # Add nodes 
    builder.add_node("guardrail",guardrail_node)

    async def run_agent(state:HelpdeskState):
        return await agent_node(state,model)
    builder.add_node("agent",run_agent)
    builder.add_node("tools",ToolNode(tools))
    builder.add_node("collect_sources", collect_sources)
    builder.add_node("response",response_node)

    # Workflow
    builder.add_edge(START,"guardrail")
    builder.add_conditional_edges(
        "guardrail",
        route_after_guardrail,
        {
            "agent":"agent",
            "response":"response"
        }
    )
    builder.add_conditional_edges(
        "agent",
        route_after_agent,
        {
            "tools":"tools",
            "response":"response"
        }
    )
 

    builder.add_edge("tools", "collect_sources")
    builder.add_edge("collect_sources", "agent")
    builder.add_edge("response",END)

    workflow = builder.compile()

    return workflow
    

    

    

