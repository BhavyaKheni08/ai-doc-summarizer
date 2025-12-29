<div align="center">

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-FF4B4B.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)

# AI Document Summarizer
</div>

A comprehensive document analysis and summarization system with support for PDFs, Excel files, and web content. Features domain-specific prompts for Finance, Medical, Legal, and Technical documents.

## Features

- **Multi-Format Support**: PDFs, Excel files, and web content
- **Domain-Specific Analysis**: Specialized prompts for different document types
- **RAG Implementation**: Retrieval Augmented Generation for context-aware responses
- **Ensemble Retrieval**: Combines vector and keyword search
- **Web Search Integration**: Live web search for additional context
- **Streamlit UI**: User-friendly web interface

## Tech Stack

- Streamlit
- LangChain
- ChromaDB (vector store)
- BM25 (keyword search)
- Ollama (local LLM)
- PyPDF2 / pdfplumber

## Setup

1. **Install Dependencies**:
   ```bash
   pip install streamlit langchain langchain-community chromadb ollama
   ```

2. **Install Ollama**:
   Download from [ollama.ai](https://ollama.ai) and pull a model:
   ```bash
   ollama pull llama3
   ```

3. **Run the Application**:
   ```bash
   cd webapp
   streamlit run main.py
   ```

## Usage

1. **Upload Documents**: Place PDFs in the `pdfs/` folder
2. **Choose Mode**:
   - **QA Mode**: Ask questions about your documents
   - **Summarize Mode**: Generate document summaries
   - **Web Search Mode**: Combine document knowledge with web search
3. **Select Document Type**: Choose Finance, Medical, Legal, Technical, or General

## Project Structure

```
ai-doc-summarizer/
├── webapp/
│   ├── main.py              # Streamlit app
│   ├── file_parser.py        # Document loading
│   ├── summarizer.py         # LLM integration
│   ├── prompts.py            # Domain-specific prompts
│   ├── utils.py              # Utility functions
│   └── excel_bot.py          # Excel analysis
├── pdfs/                     # Place PDFs here
└── excels/                   # Place Excel files here
```

## Document Types Supported

- **Finance**: Financial reports, statements
- **Medical**: Medical reports, research papers
- **Legal**: Legal documents, contracts
- **Technical**: Technical documentation, manuals
- **General**: Any other document type

