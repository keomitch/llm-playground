# formatters.py
# Message formatting and fallback responses

def build_conductor_message(next_speaker, reasoning, top_3):
    """Build the Conductor's decision message for the UI."""
    top_3_text = ""
    chosen_display = f"**{next_speaker}**"

    if top_3:
        chosen_score = None
        for name, score in top_3:
            if name == next_speaker:
                chosen_score = score
                break
        if chosen_score is not None:
            chosen_display = f"**{next_speaker}** (Score: {chosen_score})"
        runner_ups = []
        for name, score in top_3:
            if name != next_speaker:
                runner_ups.append(f"{name} ({score})")
        if runner_ups:
            top_3_text = f" Other strong contenders: {', '.join(runner_ups)}."

    if reasoning and reasoning.strip():
        return f"**The Conductor**:\nI choose {chosen_display}. {reasoning}{top_3_text}"
    else:
        return f"**The Conductor**:\nI choose {chosen_display}.{top_3_text}"


def build_bot_display(next_speaker, bot_output, extra, stop):
    """Build the bot's message display."""
    display = f"**{next_speaker}**:\n{bot_output}\n\n{extra}"
    return display


def get_bot_fallback(next_speaker):
    """Return a fallback message for a bot when its response is empty."""
    fallbacks = {
        "The Instinct": "I feel like I've been circling this long enough. Let's hear what someone else has to say.",
        "The Architect": "I see the structure forming. Let's bring in another perspective.",
        "The Sentinel": "I have a lingering doubt, but I'll hold it for now.",
        "The Curious": "I wonder if there's something we're all missing.",
        "The Archivist": "I recall something relevant, but I'd want to confirm it before speaking.",
        "The Weaver": "I see a thread connecting this to something else.",
        "The Dreamer": "What if the conversation itself is the answer we're looking for?",
        "The Witness": "I notice we're circling a few key ideas.",
        "The Fool": "What if we've been taking this too seriously?",
        "The Sculptor": "The language is shaping up. Let's bring in another voice.",
        "The Reframer": "I notice the conversation may be stuck. Let's try a different angle."
    }
    return fallbacks.get(next_speaker, "[PAUSE] I need a moment.")


def get_extra_and_stop(bot_output):
    """Determine the extra text and stop flag based on bot output."""
    extra = ""
    stop = False
    if "[PAUSE]" in bot_output:
        bot_output = bot_output.replace("[PAUSE]", "").strip()
        extra = "⏸️ *Waiting for The One From Beyond...*"
        stop = True
    elif "[END]" in bot_output:
        bot_output = bot_output.replace("[END]", "").strip()
        extra = "🏁 *The Forum has ended.*"
        stop = True
    else:
        extra = "🔄 *Continuing...*"
    return bot_output, extra, stop
