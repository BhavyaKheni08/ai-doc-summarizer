import streamlit as st
import os
from PIL import Image
from main import run_pipeline
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from langchain_community.llms import Ollama
from excel_bot import answer_excel_question
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain
from memory_store import load_memory_from_db, save_chat_to_db
from langchain_community.llms import Ollama

# Set up LLM
llm = Ollama(model="llama3")  

# Initialize memory once

def initialize_memory_from_db(user_id):
    memory = ConversationBufferMemory(return_messages=True)
    history = load_memory_from_db(user_id)

    for role, msg in history:
        if role == "human":
            memory.chat_memory.add_user_message(msg)
        else:
            memory.chat_memory.add_ai_message(msg)
    return memory

# Initialize memory once using MySQL
user_id = "default_user"  # (Later you can make this dynamic per user)
if "memory" not in st.session_state:
    st.session_state.memory = initialize_memory_from_db(user_id)
    st.session_state.conversation = ConversationChain(llm=llm, memory=st.session_state.memory)

st.title(" AI Document Assistant")

mode = st.sidebar.selectbox("Choose mode", ["qa", "summarize", "web_search", "excel_qa"])

# File upload
if mode in ["qa", "summarize"]:
    uploaded_file = st.sidebar.file_uploader("Upload your PDF", type=["pdf"])
    if uploaded_file:
        os.makedirs("pdfs", exist_ok=True)
        with open(f"pdfs/{uploaded_file.name}", "wb") as f:
            f.write(uploaded_file.read())
        pdf_name = uploaded_file.name
    else:
        pdf_name = None

    pdf_type = st.sidebar.selectbox("Select PDF Type", ["General", "Finance", "Medical", "Legal", "Technical"])

if mode == "web_search":
    extra_urls = st.sidebar.text_input("Enter comma-separated URLs (optional)")
else:
    extra_urls = None

if mode == "excel_qa":
    uploaded_excel = st.sidebar.file_uploader("Upload Excel File", type=["xlsx"])
    if uploaded_excel:
        os.makedirs("excels", exist_ok=True)
        with open(f"excels/{uploaded_excel.name}", "wb") as f:
            f.write(uploaded_excel.read())
        excel_file = f"excels/{uploaded_excel.name}"
    else:
        excel_file = None

# --- Chat Message Display 
for msg in st.session_state.memory.chat_memory.messages:
    with st.chat_message(msg.type):
        st.markdown(msg.content)

# --- Chat Input at Bottom
if prompt := st.chat_input("Ask something..."):
    with st.chat_message("human"):
        st.markdown(prompt)
    st.session_state.memory.chat_memory.add_user_message(prompt)
    save_chat_to_db(user_id, "human", prompt)
    
    # Generate response
    if mode == "excel_qa" and excel_file:
        response = answer_excel_question(prompt, excel_file)
    else:
        response = run_pipeline(
            question=prompt,
            mode=mode,
            pdf_name=pdf_name,
            pdf_type=pdf_type,
            extra_urls=extra_urls.split(",") if extra_urls else None
        )

    st.session_state.memory.chat_memory.add_ai_message(response)
    save_chat_to_db(user_id, "ai", response)

    with st.chat_message("ai"):
        if isinstance(response, str) and response.endswith(".png"):
            st.image(response, caption="Generated Chart")
        else:
            st.markdown(response)
