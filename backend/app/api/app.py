import os
import traceback
from werkzeug.utils import secure_filename
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from textblob import TextBlob

# Internal module imports
from backend.app.llm.rag_chatbot import get_answer
from backend.app.vectorstore.store_embeddings import store_pdf_embeddings

# ==========================================================
# Application & SocketIO Setup
# ==========================================================
app = Flask(__name__)

# Allow cross-origin requests globally
CORS(app, resources={r"/*": {"origins": "*"}})

# Initialize SocketIO for real-time bi-directional messaging
socketio = SocketIO(
    app, 
    cors_allowed_origins="*",
    async_mode="threading"
)

# ==========================================================
# Configuration & Directory Setup
# ==========================================================
UPLOAD_FOLDER = os.path.join("backend", "data")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Keyword triggers for live human agent escalation
ESCALATION_KEYWORDS = [
    "agent", "human", "support", "person", "representative", 
    "help me live", "transfer", "talk to human", "real person",
    "customer care",
    "customer support",
    "representative",
    "live agent",
    "real person",
    "help me",
    "call",
    "transfer",
    "baat karao",
    "custome care"
]

# ==========================================================
# Sentiment & Escalation Processor
# ==========================================================
def check_sentiment_and_escalate(user_message):
    """
    Evaluates real-time message sentiment and trigger words to determine
    if the session should hand off to a live human agent.
    """
    lower_msg = user_message.lower()

    # 1. Keyword check
    if any(keyword in lower_msg for keyword in ESCALATION_KEYWORDS):
        return True, "EXPLICIT_HELP_FLAG"

    # 2. Sentiment analysis via TextBlob (Polarity < -0.4 denotes high frustration)
    analysis = TextBlob(user_message)
    if analysis.sentiment.polarity < -0.4:
        return True, "NEGATIVE_SENTIMENT_THRESHOLD"

    return False, "NORMAL"

# ==========================================================
# HTTP Routes
# ==========================================================

@app.route("/")
def home():
    return jsonify({
        "status": "online",
        "message": "Hybrid RAG Chatbot API is running successfully!"
    }), 200

# ----------------------------------------------------------
# HTTP Chat Route (Backward Compatibility)
# ----------------------------------------------------------
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    question = data.get("question")
    history = data.get("history", [])

    if not question:
        return jsonify({"error": "Question is required."}), 400

    should_escalate, reason = check_sentiment_and_escalate(question)

    if should_escalate:
        return jsonify({
            "question": question,
            "answer": "🚨 **Human Agent Escalation Triggered**: High frustration or explicit request detected. Your chat state is being transferred to a live human support agent.",
            "source": "Human Escalation Gateway",
            "escalated": True,
            "escalation_reason": reason,
            "similarity": 0.0,
            "citations": []
        }), 200

    try:
        result = get_answer(question, history)

        return jsonify({
            "question": question,
            "answer": result.get("answer", ""),
            "source": result.get("source", "Uploaded PDF"),
            "similarity": result.get("similarity", 0.0),
            "citations": result.get("citations", []),
            "escalated": False
        }), 200

    except Exception as e:
        print("\n========== CHAT ERROR ==========")
        traceback.print_exc()
        print("================================\n")
        return jsonify({"error": str(e)}), 500

# ----------------------------------------------------------
# PDF Upload Route (HTTP Multipart Upload)
# ----------------------------------------------------------
@app.route("/upload", methods=["POST"])
def upload_pdf():
    if "file" not in request.files:
        return jsonify({
            "success": False,
            "message": "No file parameter found in request."
        }), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({
            "success": False,
            "message": "Please choose a PDF file."
        }), 400

    if not file.filename.lower().endswith(".pdf"):
        return jsonify({
            "success": False,
            "message": "Only PDF files are allowed."
        }), 400

    try:
        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(save_path)

        print("\n===============================")
        print(f"PDF Uploaded Successfully: {filename}")
        print("===============================\n")

        chunks = store_pdf_embeddings(save_path)

        return jsonify({
            "success": True,
            "message": "PDF uploaded and indexed successfully!",
            "filename": filename,
            "chunks": chunks
        }), 200

    except Exception as e:
        print("\n========== UPLOAD ERROR ==========")
        traceback.print_exc()
        print("==================================\n")
        return jsonify({
            "success": False,
            "message": f"Upload processing failed: {str(e)}"
        }), 500

# ==========================================================
# WebSocket Event Handlers (Socket.IO)
# ==========================================================

@socketio.on("connect")
def handle_connect():
    print(f"\n[WebSocket] Client connected: {request.sid}")

@socketio.on("disconnect")
def handle_disconnect():
    print(f"[WebSocket] Client disconnected: {request.sid}\n")

@socketio.on("chat_message")
def handle_chat_message(data):
    """
    Handles WebSocket queries, sentiment escalation checks,
    and returns exact PDF source filenames.
    """
    data = data or {}
    question = data.get("question")
    history = data.get("history", [])

    if not question:
        emit("chat_response", {"error": "Question is required."})
        return

    should_escalate, reason = check_sentiment_and_escalate(question)

    if should_escalate:
        emit("chat_response", {
            "question": question,
            "answer": "🚨 **Human Agent Escalation Triggered**: High frustration or explicit request detected. Your chat state is being transferred to a live human support agent.",
            "source": "Human Escalation Gateway",
            "similarity": 0.0,
            "citations": [],
            "escalated": True,
            "escalation_reason": reason
        })
        return

    try:
        result = get_answer(question, history)

        emit("chat_response", {
            "question": question,
            "answer": result.get("answer", ""),
            "source": result.get("source", "Uploaded PDF"),
            "similarity": result.get("similarity", 0.0),
            "citations": result.get("citations", []),
            "escalated": False
        })

    except Exception as e:
        print("\n========== WEBSOCKET CHAT ERROR ==========")
        traceback.print_exc()
        print("==========================================\n")
        emit("chat_response", {"error": str(e)})

# ==========================================================
# Server Execution
# ==========================================================
if __name__ == "__main__":
    socketio.run(app, host="127.0.0.1", port=5000, debug=True)