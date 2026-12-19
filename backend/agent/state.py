from typing import TypedDict, Annotated
from langgraph.graph.message import add_messages


class HelpdeskState(TypedDict):
    messages: Annotated[list, add_messages]
    employee_id: str
    sources: list
    answer: str
    blocked: bool