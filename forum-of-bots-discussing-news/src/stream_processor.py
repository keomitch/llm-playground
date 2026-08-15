# src/stream_processor.py
from src import state
from src.conductor import choose_next_role
from src.runner import run_role, run_sage
from src.roles import get_role, SAGE_CODE


def process_stream(user_msg, chat_history, initial_context=None):
    """
    Process a user message through the Forum of Bots.

    Args:
        user_msg (str): The user's question or topic.
        chat_history (list): Gradio chat history.
        initial_context (str, optional): News narrative to prepend as context.

    Yields:
        list: Updated chat history after each bot turn.
    """
    state.reset_state()

    if user_msg:
        state.set_root_question(user_msg)
        state.add_message("user", user_msg, "USER")

    # If initial_context is provided, add as system message
    if initial_context:
        state.add_message("system", initial_context, "System")
        chat_history.append({"role": "assistant", "content": f"**News Context:**\n{initial_context}"})
        yield chat_history

    # Main forum loop
    while True:
        # Check if we've hit the hard cap (max turns)
        if state.is_at_hard_cap():
            sage_summary = run_sage(state.get_history(), state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            chat_history.append({"role": "assistant", "content": f"**[Sage]**\n{sage_summary}"})
            chat_history.append({"role": "assistant", "content": "🏁 *The forum has ended.*"})
            yield chat_history
            break

        history = state.get_history()
        turn = state.get_turn_count()

        # Choose next role
        role_code, reasoning, top_3 = choose_next_role(history, turn)

        # If Sage is chosen, run and break
        if role_code == SAGE_CODE:
            sage_summary = run_sage(history, state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            chat_history.append({"role": "assistant", "content": f"**[Sage]**\n{sage_summary}"})
            chat_history.append({"role": "assistant", "content": "🏁 *The forum has ended.*"})
            yield chat_history
            break

        # Get role details
        role = get_role(role_code)
        if not role:
            chat_history.append({"role": "assistant", "content": f"⚠️ Unknown role: {role_code}"})
            state.increment_turn()
            yield chat_history
            continue

        # Show Conductor's decision
        chat_history.append({"role": "assistant", "content": f"**Conductor**: {role['name']}"})
        yield chat_history

        # Run the bot
        bot_output = run_role(role_code, history, root_question=state.root_question)

        if bot_output.startswith("[ERROR:"):
            print(f"⚠️ Error from {role['name']}: {bot_output[:50]}...")
            state.increment_turn()
            continue

        # Add bot's message to state
        state.add_message(role_code, bot_output, role["name"])

        # Format display
        display = f"**[{role['name']}]**\n{bot_output}\n\n🔄 *Continuing...*"
        chat_history.append({"role": "assistant", "content": display})
        yield chat_history

        # Increment turn count
        state.increment_turn()
