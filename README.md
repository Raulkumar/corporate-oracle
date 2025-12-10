# 🔮 The Corporate Oracle

An AI-powered "Retrieval-Augmented Generation" (RAG) tool that allows users to chat with their documents. Upload a PDF manual, and the Oracle will answer questions based strictly on the document's content, citing the specific context used.

## 🚀 Features
- **Semantic Search:** Uses Vector Embeddings (Gemini Text-Embedding-004) to understand the *meaning* of your question, not just keywords.
- **Strict Context:** The AI is instructed to answer *only* using the provided PDF, reducing hallucinations.
- **Local Vector DB:** Uses LanceDB (Serverless) for fast, on-device vector storage.
- **Multimodal Brain:** Powered by Google Gemini 1.5 Flash.

## 🛠️ Tech Stack
- **Frontend:** Streamlit
- **Backend:** Python
- **Database:** LanceDB (Vector Store)
- **AI Models:** Google Gemini 1.5 Flash (Chat), Text-Embedding-004 (Vectors)
- **PDF Processing:** PyPDF

## ⚙️ Installation

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/corporate-oracle.git](https://github.com/YOUR_USERNAME/corporate-oracle.git)
   cd corporate-oracle