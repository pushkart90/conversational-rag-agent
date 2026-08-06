# 🤖 Conversational RAG Support Agent

A production-style Retrieval-Augmented Generation (RAG) chatbot that allows users to upload PDF documents and ask natural language questions about their content. The application uses semantic search with pgvector, Gemini LLM, WebSockets for real-time communication, and sentiment-based human escalation.

---

## 📌 Project Overview

This project implements an end-to-end Conversational RAG Support Agent inspired by platforms such as **Intercom Fin AI** and **Drift Conversational Cloud**.

The system accepts PDF documents, converts them into embeddings, stores them in PostgreSQL using pgvector, retrieves relevant document chunks through semantic similarity search, and generates grounded responses using Google's Gemini model.

To improve customer support scenarios, the chatbot continuously monitors user sentiment and automatically escalates conversations to a human support agent whenever frustration or explicit help requests are detected.

---

## 🚀 Features

- 📄 Upload PDF documents
- ✂️ Automatic PDF chunking
- 🧠 Sentence Transformer embeddings
- 🗄 PostgreSQL + pgvector vector database
- 🔍 Semantic similarity search
- 🤖 Gemini-powered RAG responses
- 🚫 Hallucination prevention
- 💬 Real-time chat using WebSockets (Flask-SocketIO)
- 😊 Sentiment analysis using TextBlob
- 🚨 Human escalation gateway
- 💾 Conversation history persistence
- 📑 Source document display
- 📊 Similarity score display
- 📝 Markdown response rendering

---

# 🏗 System Architecture

```
                PDF Upload
                     │
                     ▼
            PDF Text Extraction
                     │
                     ▼
             Text Chunking Engine
                     │
                     ▼
      Sentence Transformer Embeddings
                     │
                     ▼
         PostgreSQL + pgvector
                     │
                     ▼
          Semantic Vector Search
                     │
                     ▼
             Retrieved Context
                     │
                     ▼
                Gemini LLM
                     │
                     ▼
            Context-Aware Response
                     │
                     ▼
          Flask-SocketIO WebSocket
                     │
                     ▼
             Live Chat Interface
                     │
                     ▼
      Sentiment & Human Escalation
```

---

# 📂 Project Structure

```
conversational-rag-agent/
│
├── backend/
│   ├── app/
│   │   ├── ingestion/
│   │   ├── llm/
│   │   ├── vectorstore/
│   │   ├── sentiment.py
│   │   └── app.py
│   │
│   └── data/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── docs/
│
├── requirements.txt
├── README.md
└── .gitignore
```

---

# ⚙️ Technologies Used

## Backend

- Python
- Flask
- Flask-SocketIO
- Flask-CORS

## Database

- PostgreSQL
- pgvector

## Embeddings

- Sentence Transformers
- all-MiniLM-L6-v2

## Large Language Model

- Google Gemini API

## Frontend

- HTML
- CSS
- JavaScript

## Other Libraries

- TextBlob
- pypdf
- Requests

---

# ⚙️ Installation

Clone the repository.

```bash
git clone https://github.com/yourusername/conversational-rag-agent.git
```

Move into the project.

```bash
cd conversational-rag-agent
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

# ▶ Running the Project

Start the backend.

```bash
python -m backend.app.app
```

Open the frontend.

```
frontend/index.html
```

Upload a PDF and start chatting.

---

# 💬 Example Workflow

1. Upload a PDF.
2. PDF is chunked into semantic sections.
3. Embeddings are generated.
4. Embeddings are stored in PostgreSQL.
5. User asks a question.
6. Semantic search retrieves relevant chunks.
7. Gemini generates an answer using only retrieved context.
8. Similarity score and source document are displayed.
9. Negative sentiment triggers human escalation.

---

# 🛡 Hallucination Protection

The chatbot is configured to answer **only** from retrieved document context.

If the requested information is unavailable, the chatbot replies:

> "I'm sorry, but that information is not available in the uploaded document."

---

# 🚨 Human Escalation

The application performs real-time sentiment analysis.

Escalation is triggered when:

- User requests a human agent
- Strong negative sentiment is detected

The chatbot returns an escalation message while preserving the conversation state.

---

# 📸 Screenshots

Create a folder named:

```
screenshots/
```

Add screenshots such as:

- Home Screen
- PDF Upload
- Chat Response
- Source & Similarity
- Human Escalation

---

# 🔮 Future Improvements

- Multi-PDF retrieval
- Authentication
- User accounts
- Chat history database
- Streaming responses
- Admin dashboard
- File management
- Conversation analytics
- Docker deployment
- Kubernetes deployment

---

# 👨‍💻 Author

**Pushkar Anand**

B.Tech CSE Student

Conversational RAG Support Agent Project

---

# 📄 License

This project is developed for educational purposes.