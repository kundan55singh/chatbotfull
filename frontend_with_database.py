import streamlit as st
from backend_with_database import chatbot, retrieve_all_threads
from langchain_core.messages import HumanMessage
import uuid


def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state['thread_id'] = thread_id
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def add_thread(thread_id):
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def load_conversation(thread_id):
    state =  chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
    return state.values.get('messages', [])
# def load_conversation(thread_id):
#     state = chatbot.get_state(config={'configurable': {'thread_id': thread_id}})
#     # Check if messages key exists in state values, return empty list if not
#     return state.values.get('messages', [])



# Initialize session state for message history
if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads()

add_thread(st.session_state['thread_id'])

# **************Side bar Ui *************
st.sidebar.title('Kundan Singh-Powered Chatbot')

if st.sidebar.button('New Chat'):
    reset_chat()
    

st.sidebar.header("My Conversations")

for thread_id in st.session_state["chat_threads"][::-1]:

    # Load messages for preview text
    messages = load_conversation(thread_id)

    # Default preview label
    preview = "New Conversation"

    # Use the first HumanMessage as preview sentence
    for msg in messages:
        if isinstance(msg, HumanMessage):
            text = msg.content.strip()
            preview = text[:25] + "..." if len(text) > 25 else text
            break

    # Sidebar button with preview text
    if st.sidebar.button(preview):
        st.session_state["thread_id"] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for message in messages:

            # Identify role
            if isinstance(message, HumanMessage):
                role = "user"
                content = message.content
            else:
                role = "assistant"
                content = getattr(message, "content", None)

                # If message comes from SQLite dict
                if content is None and isinstance(message, dict):
                    content = message.get("content", "")

                if content is None:
                    content = str(message)

            temp_messages.append({"role": role, "content": content})

        st.session_state["message_history"] = temp_messages




#*********************************************

st.title("Kundan Singh-Powered Chatbot")

# Display conversation history
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.text(message["content"])

# Input field (moved outside the loop)
user_input = st.chat_input("Type your message here...")

if user_input:
    # Add user message
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {"configurable": {"thread_id": st.session_state['thread_id']}}
    
   # Get AI response
    # response = chatbot.invoke({"messages": [HumanMessage(content=user_input)]}, config=CONFIG)
    # ai_message = response["messages"][-1].content

    # Add assistant message
    # st.session_state["message_history"].append({"role": "assistant", "content": ai_message})
    with st.chat_message("assistant"):
        ai_message = st.write_stream(
            message_chunk.content for message_chunk, metadata in chatbot.stream(
                {'messages': [HumanMessage(content = user_input)]},
                config= CONFIG,
                stream_mode = 'messages'
            )
        )
    st.session_state["message_history"].append({"role": "assistant", "content": ai_message})

