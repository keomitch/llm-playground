# src/state.py
history = []
turn_count = 0
root_question = ""
max_turns = 12

def reset_state():
    global history, turn_count, root_question
    history = []
    turn_count = 0
    root_question = ""

def set_root_question(q):
    global root_question
    root_question = q

def add_message(role, content, role_name=None):
    global history
    history.append({"role": role, "role_name": role_name or role, "content": content})

def get_history():
    return history

def increment_turn():
    global turn_count
    turn_count += 1

def get_turn_count():
    return turn_count

def is_at_hard_cap():
    return turn_count >= max_turns
