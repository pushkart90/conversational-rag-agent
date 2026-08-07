// ==========================================
// Base Configuration
// ==========================================
const API_BASE_URL = "http://127.0.0.1:5000";
let conversationHistory = [];

// Initialize Socket.IO Client
const socket = io(API_BASE_URL, {
    transports: ["polling", "websocket"],
    reconnection: true
});

// Dynamic DOM Accessors
const getChatBox = () => document.getElementById("chat-box");
const getQuestionInput = () => document.getElementById("question");
const getSendButton = () => document.getElementById("sendBtn");
const getUploadButton = () => document.getElementById("uploadBtn");
const getFileInput = () => document.getElementById("pdfFile");
const getPdfHeaderDiv = () => document.getElementById("currentPdf") || document.querySelector(".current-pdf");

// ==========================================
// WebSocket Listeners
// ==========================================
socket.on("connect", () => {
    console.log("✅ Connected to WebSocket! Session ID:", socket.id);
});

socket.on("connect_error", (err) => {
    console.error("❌ WebSocket Connection Error:", err);
});

socket.on("chat_response", (data) => {
    console.log("📩 WebSocket Response Received:", data);
    
    const sendBtn = getSendButton();
    if (sendBtn) sendBtn.disabled = false;

    if (data.error) {
        appendErrorMessage(data.error);
        return;
    }
if (data.escalated) {

    appendBotMessage(data);

    localStorage.setItem(
        "escalationReason",
        data.escalation_reason || "EXPLICIT_HELP_FLAG"
    );

    saveChatHistory();


    setTimeout(() => {
        window.location.href = "human_chat.html";
    }, 1200);

    return;}


appendBotMessage(data);

if (data.answer) {
    conversationHistory.push({
        role: "assistant",
        content: data.answer
    });
}

saveChatHistory(); });

// ==========================================
// Lifecycle Handler
// ==========================================
document.addEventListener("DOMContentLoaded", () => {
    console.log("RAG Chatbot Loaded");

    loadPdfHeader();
    loadChatHistory();

    const questionInput = getQuestionInput();
    if (questionInput) {
        questionInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter" && !e.shiftKey) {
                e.preventDefault();
                sendQuestion();
            }
        });
    }
});

// ==========================================
// State & LocalStorage Helpers
// ==========================================
function updatePdfHeader(filename) {
    const pdfDiv = getPdfHeaderDiv();
    if (pdfDiv && filename) {
        pdfDiv.innerHTML = `📄 Current PDF : <b>${escapeHtml(filename)}</b>`;
        localStorage.setItem("currentPdf", filename);
    }
}

function loadPdfHeader() {
    const savedPdf = localStorage.getItem("currentPdf");
    const pdfDiv = getPdfHeaderDiv();
    
    if (pdfDiv) {
        if (savedPdf && savedPdf !== "No PDF Uploaded") {
            pdfDiv.innerHTML = `📄 Current PDF : <b>${escapeHtml(savedPdf)}</b>`;
        } else {
            pdfDiv.innerHTML = `📄 No PDF Uploaded`;
        }
    }
}

function saveChatHistory() {
    const chatBox = getChatBox();
    if (chatBox) {
        localStorage.setItem("chatHistory", chatBox.innerHTML);
    }
}

function loadChatHistory() {
    const chatBox = getChatBox();
    const savedChat = localStorage.getItem("chatHistory");
    if (savedChat && chatBox) {
        chatBox.innerHTML = savedChat;
        chatBox.scrollTop = chatBox.scrollHeight;
    }
}

