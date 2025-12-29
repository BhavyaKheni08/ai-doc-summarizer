import os
import bs4
from langchain_community.document_loaders import WebBaseLoader, PyPDFLoader
from langchain_core.documents import Document
from langchain_community.tools.tavily_search import TavilySearchResults

import os
from dotenv import load_dotenv

load_dotenv()

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
if TAVILY_API_KEY:
    os.environ["TAVILY_API_KEY"] = TAVILY_API_KEY
def load_all_pdfs(filename=None):
    folder = "pdfs"
    docs = []

    if filename:
        file_path = os.path.join(folder, filename + ".pdf")
        if not os.path.exists(file_path):
            raise FileNotFoundError(f" File not found: {filename}.pdf in /pdfs folder")
        files = [file_path]
    else:
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".pdf")]

    for path in files:
        loader = PyPDFLoader(path)
        file_docs = loader.load()
        for doc in file_docs:
            doc.metadata["source"] = os.path.basename(path)
        docs.extend(file_docs)

    return docs

def load_web_pages(urls):
    web_loader = WebBaseLoader(
        web_paths=urls,
        bs_kwargs=dict(
            parse_only=bs4.SoupStrainer(class_=("post-content", "post-title", "post-header"))
        )
    )
    web_docs = web_loader.load()
    for doc in web_docs:
        doc.metadata["source"] = doc.metadata.get("source", doc.metadata.get("title", "web-article"))
    return web_docs

def fetch_live_docs(question):
    search_tool = TavilySearchResults()
    results = search_tool.run(question)
    docs = []
    for res in results:
        content = res.get("content") or res.get("snippet") or str(res)
        source = res.get("url") or "live-web"
        docs.append(Document(page_content=content, metadata={"source": source}))
    return docs
