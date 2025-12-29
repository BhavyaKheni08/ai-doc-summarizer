import streamlit as st
from langchain.chains import ConversationChain
from langchain.llms import Ollama 
from langchain.memory import ConversationBufferMemory
from langchain_core.runnables import RunnableLambda, RunnablePassthrough

memory = ConversationBufferMemory(return_messages=True)


llm = Ollama(model="llama2")  

conversation = ConversationChain(
    llm=llm,
    memory=memory,
    verbose=True
)

def ask_ollama(prompt):
    return st.session_state.conversation.run(prompt)

