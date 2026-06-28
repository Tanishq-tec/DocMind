DocMind – AI-Powered PDF Intelligence

DocMind is a Retrieval-Augmented Generation (RAG) application that enables users to interact with PDF documents using natural language. Upload a PDF, ask questions, and receive context-aware answers grounded strictly in the document's content.

Built with Streamlit, LangChain, FAISS, OpenRouter, and OpenAI Embeddings, DocMind combines document retrieval and conversational AI to transform static PDFs into an interactive knowledge assistant.

✨ Features
📂 Upload and analyze PDF documents
🔍 Semantic search using vector embeddings
🤖 Conversational Q&A powered by LLMs
📚 Answers grounded in document content
💬 Multi-turn conversation support
📊 Document statistics and activity tracking
📈 Conversation analytics dashboard
🎨 Modern and responsive Streamlit UI
⚡ FAISS vector database for fast retrieval

🛠️ Tech Stack
Frontend: Streamlit
LLM Framework: LangChain
Vector Store: FAISS
Embeddings: OpenAI Embeddings
LLM Provider: OpenRouter
Document Processing: PyPDFLoader
Language: Python

🚀 How It Works
Upload a PDF document.
The document is split into semantic chunks.
Embeddings are generated and stored in a FAISS vector database.
User questions are matched against the most relevant document chunks.
The LLM generates answers using only the retrieved document context.

🎯 Use Cases
Research Paper Analysis
Study Material Q&A
Business Document Exploration
Technical Documentation Search
Policy & Compliance Review
Knowledge Base Assistant

📷 Demo
Upload a PDF → Ask Questions → Get Accurate Document-Based Answers
