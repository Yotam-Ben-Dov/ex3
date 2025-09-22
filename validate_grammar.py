import subprocess
import re

# Configuration
GRAMMAR_FILE = "grammar2.txt"
GENERATOR_SCRIPT = "generate.py"
NUM_SENTENCES = 500000

# Sentences to expect (positives)
POSITIVE_PATTERNS = [
    r"Sally ate a sandwich .",
    r"Sally and the president wanted and ate a sandwich .",
    r"the president sighed .",
    r"the president thought that a sandwich sighed .",
    r"it perplexed the president that a sandwich ate Sally .",
    r"the very very very perplexed president ate a sandwich .",
    r"the president worked on every proposal on the desk .",
    r"Sally is lazy .",
    r"Sally is eating a sandwich .",
    r"the president thought that Sally is a sandwich .",
]

# Sentences to forbid (negatives)
NEGATIVE_PATTERNS = [
    r"the president thought that a sandwich sighed a pickle"
]

def generate_sentences(n):
    result = subprocess.run(
        ["python", GENERATOR_SCRIPT, GRAMMAR_FILE, "-n", str(n)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    if result.returncode != 0:
        print(f"Error during generation: {result.stderr}")
        return []
    return result.stdout.strip().split("\n")

def check_patterns(sentences, patterns, should_match=True):
    results = []
    for pattern in patterns:
        found = any(re.search(pattern, s, re.IGNORECASE) for s in sentences)
        status = "PASSED" if (found if should_match else not found) else "FAILED"
        results.append((pattern, status))
    return results

if __name__ == "__main__":
    print(f"Generating {NUM_SENTENCES} sentences from {GRAMMAR_FILE}...\n")
    sentences = generate_sentences(NUM_SENTENCES)

    print("✅ Checking positive cases...\n")
    for pattern, result in check_patterns(sentences, POSITIVE_PATTERNS, True):
        print(f"[{result}] Expected: /{pattern}/")

    print("\n❌ Checking negative cases...\n")
    for pattern, result in check_patterns(sentences, NEGATIVE_PATTERNS, False):
        print(f"[{result}] Forbidden: /{pattern}/")