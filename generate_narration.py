import ollama
import csv
import re

# -------------------------------------------------
# 1. LOAD OXFORD 3000 WORDS
# -------------------------------------------------
allowed_words = set()
with open("The_Oxford_3000_by_CEFR_level.csv", "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)  # skip header "word,cefr_level"
    for row in reader:
        if row:
            word = row[0].strip().lower()
            allowed_words.add(word)

print(f"Loaded {len(allowed_words)} allowed words.")

# -------------------------------------------------
# 2. FILTER FUNCTION (lowercase, only a-z .,)
# -------------------------------------------------
def filter_output(text):
    text = text.lower()
    # Replace any disallowed character with space
    text = re.sub(r'[^a-z .,]', ' ', text)
    words = text.split()
    filtered_words = [w for w in words if w in allowed_words]
    return " ".join(filtered_words)

# -------------------------------------------------
# 3. GENERATE NARRATION USING OLLAMA
# -------------------------------------------------
def generate_narration(prompt, max_tokens=600):
    response = ollama.generate(
        model="tinyllama:latest",
        prompt=prompt,
        options={
            "temperature": 3.0**2/10.0,
            "max_tokens": 3**5,
            "num_ctx": 3**6
        }
    )
    return response['response']

# -------------------------------------------------
# 4. MAIN
# -------------------------------------------------
if __name__ == "__main__":
    # Prompt tailored for narration (not necessarily a story)
    prompt = """Write a short narrative of about 500 words. Use only the most common English words (Oxford 3000 level). Use only lowercase letters, spaces, commas, and periods. No capitals, no other punctuation. Keep sentences short and clear. Describe a scene or a simple event. Begin now:"""

    print("Generating narration... (20–60 seconds)")
    raw = generate_narration(prompt, max_tokens=600)

    print("\n--- Raw output (before filtering) ---\n")
    print(raw)

    clean = filter_output(raw)

    print("\n--- Clean output (Oxford 3000 only) ---\n")
    print(clean)

    with open("narration_output.txt", "w", encoding="utf-8") as f:
        f.write(clean)

    print("\n✅ Narration saved to narration_output.txt")
