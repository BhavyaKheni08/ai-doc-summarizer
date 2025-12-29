from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.retrievers import BM25Retriever
from langchain.retrievers import EnsembleRetriever
from langchain_huggingface import HuggingFaceEmbeddings

splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
embedding_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L12-v2")

def split_docs(docs):
    return splitter.split_documents(docs)

def create_ensemble_retriever(splits):
    vectorstore = Chroma.from_documents(splits, embedding_model)
    vector_retriever = vectorstore.as_retriever()
    keyword_retriever = BM25Retriever.from_documents(splits)
    return EnsembleRetriever(
        retrievers=[vector_retriever, keyword_retriever],
        weights=[0.7, 0.3]
    )

def format_docs(docs):
    return "\n\n".join(
        f"{doc.page_content}\n(Source: {doc.metadata.get('source', 'N/A')})" for doc in docs
    )
