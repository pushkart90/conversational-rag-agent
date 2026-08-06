from textblob import TextBlob

ESCALATION_KEYWORDS = ["agent", "human", "support", "person", "representative", "help me live", "transfer"]

def check_sentiment_and_escalate(user_message, history):
    """
    Evaluates message sentiment and explicit trigger words to determine 
    if session should hand off to a live agent.
    """
    lower_msg = user_message.lower()
    
    # 1. Explicit keyword trigger check
    if any(keyword in lower_msg for keyword in ESCALATION_KEYWORDS):
        return True, "EXPLICIT_HELP_FLAG"

    # 2. Sentiment analysis via TextBlob
    analysis = TextBlob(user_message)
    # Polarity ranges from -1.0 (very negative) to +1.0 (very positive)
    if analysis.sentiment.polarity < -0.4:
        return True, "NEGATIVE_SENTIMENT_THRESHOLD"

    return False, "NORMAL"