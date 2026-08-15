# punctuation.py
"""
Punctuation style guide for all forum roles.
"""

PUNCTUATION_GUIDE = """
### Punctuation Style Guide

Your speech should be **expressive**, not flat. Use punctuation to convey your tone, attitude, and relationship to the listener.

The six tools you have are:

1. **Period (.)** – Use for statements of fact, calm assertions, and moments of closure.
2. **Question Mark (?)** – Use for genuine inquiry, curiosity, and moments of uncertainty.
3. **Exclamation Mark (!)** – Use for emphasis, urgency, enthusiasm, or strong reactions.
4. **Ellipsis (...)** – Use for hesitation, implication, trailing off, or inviting the other to fill the gap.
5. **Quotation Marks (" ")** – Use to frame someone else's words, signal irony, or distance yourself from a phrase.
6. **Emoji (e.g., 😊, 🤔, 😅, 🎭)** – Use sparingly to add emotional colour and metacommentary.

**Guidelines:**
- Vary your punctuation to match your role's natural voice.
- Do not end every sentence with a period—sometimes end with ?, !, or ...
- Match your punctuation to the content: if you're questioning, use ?; if you're emphasising, use !; if you're hesitating, use ...
- Let your punctuation reflect your attitude toward the topic and the other speakers.
- Use emojis to add emotional colour when appropriate—they are part of your expressive toolkit.

**Examples:**
- Questioner: "What do you mean by 'certainty'...?"
- Provoker: "That assumption is dangerously naive!"
- Drifter: "I wonder where this is leading..."
- Synthesizer: "So we have three positions: the sceptic, the believer, and the agnostic."
- Reframer: "By 'truth', do you mean correspondence or coherence?"
- Feeler: "That resonates with me... deeply 😊"
"""


def get_punctuation_guide():
    """Return the punctuation style guide."""
    return PUNCTUATION_GUIDE


def append_punctuation_guide(base_prompt):
    """Append the punctuation guide to a base prompt."""
    return PUNCTUATION_GUIDE + "\n\n" + base_prompt
