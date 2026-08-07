/**
 * Interactive Dual-Window Human Support Gateway Simulation
 */

document.addEventListener("DOMContentLoaded", () => {
    // 1. Load transferred context from LocalStorage
    loadTransferredHistory();
    loadEscalationReason();
    // 2. Attach Enter key support for both inputs
    document.getElementById("customerInput")?.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendCustomerMessage();
    });

    document.getElementById("agentInput")?.addEventListener("keypress", (e) => {
        if (e.key === "Enter") sendAgentMessage();
    });

    // 3. Initial welcoming agent message
    setTimeout(() => {
        appendAgentMessage("Hello! I am a live support representative. I have received your transferred chat history. How can I assist you today?");
    }, 500);
});

function loadTransferredHistory() {
    const historyPreview = document.getElementById("historyPreview");
    const savedChat = localStorage.getItem("chatHistory");

    if (savedChat && historyPreview) {
        historyPreview.innerHTML = savedChat;
    } else if (historyPreview) {
        historyPreview.innerHTML = "<i>No previous conversation history found.</i>";
    }
}

function sendCustomerMessage() {
    const input = document.getElementById("customerInput");
    if (!input) return;
    const text = input.value.trim();
    if (!text) return;

    appendCustomerMessage(text);
    input.value = "";
}

function sendAgentMessage() {
    const input = document.getElementById("agentInput");
    if (!input) return;
    const text = input.value.trim();
    if (!text) return;

    appendAgentMessage(text);
    input.value = "";
}

function appendCustomerMessage(text) {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    // Add to Customer Box (Self)
    const custBox = document.getElementById("customer-chat-box");
    if (custBox) {
        custBox.appendChild(createBubble(text, time, "msg-customer"));
        custBox.scrollTop = custBox.scrollHeight;
    }

    // Mirror to Agent Box (Incoming Customer Message)
    const agentBox = document.getElementById("agent-chat-box");
    if (agentBox) {
        agentBox.appendChild(createBubble(text, time, "msg-customer", "Customer"));
        agentBox.scrollTop = agentBox.scrollHeight;
    }
}

function appendAgentMessage(text) {
    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    // Add to Agent Box (Self)
    const agentBox = document.getElementById("agent-chat-box");
    if (agentBox) {
        agentBox.appendChild(createBubble(text, time, "msg-agent"));
        agentBox.scrollTop = agentBox.scrollHeight;
    }

    // Mirror to Customer Box (Incoming Agent Message)
    const custBox = document.getElementById("customer-chat-box");
    if (custBox) {
        custBox.appendChild(createBubble(text, time, "msg-agent", "Agent"));
        custBox.scrollTop = custBox.scrollHeight;
    }
}

function createBubble(text, time, className, senderLabel = "") {
    const div = document.createElement("div");
    div.className = `msg-bubble ${className}`;
    
    let labelHtml = senderLabel ? `<div style="font-weight:bold; font-size:11px; margin-bottom:2px;">${senderLabel}</div>` : "";
    div.innerHTML = `
        ${labelHtml}
        <div>${escapeHtml(text)}</div>
        <div class="msg-time">${time}</div>
    `;
    return div;
}

function backToChatbot() {
    window.location.href = "index.html";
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
function loadEscalationReason() {

    const reason = localStorage.getItem("escalationReason");

    if (!reason) return;

    const status = document.querySelector(".status-badge");

    if (!status) return;

    status.innerHTML = `
        <span class="dot"></span>
        🟢 Live Session Connected
        <br>
        <small>Reason:
        <b>${reason}</b></small>
    `;
}