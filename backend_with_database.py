from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
import os
import sqlite3

# Load environment variables
load_dotenv()

# Initialize model with API key
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")

# Define state type
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

# Define chatbot node
def chat_node(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}



# SQLite checkpoint DB
conn = sqlite3.connect(database="data_base.db", check_same_thread=False)
checkpointer = SqliteSaver(conn=conn)

# # Create memory saver (checkpointer)
# checkpointer = sqlite3()
# Build graph
graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

# Compile graph
chatbot = graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads = set()

    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])

    return list(all_threads)