// ==========================================
// 1. PDF Upload Handler
// ==========================================
async function uploadPDF(event) {
    if (event) event.preventDefault();

    const fileInput = getFileInput();
    const uploadBtn = getUploadButton();

    if (!fileInput || !fileInput.files || fileInput.files.length === 0) {
        alert("Please select a PDF file first.");
        return;
    }

    const file = fileInput.files[0];
    const formData = new FormData();
    formData.append("file", file);

    if (uploadBtn) uploadBtn.innerText = "⏳ Uploading...";

    try {
        const response = await fetch(`${API_BASE_URL}/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (response.ok && data.success) {
            // Update Header and LocalStorage
            updatePdfHeader(data.filename);

            // Append System Message to Chat
            appendSystemMessage(`📄 PDF Uploaded Successfully: <b>${escapeHtml(data.filename)}</b> (${data.chunks} Chunks Indexed)`);
            
            saveChatHistory();
            fileInput.value = "";
            alert(`✅ ${data.message || "PDF uploaded and indexed successfully!"}`);
        } else {
            alert(`❌ Upload failed: ${data.message || "Unknown error"}`);
        }
    } catch (error) {
        console.error("Upload error:", error);
        alert("❌ Error connecting to backend server.");
    } finally {
        if (uploadBtn) uploadBtn.innerText = "📄 Upload PDF";
    }
}

// ==========================================
// 2. Chat Messaging Handler (WebSocket)
// ==========================================
function sendQuestion() {
    const questionInput = getQuestionInput();
    const sendBtn = getSendButton();

    if (!questionInput) return;
    const question = questionInput.value.trim();
    if (!question) return;

    if (!socket.connected) {
        appendErrorMessage("WebSocket disconnected. Attempting to reconnect...");
        socket.connect();
        return;
    }

    appendUserMessage(question);
    conversationHistory.push({ role: "user", content: question });

    questionInput.value = "";
    if (sendBtn) sendBtn.disabled = true;

    socket.emit("chat_message", {
        question: question,
        history: conversationHistory
    });

    saveChatHistory();
}

// ==========================================
// 3. UI Renderer Helpers
// ==========================================
function appendUserMessage(text) {
    const chatBox = getChatBox();
    if (!chatBox) return;

    const div = document.createElement("div");
    div.style.cssText = "display: flex; justify-content: flex-end; margin-bottom: 12px;";
    div.innerHTML = `
        <div style="background-color: #0084ff; color: white; padding: 10px 16px; border-radius: 18px 18px 0px 18px; max-width: 75%; font-size: 14px; line-height: 1.4; word-wrap: break-word;">
            ${escapeHtml(text)}
        </div>
    `;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function appendBotMessage(data) {
    const chatBox = getChatBox();
    if (!chatBox) return;

    let parsedAnswer = data.answer || "";
    if (typeof marked !== "undefined" && marked.parse) {
        parsedAnswer = marked.parse(parsedAnswer);
    } else {
        parsedAnswer = escapeHtml(parsedAnswer);
    }

    let simBadge = "";
    if (data.similarity > 0) {
        let simVal = data.similarity > 1 ? data.similarity : data.similarity * 100;
        simBadge = ` | Similarity: ${simVal.toFixed(2)}%`;
    }

    // Source display logic
    let sourceName = data.source || "Uploaded PDF";

    // Synchronize top PDF header automatically if a valid filename is retrieved
    if (sourceName && sourceName !== "No Matching Document" && sourceName !== "Human Escalation Gateway" && sourceName !== "Unknown") {
        updatePdfHeader(sourceName);
    }

    let metaBadge = "";
    if (data.escalated) {
        metaBadge = `<div style="margin-top: 8px; font-size: 12px; color: #d9534f; font-weight: bold;">🚨 Escalated to Live Support Agent (${escapeHtml(data.escalation_reason || "HANDOFF")})</div>`;
    } else if (sourceName) {
        metaBadge = `<div style="margin-top: 8px; font-size: 12px; color: #666; background: #eef2f5; padding: 4px 8px; border-radius: 4px; display: inline-block;">📄 ${escapeHtml(sourceName)}${simBadge}</div>`;
    }

    const div = document.createElement("div");
    div.style.cssText = "display: flex; justify-content: flex-start; margin-bottom: 16px;";
    div.innerHTML = `
        <div style="background-color: #ffffff; border: 1px solid #e0e0e0; color: #333; padding: 12px 16px; border-radius: 18px 18px 18px 0px; max-width: 80%; font-size: 14px; line-height: 1.5; box-shadow: 0 1px 3px rgba(0,0,0,0.05);">
            <div style="font-weight: bold; margin-bottom: 4px; color: #4a4a4a; font-size: 12px;">🤖 AI Assistant</div>
            <div>${parsedAnswer}</div>
            ${metaBadge}
        </div>
    `;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function appendSystemMessage(htmlText) {
    const chatBox = getChatBox();
    if (!chatBox) return;

    const div = document.createElement("div");
    div.style.cssText = "text-align: center; margin: 12px 0;";
    div.innerHTML = `<span style="background: #e7f3ff; color: #1877f2; font-size: 12px; padding: 6px 14px; border-radius: 20px; font-weight: 500;">${htmlText}</span>`;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function appendErrorMessage(errorText) {
    const chatBox = getChatBox();
    if (!chatBox) return;

    const div = document.createElement("div");
    div.style.cssText = "display: flex; justify-content: flex-start; margin-bottom: 12px;";
    div.innerHTML = `<div style="background-color: #ffebe9; border: 1px solid #ffc0c0; color: #cf222e; padding: 10px 14px; border-radius: 12px; font-size: 13px;">⚠️ <b>Error:</b> ${escapeHtml(errorText)}</div>`;
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
}

// ==========================================
// 4. Clear Chat Handler
// ==========================================
function clearChat() {
    const chatBox = getChatBox();
    if (chatBox) chatBox.innerHTML = "";
    conversationHistory = [];
    localStorage.removeItem("currentPdf");
    localStorage.removeItem("chatHistory");
    updatePdfHeader("No PDF Uploaded");
}

function escapeHtml(text) {
    if (typeof text !== "string") return text;
    return text
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#039;");
}

// Export for global event handling
window.uploadPDF = uploadPDF;
window.sendQuestion = sendQuestion;
window.clearChat = clearChat; 