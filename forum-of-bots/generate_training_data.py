# generate_training_data.py
import csv
import json
import random
import time
import state
from datetime import datetime
from conductor_llm import choose_next_role as llm_choose
from runner import run_role
from roles import get_role, SAGE_CODE
from llm_client import call_llm
from seed_topics import SEED_TOPICS  # <-- Import the granular list


def generate_questions_from_topic(topic, count=15):
    """Generate diverse questions from a specific topic."""
    system_prompt = """You are a philosophical question generator. Your task is to generate thought-provoking, open-ended questions on a given topic.

Rules:
1. The questions must be diverse in style: some existential, some logical, some ethical, some practical.
2. Questions should be suitable for a multi-turn Socratic dialogue.
3. Return ONLY a JSON list of strings, e.g. ["q1", "q2", "q3"].
4. Do not include any other text.
"""

    user_prompt = f"Generate {count} distinct, thought-provoking, open-ended questions about: '{topic}'. Make them varied and deep."

    response = call_llm(system_prompt, user_prompt, temperature=0.9, use_conductor=False)

    try:
        start = response.find('[')
        end = response.rfind(']') + 1
        if start == -1 or end == 0:
            print(f"⚠️ Could not find JSON array for topic: {topic[:50]}...")
            return []
        json_str = response[start:end]
        questions = json.loads(json_str)
        if isinstance(questions, list):
            return questions
    except Exception as e:
        print(f"⚠️ Failed to parse questions for topic '{topic[:50]}': {e}")
        return []

    return []


def generate_all_questions(topics, questions_per_topic=10):
    """Generate questions from all topics."""
    all_questions = []
    total = len(topics)
    for idx, topic in enumerate(topics):
        print(f"  [{idx+1}/{total}] Generating from: {topic[:60]}...")
        qs = generate_questions_from_topic(topic, questions_per_topic)
        all_questions.extend(qs)
        time.sleep(0.5)
    return all_questions


def log_context_and_choice(history, chosen_code, root_question):
    """Log the context and chosen role to CSV."""
    context = root_question + "\n"
    for entry in history[-4:]:
        role = entry.get("role_name", entry.get("role", "Unknown"))
        content = entry.get("content", "")
        if len(content) > 120:
            content = content[:117] + "..."
        context += f"{role}: {content}\n"
    context = context.strip()

    with open("synthetic_data.csv", "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), context, chosen_code])


def simulate_forum(question):
    """Simulate a single forum conversation."""
    state.reset_state()
    state.set_root_question(question)
    state.add_message("user", question, "USER")

    max_turns = random.randint(6, 12)
    turn_count = 0

    while turn_count < max_turns:
        history = state.get_history()
        turn = state.get_turn_count()

        chosen_code, reasoning, top_3 = llm_choose(history, turn)

        if chosen_code == SAGE_CODE:
            sage_summary = run_role(SAGE_CODE, history, state.root_question)
            state.add_message(SAGE_CODE, sage_summary, "Sage")
            log_context_and_choice(history, SAGE_CODE, state.root_question)
            break

        log_context_and_choice(history, chosen_code, state.root_question)

        role = get_role(chosen_code)
        if not role:
            break
        bot_output = run_role(chosen_code, history, root_question=state.root_question)

        state.add_message(chosen_code, bot_output, role["name"])
        state.increment_turn()
        turn_count += 1

        time.sleep(0.3)

    return True


def generate_training_data(num_topics=None, questions_per_topic=10, max_forums=None):
    """Full pipeline: generate questions → simulate forums → collect data."""
    topics = SEED_TOPICS
    if num_topics:
        random.shuffle(topics)
        topics = topics[:num_topics]

    print(f"🌱 Using {len(topics)} topics. Generating questions...")
    questions = generate_all_questions(topics, questions_per_topic)

    if max_forums:
        random.shuffle(questions)
        questions = questions[:max_forums]

    print(f"🎯 Generated {len(questions)} questions. Starting simulated forums...")

    with open("synthetic_data.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "context", "code"])

    for idx, q in enumerate(questions):
        print(f"  Forum {idx+1}/{len(questions)}: {q[:60]}...")
        simulate_forum(q)
        time.sleep(0.5)

    print(f"✅ Done! {len(questions)} forums simulated.")
    print(f"📊 Data saved to synthetic_data.csv")


if __name__ == "__main__":
    generate_training_data(
        num_topics=50,           # Use 50 random topics (out of 300+)
        questions_per_topic=10,  # 10 questions per topic
        max_forums=200           # Cap at 200 forums
    )
