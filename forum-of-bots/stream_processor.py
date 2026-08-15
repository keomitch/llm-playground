# stream_processor.py
import state
from conductor import choose_next_role
from runner import run_role, run_sage
from roles import get_role, SAGE_CODE, INQUIRER_CODE
from history_manager import append_message
from formatters import build_conductor_message, get_extra_and_stop


def process_stream(user_msg, chat_history):
    # Reset state for new question
    state.reset_state()
    if user_msg:
        state.set_root_question(user_msg)
        state.add_message("user", user_msg, "USER")
        append_message("user", user_msg)
        chat_history.append({"role": "user", "content": user_msg})
        yield chat_history

    # If the forum was paused and the user just responded, resume
    if state.is_paused():
        state.set_forum_state("RUNNING")

    # Main loop
    while True:
        # Check hard cap
        if state.is_at_hard_cap():
            sage_summary = run_sage(state.get_history(), state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            chat_history.append({"role": "assistant", "content": f"**[Sage]**\n{sage_summary}"})
            # Then Inquirer
            inquirer_output = run_role(INQUIRER_CODE, state.get_history(), state.root_question)
            state.add_message(INQUIRER_CODE, inquirer_output, "Inquirer")
            chat_history.append({"role": "assistant", "content": f"**[Inquirer]**\n{inquirer_output}"})
            chat_history.append({"role": "assistant", "content": "⏸️ *The forum is waiting for your response.*"})
            state.set_forum_state("PAUSED_FOR_USER")
            yield chat_history
            break

        history = state.get_history()
        turn = state.get_turn_count()

        # Choose the next role
        role_code, reasoning, top_3 = choose_next_role(history, turn)

        # --- Display Conductor's decision ---
        role = get_role(role_code)
        if role:
            role_display = f"**Conductor**: {role['name']} (score in top 3)"
            if top_3:
                top_names = []
                for code, score in top_3:
                    r = get_role(code)
                    if r:
                        top_names.append(f"{r['name']} ({score})")
                    else:
                        top_names.append(f"{code} ({score})")
                role_display += f" — other contenders: {', '.join(top_names[:2])}"
            chat_history.append({"role": "assistant", "content": role_display})
        else:
            chat_history.append({"role": "assistant", "content": f"**Conductor**: {role_code}"})
        yield chat_history

        # --- If Sage, run Sage then Inquirer then pause ---
        if role_code == SAGE_CODE:
            sage_summary = run_sage(history, state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            chat_history.append({"role": "assistant", "content": f"**[Sage]**\n{sage_summary}"})
            yield chat_history

            # Now run the Inquirer
            inquirer_output = run_role(INQUIRER_CODE, state.get_history(), state.root_question)
            state.add_message(INQUIRER_CODE, inquirer_output, "Inquirer")
            chat_history.append({"role": "assistant", "content": f"**[Inquirer]**\n{inquirer_output}"})
            chat_history.append({"role": "assistant", "content": "⏸️ *The forum is waiting for your response.*"})
            yield chat_history

            # Pause and wait for user input
            state.set_forum_state("PAUSED_FOR_USER")
            break

        # --- If Inquirer is chosen by the Conductor (unlikely but possible) ---
        if role_code == INQUIRER_CODE:
            inquirer_output = run_role(INQUIRER_CODE, history, state.root_question)
            state.add_message(INQUIRER_CODE, inquirer_output, "Inquirer")
            chat_history.append({"role": "assistant", "content": f"**[Inquirer]**\n{inquirer_output}"})
            chat_history.append({"role": "assistant", "content": "⏸️ *The forum is waiting for your response.*"})
            yield chat_history
            state.set_forum_state("PAUSED_FOR_USER")
            break

        # --- Otherwise run the role ---
        role = get_role(role_code)
        if not role:
            chat_history.append({"role": "assistant", "content": f"⚠️ Unknown role code: {role_code}"})
            state.increment_turn()
            yield chat_history
            continue

        bot_output = run_role(role_code, history, root_question=state.root_question)

        if bot_output.startswith("[ERROR:"):
            print(f"⚠️ Error from {role['name']}: {bot_output[:50]}...")
            state.increment_turn()
            continue

        state.add_message(role_code, bot_output, role["name"])
        append_message(role["name"], bot_output)

        bot_output, extra, stop = get_extra_and_stop(bot_output)
        role_display = f"**[{role['name']}]**\n{bot_output}\n\n{extra}"
        chat_history.append({"role": "assistant", "content": role_display})
        yield chat_history

        state.increment_turn()

        # If bot explicitly ends with [END], force Sage then Inquirer
        if stop:
            sage_summary = run_sage(state.get_history(), state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            chat_history.append({"role": "assistant", "content": f"**[Sage]**\n{sage_summary}"})
            yield chat_history

            inquirer_output = run_role(INQUIRER_CODE, state.get_history(), state.root_question)
            state.add_message(INQUIRER_CODE, inquirer_output, "Inquirer")
            chat_history.append({"role": "assistant", "content": f"**[Inquirer]**\n{inquirer_output}"})
            chat_history.append({"role": "assistant", "content": "⏸️ *The forum is waiting for your response.*"})
            yield chat_history

            state.set_forum_state("PAUSED_FOR_USER")
            break
