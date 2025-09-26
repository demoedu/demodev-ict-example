from typing import TypedDict, List
from langchain_core.messages import BaseMessage


class AgentState(TypedDict):
    """State object for the LangGraph agent"""
    messages: List[BaseMessage]