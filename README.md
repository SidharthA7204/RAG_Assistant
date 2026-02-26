# 🚀 RAG AI Assistant

A full-stack Retrieval-Augmented Generation (RAG) AI assistant that answers company-related queries using a custom knowledge base.

This project demonstrates a production-style RAG architecture using FastAPI, vector search, and Google Gemini.

---

## 📌 Overview

This application allows users to:

- Ask questions about a company knowledge base
- Retrieve relevant document chunks using vector similarity
- Generate grounded responses using an LLM (Gemini)
- Interact via a modern React chat interface

The system ensures answers are generated strictly from retrieved context, preventing hallucinations.

---

## 🏗 Architecture
User Query
↓
Frontend (React Chat UI)
↓
FastAPI Backend
↓
Retriever (Vector Similarity Search)
↓
Top-K Relevant Chunks
↓
Prompt Injection
↓
Gemini LLM
↓
Grounded Response


---

## 🧠 RAG Pipeline

1. User submits a question
2. Query is embedded
3. Cosine similarity retrieves top relevant document chunks
4. Retrieved context is injected into prompt
5. Gemini generates grounded response
6. Response returned to frontend

---

## 🛠 Tech Stack

### Backend
- FastAPI
- Python
- Google Gemini API
- Custom Vector Store (JSON-based)
- Cosine Similarity Retrieval

### Frontend
- React (Vite)
- Modern Chat UI
- Axios for API calls
- Tailwind CSS

---

## 📂 Project Structure
rag-assistant/
│
├── backend/
│ ├── data/
│ │ ├── docs.json
│ │ └── vector_store.json
│ ├── utils/
│ │ └── retriever.py
│ └── server.py
│
├── frontend/
│ ├── src/
│ │ ├── components/
│ │ ├── App.jsx
│ │ └── index.css
│ └── package.json
│
└── README.md


---

## ⚙️ Setup Instructions

### 1️⃣ Backend Setup
`bash
cd backend
pip install -r requirements.txt

Create .env file:GEMINI_API_KEY=your_api_key_here

Run server:python -m uvicorn server:app --reload

Frontend Setup
cd frontend
npm install
npm run dev

Frontend runs at:http://localhost:5173

🎯 Features

✅ Retrieval-Augmented Generation
✅ Context-Grounded Responses
✅ Custom Knowledge Base
✅ Vector Similarity Search
✅ Clean Chat UI
✅ Modular Backend Design
✅ Production-style Architecture

📊 Example Response:{
  "reply": "Employees can reset their password via the company portal under Settings > Security.",
  "retrievedChunks": 3
}

🚀 Future Improvements

Replace JSON vector store with FAISS

Add authentication layer

Add streaming responses

Add conversation memory

Deploy using Docker

👨‍💻 Author

Sidharth A
AI / Python Developer
