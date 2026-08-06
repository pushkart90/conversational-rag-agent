from backend.app.vectorstore.search_embeddings import retrieve_chunks
from backend.app.llm.gemini_client import ask_gemini


# ==========================================================
# Configuration
# ==========================================================

SIMILARITY_THRESHOLD = 0.35


# ==========================================================
# Build Conversation History
# ==========================================================

def build_conversation(history):
    """
    Convert chat history into a readable conversation.
    Only the latest messages are kept to avoid huge prompts.
    """

    if not history:
        return "No previous conversation."

    conversation = ""

    for message in history[-8:]:

        role = "User" if message["role"] == "user" else "Assistant"

        conversation += f"{role}: {message['content']}\n"

    return conversation


# ==========================================================
# Build Search Query
# ==========================================================

import re

# Expand common abbreviations
QUERY_EXPANSIONS = {
    "CT": "Computational Thinking",
    "AI": "Artificial Intelligence",
    "ML": "Machine Learning",
}
DOMAIN_HINTS = {
    "decomposition": "decomposition in Computational Thinking",
    "abstraction": "abstraction in Computational Thinking",
    "algorithm": "algorithm design in Computational Thinking",
    "pattern recognition": "pattern recognition in Computational Thinking",
}


def build_search_query(question, history):
    """
    Build a retrieval-friendly search query.

    Features:
    1. Expands abbreviations (CT -> Computational Thinking)
    2. Handles follow-up questions
    3. Uses previous user topic only when needed
    4. Avoids using the current question as the previous topic
    """

    query = question.strip()

    # ----------------------------------------
    # Expand abbreviations
    # ----------------------------------------

    for short, full in QUERY_EXPANSIONS.items():
        query = re.sub(
            rf"\b{re.escape(short)}\b",
            full,
            query,
            flags=re.IGNORECASE
        )
    # ----------------------------------------
    # Expand domain-specific keywords
    # ----------------------------------------

    lower_query = query.lower()

    for keyword, expanded in DOMAIN_HINTS.items():

        if keyword in lower_query and "computational thinking" not in lower_query:

            query = re.sub(
                keyword,
                expanded,
                query,
                flags=re.IGNORECASE
            )

            break

    lower = query.lower()

    # ----------------------------------------
    # Detect follow-up questions
    # ----------------------------------------

    followup_keywords = [
        "it",
        "this",
        "that",
        "they",
        "them",
        "these",
        "those",
        "example",
        "examples",
        "more",
        "continue",
        "why",
        "summarize",
        "summary",
        "simplify",
        "explain",
        "elaborate"
    ]

    is_followup = any(
        keyword in lower
        for keyword in followup_keywords
    )

    if not history or not is_followup:
        return query

    # ----------------------------------------
    # Find previous DIFFERENT user message
    # ----------------------------------------

    previous_topic = None

    for msg in reversed(history):

        if msg["role"] != "user":
            continue

        previous = msg["content"].strip()

        if previous.lower() != question.strip().lower():
            previous_topic = previous
            break
            
    if previous_topic is None:
        return query

    # ----------------------------------------
    # Build contextual retrieval query
    # ----------------------------------------
    return (
        f"{previous_topic}\n"
        f"{query}"
    )


# ==========================================================
# Main Chat Function
# ==========================================================

import re
from backend.app.vectorstore.search_embeddings import retrieve_chunks
from backend.app.llm.gemini_client import ask_gemini

SIMILARITY_THRESHOLD = 0.35

def get_answer(question, history=None):
    if history is None:
        history = []

    conversation = build_conversation(history)
    search_query = build_search_query(question, history)
    print("\n==============================")
    print("SEARCH QUERY")
    print(search_query)
    print("==============================")
    chunks = retrieve_chunks(search_query)
    print("\nTOP RETRIEVED CHUNKS")
    for c in chunks:
        print("--------------------------------")
        print("PDF:", c[0])
        print("Chunk:", c[1])
        print("Similarity:", c[3])
        print(c[2][:300])   # first 300 characters
    
    if not chunks:
        return {
            "answer": "No document has been indexed yet. Please upload a PDF first.",
            "source": "No Source",
            "similarity": 0.0,
            "citations": []
        }

    highest_similarity = float(chunks[0][3])

    # 1. Select Source & Build Prompt
    if highest_similarity >= SIMILARITY_THRESHOLD:
        source = chunks[0][0]
        context = ""
        for chunk in chunks:
            context += (
                f"\n========== {chunk[0]} | Chunk {chunk[1]} ==========\n"
                f"{chunk[2]}\n"
                f"(Similarity: {chunk[3]:.4f})\n"
            )

        prompt = f"""
You are a Retrieval-Augmented Generation (RAG) assistant.
Your ONLY source of truth is the DOCUMENT below.

DOCUMENT:
{context}

PREVIOUS CONVERSATION:
{conversation}

QUESTION:
{question}

STRICT RULES

1. Answer ONLY using the DOCUMENT.

2. If the user's question is a follow-up such as:
- tell me more
- explain further
- elaborate
- summarize
- give examples
- explain in detail
- explain more
- i want to know more about it 
- continue 
- what happened next
- go on
- carry on 
- i am all ears
then expand or rephrase the information already present in the DOCUMENT.

3. Only reply:
"I'm sorry, but that information is not available in the uploaded document."

if the DOCUMENT contains no relevant information at all.

4. Do not invent facts that are not present in the DOCUMENT.
"""
    else:
        return {
            

        "answer":
        "I'm sorry, but that information is not available in the uploaded document.",

        "source":
        "No Matching Document",

        "similarity":
        round(highest_similarity * 100, 2),

        "citations":
        []

    }

    # 2. Call Gemini API with Fallback
    try:
        answer = ask_gemini(prompt)
    except Exception as e:
        print(f"\n[ERROR] Gemini API call failed: {e}\n")
        answer = f"⚠️ Gemini API is currently unavailable. Reason: {str(e)}"

    # 3. Format Citations
    citations = []
    if highest_similarity >= SIMILARITY_THRESHOLD:
        for chunk in chunks:
            citations.append({
                "pdf_name": chunk[0],
                "chunk_number": chunk[1],
                "similarity": round(float(chunk[3]) * 100, 2)
            })

    return {
        "answer": answer,
        "source": source,
        "similarity": round(highest_similarity * 100, 2),
        "citations": citations
    }

# ==========================================================
# Command Line Testing
# ==========================================================

if __name__ == "__main__":

    print("=" * 60)
    print("HYBRID RAG CHATBOT")
    print("=" * 60)

    history = []

    while True:

        question = input("\nYou: ").strip()

        if not question:
            continue

        if question.lower() in ["exit", "quit"]:

            print("\nGoodbye!")
            break

        try:

            result = get_answer(question, history)

            print("\n" + "=" * 60)
            print("Source      :", result["source"])
            print("Similarity  :", f"{result['similarity']:.4f}")
            print("=" * 60)

            print("\nAI:\n")
            print(result["answer"])

            history.append({
                "role": "user",
                "content": question
            })

            history.append({
                "role": "assistant",
                "content": result["answer"]
            })

        except KeyboardInterrupt:

            print("\n\nInterrupted by user.")
            break

        except Exception as error:

            print("\nAn error occurred:")
            print(error)