# state.py
# Global state for linear forum with roles

history = []          # list of dicts: {"role_code": str, "role_name": str, "content": str}
turn_count = 0
max_turns_hard_cap = 20
root_question = ""
force_role = None

# Forum state for pausing
forum_state = "RUNNING"  # "RUNNING" | "PAUSED_FOR_USER" | "PAUSED_FOR_SEARCH"
awaiting_user_input = False


def reset_state():
    global history, turn_count, root_question, force_role, forum_state, awaiting_user_input
    history = []
    turn_count = 0
    root_question = ""
    force_role = None
    forum_state = "RUNNING"
    awaiting_user_input = False


def set_root_question(q):
    global root_question
    root_question = q


def add_message(role_code, content, role_name=None):
    global history
    if role_name is None:
        from roles import get_role
        role = get_role(role_code)
        role_name = role["name"] if role else role_code
    history.append({
        "role_code": role_code,
        "role_name": role_name,
        "content": content,
        "role": role_name  # For backward compatibility
    })


def get_history():
    return history


def get_role_history():
    """Return history with role names only (for display)."""
    return [{"role": entry["role_name"], "content": entry["content"]} for entry in history]


def increment_turn():
    global turn_count
    turn_count += 1


def is_at_hard_cap():
    return turn_count >= max_turns_hard_cap


def get_turn_count():
    return turn_count


def set_force_role(code):
    global force_role
    force_role = code


def get_force_role():
    return force_role


def set_forum_state(state):
    """Set the forum state: RUNNING, PAUSED_FOR_USER, PAUSED_FOR_SEARCH"""
    global forum_state, awaiting_user_input
    forum_state = state
    awaiting_user_input = (state == "PAUSED_FOR_USER")


def get_forum_state():
    return forum_state


def is_paused():
    return forum_state != "RUNNING"
