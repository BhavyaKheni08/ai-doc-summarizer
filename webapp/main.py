import os
from dotenv import load_dotenv

load_dotenv()

os.environ["USER_AGENT"] = os.getenv("USER_AGENT", "ai-doc-summarizer")

from file_parser import load_all_pdfs, load_web_pages, fetch_live_docs
from utils import split_docs, create_ensemble_retriever, format_docs
from prompts import qa_prompt, summary_prompt,finance_prompt,medical_prompt ,legal_prompt,technical_prompt,finance_summary_prompt,medical_summary_prompt,technical_summary_prompt,legal_summary_prompt
from summarizer import ask_ollama
from langchain_community.document_loaders import PyPDFLoader
from langchain.memory import ConversationBufferMemory
import json

memory = ConversationBufferMemory(return_messages=True)

def load_all_pdfs(filename=None):
    all_docs = []
    pdf_folder = "pdfs"

    if filename:
        pdf_path = os.path.join(pdf_folder, filename)
        if not os.path.exists(pdf_path):
            print(f" File not found: {filename}")
            return []
        loader = PyPDFLoader(pdf_path)
        docs = loader.load()
        for doc in docs:
            doc.metadata["source"] = filename
        return docs

    # Load all if no specific file
    for fname in os.listdir(pdf_folder):
        if fname.endswith(".pdf"):
            path = os.path.join(pdf_folder, fname)
            loader = PyPDFLoader(path)
            docs = loader.load()
            for doc in docs:
                doc.metadata["source"] = fname
            all_docs.extend(docs)
    return all_docs

def run_pipeline(question=None, mode="qa", pdf_name=None, pdf_type="General", extra_urls=None):
    # Step 1: Load PDFs (if mode is QA or summarize)
    docs = []
    if mode in ["qa", "summarize"]:
        docs = load_all_pdfs(pdf_name)

    # Step 2: Load extra web content (if any)
    if extra_urls:
        docs += load_web_pages(extra_urls)

    # Step 3: Add live search (if QA or web_search mode)
    if mode in ["qa", "web_search"] and question:
        docs += fetch_live_docs(question)

    # Step 4: Split all documents
    splits = split_docs(docs)

    # Step 5: If QA or web_search, use retriever
    if mode in ["qa", "web_search"]:
        retriever = create_ensemble_retriever(splits)
        retrieved_docs = retriever.invoke(question)
        context = format_docs(retrieved_docs)

        # Select prompt template by PDF type
        if pdf_type == "Finance":
            prompt_template = finance_prompt
        elif pdf_type == "Medical":
            prompt_template = medical_prompt
        elif pdf_type == "Legal":
            prompt_template = legal_prompt
        elif pdf_type == "Technical":
            prompt_template = technical_prompt
        else:
            prompt_template = qa_prompt

        prompt = prompt_template.format(context=context, question=question or "")

    elif mode == "summarize":
        # Use first 15 splits for summarization
        context = format_docs(splits[:15])

        if pdf_type == "Finance":
            prompt_template = finance_summary_prompt
        elif pdf_type == "Medical":
            prompt_template = medical_summary_prompt
        elif pdf_type == "Legal":
            prompt_template = legal_summary_prompt
        elif pdf_type == "Technical":
            prompt_template = technical_summary_prompt
        else:
            prompt_template = summary_prompt

        prompt = prompt_template.format(context=context)

    else:
        return "Invalid mode."

    # Step 6: Send final prompt to Ollama
    return ask_ollama(prompt)

if __name__ == "__main__":
    mode = input("Enter mode (qa / summarize / web_search): ").strip()

    pdf_name = None
    extra_urls = None

    if mode in ["qa", "summarize"]:
        pdf_name = input("Enter PDF filename (or leave blank to load all): ").strip() or None
    elif mode == "web_search":
        url_input = input("Enter comma-separated URLs to search (or leave blank): ").strip()
        if url_input:
            extra_urls = [url.strip() for url in url_input.split(",")]

    question = input("Enter question (only for qa and web_search mode): ").strip() if mode in ["qa", "web_search"] else None

    result = run_pipeline(  
        question=question,
        mode=mode,
        pdf_name=pdf_name,
        extra_urls=extra_urls
    )

    print("\n Result:\n", result)

# Save to JSON file
def save_chat_to_memory(question, answer, filepath="memory.json"):
    memory = []
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            memory = json.load(f)

    memory.append({"question": question, "answer": answer})

    with open(filepath, "w") as f:
        json.dump(memory, f, indent=2)

def load_memory(filepath="memory.json"):
    if os.path.exists(filepath):
        with open(filepath, "r") as f:
            return json.load(f)
    return []

from excel_bot import answer_excel_question

# Example usage
user_message = "What is the average order value?"
excel_file = "Online_shop_orders.xlsx"

answer = answer_excel_question(user_message, excel_file)
print("LLM Output:\n", result)
print(answer)
