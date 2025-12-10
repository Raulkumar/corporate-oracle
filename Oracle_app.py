import streamlit as st
from agent_backend import AgentBrain
#from rag_backend import RAGBrain
import os

# Page Config
st.set_page_config(page_title="The Corporate Oracle", layout="wide")
st.title("🔮 The Corporate Oracle")
st.caption("Upload a PDF manual and ask questions about it.")

# Initialize Brain in Session State (so it remembers connection)
if 'brain' not in st.session_state:
    st.session_state.brain = AgentBrain()

# Sidebar: File Uploader
with st.sidebar:
    st.header("1. Ingest Knowledge")
    uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
    
    if uploaded_file and st.button("Process Document"):
        with st.spinner("Reading & Vectorizing..."):
            # Save file temporarily so we can pass it to backend
            # Note: Streamlit file objects work directly with pypdf
            chunks = st.session_state.brain.ingest_pdf(uploaded_file)
            st.success(f"Brain Updated! Learned {chunks} chunks.")

# Chat Interface
st.header("2. Ask the Oracle")

# Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask a question about the document..."):
    # 1. Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate AI Response
    with st.chat_message("assistant"):
        with st.spinner("Consulting the vectors..."):
            response = st.session_state.brain.ask(prompt)
            st.markdown(response)
            
    # 3. Save AI Message
    st.session_state.messages.append({"role": "assistant", "content": response})