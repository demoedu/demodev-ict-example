import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph

from .state import AgentState

# Load environment variables
load_dotenv()


def create_agent():
    """Create a simple LangGraph agent with Gemini"""

    # Initialize Gemini model
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash", google_api_key=os.getenv("GEMINI_API_KEY"), temperature=0.7
    )

    def chat_node(state: AgentState) -> AgentState:
        """Simple chat node that responds to messages"""
        messages = state["messages"]

        # Get response from Gemini
        response = llm.invoke(messages)

        # Add response to messages
        return {"messages": messages + [response]}

    # Create graph
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("chat", chat_node)

    # Add edges
    graph.add_edge(START, "chat")
    graph.add_edge("chat", END)

    # Create checkpointer
    memory = InMemorySaver()

    # Compile graph
    app = graph.compile(checkpointer=memory)

    return app
