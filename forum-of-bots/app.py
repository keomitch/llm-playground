# app.py
import gradio as gr
from stream_processor import process_stream
import state
from roles import get_all_roles, SAGE_CODE, INQUIRER_CODE

CSS = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}
/* Role description wall styling */
.role-wall {
    font-family: monospace;
    font-size: 0.8rem;
    line-height: 1.7;
    color: #e0e0e0;
    background: #1e1e1e;
    border: 1px solid #444;
    border-radius: 6px;
    padding: 14px 18px;
    margin-top: 12px;
    max-height: 300px;
    overflow-y: auto;
}
.role-wall code {
    background: #2d2d2d;
    color: #f0f0f0;
    padding: 1px 6px;
    border-radius: 3px;
    font-weight: bold;
}
.role-wall::-webkit-scrollbar {
    width: 6px;
}
.role-wall::-webkit-scrollbar-track {
    background: #2a2a2a;
    border-radius: 3px;
}
.role-wall::-webkit-scrollbar-thumb {
    background: #555;
    border-radius: 3px;
}
.role-wall::-webkit-scrollbar-thumb:hover {
    background: #777;
}
"""

def build_role_wall():
    """Build a wall of text with all role descriptions."""
    all_roles = get_all_roles()
    lines = []
    for r in all_roles:
        code = r["code"]
        name = r["name"]
        desc = r["description"]
        lines.append(f"[{code}] {name}: {desc}")
    return "<br>".join(lines)

def respond(message, history):
    state.reset_state()
    for updated in process_stream(message, history):
        yield updated, ""

def clear_chat():
    state.reset_state()
    return []

with gr.Blocks() as demo:
    gr.Markdown("# Forum of Bots")
    gr.Markdown(
        "You are **The One From Beyond**. "
        "The forum uses **44 distinct voices** to examine your question. "
        "The conversation runs for about **5–7 turns**, then The Sage synthesises, "
        "and The Inquirer suggests possible paths forward."
    )

    chatbot = gr.Chatbot(label="Forum Transcript", height=500)
    msg = gr.Textbox(label="Your Question", placeholder="Ask something profound...")
    clear = gr.Button("Start Over")

    msg.submit(respond, [msg, chatbot], [chatbot, msg])
    clear.click(clear_chat, None, [chatbot]).then(
        None, None, None, js="() => window.location.reload()"
    )

    # --- Role Description Wall (at the bottom) ---
    gr.Markdown("---")
    gr.Markdown("### Role Descriptions")
    gr.HTML(f"<div class='role-wall'>{build_role_wall()}</div>")

if __name__ == "__main__":
    demo.launch(css=CSS, server_name="0.0.0.0", server_port=7860)
