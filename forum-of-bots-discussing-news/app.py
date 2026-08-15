# app.py
import gradio as gr
import logging
import json
from datetime import datetime, timedelta

from src import state
from src.feed_manager import run_startup_discovery
from src.news_cache import refresh_news_cache, get_news_cache
from src.suggestion_engine import get_suggestion_topics
from src.stream_processor import process_stream
from src.config import USER_PROFILE_FILE
from src.profile_updater import update_profile_from_question, record_clicked_suggestion, record_skipped_suggestions

# === Setup logging ===
logging.basicConfig(level=logging.INFO)

# === Load user profile ===
try:
    with open(USER_PROFILE_FILE, "r") as f:
        profile = json.load(f)
except FileNotFoundError:
    profile = {
        "topics": {"world news": 1.0, "politics": 0.8, "economy": 0.7, "technology": 0.6},
        "questions_asked": [],
        "liked_articles": [],
        "skipped_articles": [],
        "clicked_suggestions": [],
        "skipped_suggestions": []
    }
    with open(USER_PROFILE_FILE, "w") as f:
        json.dump(profile, f, indent=2)

# === Startup tasks ===
print("🔍 Discovering new news sources...")
run_startup_discovery(profile)
print("✅ Startup discovery complete.")

print("📰 Fetching news...")
refresh_news_cache(verbose=True)
suggestions = get_suggestion_topics()
print(f"💡 Generated suggestions: {suggestions}")

# Ensure we have exactly 4 suggestions
while len(suggestions) < 4:
    suggestions.append("More news...")

# === Gradio UI ===
def run_forum(message, history):
    state.reset_state()
    today = datetime.now()
    first_day_current = today.replace(day=1)
    last_day_previous = first_day_current - timedelta(days=1)
    month, year = last_day_previous.month, last_day_previous.year

    cache = get_news_cache()
    narrative = cache.get("narrative", {})
    from src.news_orchestrator import format_forum_prompt
    initial_context = format_forum_prompt(message, month, year, narrative)

    for updated in process_stream(message, history, initial_context=initial_context):
        yield updated, ""

    update_profile_from_question(message)
    print("✅ Profile updated with new interests.")


def refresh_suggestions():
    """Record current suggestions as skipped, then generate new ones."""
    global suggestions
    # Record the current suggestions as skipped (disliked)
    if suggestions and len(suggestions) >= 4:
        record_skipped_suggestions(suggestions[:4])
        print(f"📝 Recorded skipped suggestions: {suggestions[:4]}")
    
    # Generate new suggestions
    suggestions = get_suggestion_topics()
    print(f"💡 Refreshed suggestions: {suggestions}")
    while len(suggestions) < 4:
        suggestions.append("More news...")
    return [
        gr.update(value=suggestions[0], variant="primary"),
        gr.update(value=suggestions[1], variant="secondary"),
        gr.update(value=suggestions[2], variant="secondary"),
        gr.update(value=suggestions[3], variant="secondary")
    ]


def clear_chat():
    state.reset_state()
    return []


def handle_suggestion_click(evt: gr.EventData):
    """
    Handles a suggestion button click.
    Uses the button's unique key to look up the correct topic.
    """
    # Get the key of the button that was clicked
    button_key = evt.target.key
    print(f"🔘 Clicked button with key: {button_key}")
    
    # Look up the topic for this key from the global 'suggestions' list
    # Keys are "suggestion_0", "suggestion_1", etc.
    try:
        index = int(button_key.split('_')[1])
        topic = suggestions[index]
    except (IndexError, ValueError, AttributeError):
        # Fallback: use the button's current value if key lookup fails
        topic = evt.target.value
        print(f"⚠️ Key lookup failed, using button value: {topic}")
    
    print(f"🔘 Clicked suggestion: {topic}")
    record_clicked_suggestion(topic)
    return topic, ""  # Set message, clear chat


# === Gradio interface ===
with gr.Blocks() as demo:
    gr.Markdown("# 📰 Forum of Bots: Discussing News")
    gr.Markdown("Click a suggestion below or type your own question.")

    # === Chat Interface ===
    chatbot = gr.Chatbot(label="Forum Transcript", height=500)

    # === Suggestion Buttons with unique keys ===
    with gr.Row():
        btn1 = gr.Button(
            value=suggestions[0],
            variant="primary",
            key="suggestion_0"
        )
        btn2 = gr.Button(
            value=suggestions[1],
            variant="secondary",
            key="suggestion_1"
        )
        btn3 = gr.Button(
            value=suggestions[2],
            variant="secondary",
            key="suggestion_2"
        )
        btn4 = gr.Button(
            value=suggestions[3],
            variant="secondary",
            key="suggestion_3"
        )

    # === Refresh Button ===
    with gr.Row():
        refresh_btn = gr.Button("🔄 Refresh Suggestions", variant="secondary")

    # === Textbox ===
    msg = gr.Textbox(label="Or ask your own question", placeholder="Type your question here...")

    # === Clear Button ===
    clear = gr.Button("Start Over")

    # ============================================================
    # 1. Suggestion button clicks (using key-based lookup)
    # ============================================================
    btn1.click(
        handle_suggestion_click,
        None,
        [msg, chatbot]
    ).then(
        run_forum,
        [msg, chatbot],
        [chatbot, msg]
    ).then(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    btn2.click(
        handle_suggestion_click,
        None,
        [msg, chatbot]
    ).then(
        run_forum,
        [msg, chatbot],
        [chatbot, msg]
    ).then(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    btn3.click(
        handle_suggestion_click,
        None,
        [msg, chatbot]
    ).then(
        run_forum,
        [msg, chatbot],
        [chatbot, msg]
    ).then(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    btn4.click(
        handle_suggestion_click,
        None,
        [msg, chatbot]
    ).then(
        run_forum,
        [msg, chatbot],
        [chatbot, msg]
    ).then(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    # ============================================================
    # 2. Textbox submit
    # ============================================================
    msg.submit(
        run_forum,
        [msg, chatbot],
        [chatbot, msg]
    ).then(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    # ============================================================
    # 3. Refresh button
    # ============================================================
    refresh_btn.click(
        refresh_suggestions,
        None,
        [btn1, btn2, btn3, btn4]
    )

    # ============================================================
    # 4. Clear button
    # ============================================================
    clear.click(clear_chat, None, [chatbot]).then(
        lambda: ("", []),
        None,
        [msg, chatbot]
    )

demo.launch(server_name="0.0.0.0", server_port=7860)
