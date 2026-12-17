"""Text Analyzer: readability and linguistic statistics using only string processing."""

import re
from collections import Counter

# Placeholders used to "protect" dots that must not end a sentence.
DOT = "\x00"        # protected dot (abbreviation, decimal, initial)
ELLIPSIS = "\x01"   # protected ellipsis
BREAK = "\x02"      # forced sentence break

ABBREVIATIONS = [
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc",
    "e.g", "i.e", "inc", "ltd", "co", "no", "fig", "approx",
]

STOP_WORDS = {
    "a", "an", "the", "and", "or", "but", "if", "of", "to", "in", "on", "at",
    "by", "for", "with", "from", "as", "is", "are", "was", "were", "be", "been",
    "it", "its", "this", "that", "these", "those", "i", "you", "he", "she",
    "we", "they", "them", "his", "her", "our", "their", "so", "not", "do",
    "does", "did", "has", "have", "had", "will", "would", "can", "could",
}


# ---------- File input / output ----------

def read_file(path):
    """Read a UTF-8 text file and return its content as a string."""
    with open(path, "r", encoding="utf-8") as file:
        return file.read()


def write_file(path, content):
    """Write a string to a UTF-8 text file."""
    with open(path, "w", encoding="utf-8") as file:
        file.write(content)


# ---------- Cleaning and splitting ----------

def normalize_text(text):
    """Unify quotes and collapse all whitespace into single spaces."""
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    text = text.replace("\u201c", '"').replace("\u201d", '"')
    text = text.replace("\u2026", "...")
    return re.sub(r"\s+", " ", text).strip()


def protect_dots(text):
    """Hide dots that are NOT sentence ends: decimals, abbreviations, initials, ellipses."""
    text = re.sub(r"(?<=\d)\.(?=\d)", DOT, text)                 # 3.14
    for abbr in ABBREVIATIONS:                                    # Mr. Dr. e.g.
        pattern = r"\b(" + re.escape(abbr) + r")\."
        text = re.sub(pattern, lambda m: m.group(1) + DOT, text, flags=re.IGNORECASE)
    text = re.sub(r"\b([A-Z])\.(?=\s[A-Z])", lambda m: m.group(1) + DOT, text)  # J. Smith
    text = text.replace("...", ELLIPSIS)
    # An ellipsis followed by a capital letter does end the sentence.
    text = re.sub(ELLIPSIS + r"(?=\s+[A-Z])", ELLIPSIS + BREAK, text)
    return text


def restore_dots(text):
    """Put the protected symbols back to their original form."""
    return text.replace(DOT, ".").replace(ELLIPSIS, "...").replace(BREAK, "")


def split_sentences(text):
    """Split text into sentences, ignoring decimals, abbreviations and ellipses."""
    text = protect_dots(normalize_text(text))
    parts = re.split(r"(?<=[.!?" + BREAK + r"])[\"')\]]*\s+", text)
    sentences = [restore_dots(part).strip() for part in parts]
    return [s for s in sentences if tokenize_words(s)]


def tokenize_words(text):
    """Return a list of lowercase words (letters and inner apostrophes only)."""
    return re.findall(r"[a-z]+(?:'[a-z]+)*", text.lower())


# ---------- Syllables ----------

def count_syllables(word):
    """Estimate the number of syllables in an English word."""
    word = re.sub(r"[^a-z]", "", word.lower())
    if not word:
        return 0
    if len(word) <= 3:
        return 1
    count = len(re.findall(r"[aeiouy]+", word))
    if word.endswith("e") and not re.search(r"[^aeiouy]le$", word):
        count -= 1                      # silent e: make, time
    elif word.endswith("ed") and not word.endswith(("ted", "ded")):
        count -= 1                      # walked, played
    elif word.endswith("es") and not re.search(r"(s|x|z|ch|sh)es$", word):
        count -= 1                      # makes, takes
    return max(count, 1)


def count_total_syllables(words):
    """Sum the syllables of all words."""
    return sum(count_syllables(word) for word in words)


# ---------- Readability ----------

def safe_divide(a, b):
    """Divide a by b, return 0.0 when b is zero."""
    return a / b if b else 0.0


def flesch_reading_ease(words, sentences, syllables):
    """Flesch Reading Ease: higher means easier to read."""
    if not words or not sentences:
        return None
    return round(206.835 - 1.015 * safe_divide(words, sentences)
                 - 84.6 * safe_divide(syllables, words), 2)


def flesch_kincaid_grade(words, sentences, syllables):
    """Flesch-Kincaid Grade Level: the US school grade needed to understand the text."""
    if not words or not sentences:
        return None
    return round(0.39 * safe_divide(words, sentences)
                 + 11.8 * safe_divide(syllables, words) - 15.59, 2)


def readability_label(score):
    """Convert a Flesch Reading Ease score into a human-readable level."""
    if score is None:
        return "N/A"
    levels = [(90, "Very easy"), (80, "Easy"), (70, "Fairly easy"),
              (60, "Standard"), (50, "Fairly difficult"), (30, "Difficult")]
    for limit, label in levels:
        if score >= limit:
            return label
    return "Very difficult"


# ---------- Frequencies and n-grams ----------

def sort_counter(counter, limit):
    """Sort by count (high to low), then alphabetically, and keep `limit` items."""
    return sorted(counter.items(), key=lambda item: (-item[1], item[0]))[:limit]


def top_words(words, limit=5):
    """Most frequent words, ignoring stop words."""
    counter = Counter(w for w in words if w not in STOP_WORDS)
    return sort_counter(counter, limit)


def generate_ngrams(words, n):
    """Return all n-grams (as strings) from a list of words."""
    return [" ".join(words[i:i + n]) for i in range(len(words) - n + 1)]


def top_ngrams(words, n, limit=3):
    """Most frequent n-grams that appear more than once."""
    counter = Counter(generate_ngrams(words, n))
    repeated = Counter({gram: c for gram, c in counter.items() if c > 1})
    return sort_counter(repeated, limit)


def longest_word(words):
    """Return the longest word (first one in case of a tie), or an empty string."""
    return max(words, key=len, default="")


# ---------- Main analysis and report ----------

def analyze(text):
    """Run every analysis step and return the results as a dictionary."""
    sentences = split_sentences(text)
    words = tokenize_words(text)
    syllables = count_total_syllables(words)
    ease = flesch_reading_ease(len(words), len(sentences), syllables)
    return {
        "characters": len(text.strip()),
        "characters_no_spaces": len(re.sub(r"\s", "", text)),
        "words": len(words),
        "sentences": len(sentences),
        "syllables": syllables,
        "avg_words_per_sentence": round(safe_divide(len(words), len(sentences)), 2),
        "avg_syllables_per_word": round(safe_divide(syllables, len(words)), 2),
        "reading_ease": ease,
        "grade_level": flesch_kincaid_grade(len(words), len(sentences), syllables),
        "level": readability_label(ease),
        "longest_word": longest_word(words),
        "top_words": top_words(words),
        "top_bigrams": top_ngrams(words, 2),
        "top_trigrams": top_ngrams(words, 3),
    }


def format_pairs(pairs):
    """Format (item, count) pairs as 'item (count), item (count)'."""
    if not pairs:
        return "none"
    return ", ".join(f"{item} ({count})" for item, count in pairs)


def format_report(result):
    """Turn the analysis dictionary into a readable text report."""
    ease = "N/A" if result["reading_ease"] is None else result["reading_ease"]
    grade = "N/A" if result["grade_level"] is None else result["grade_level"]
    lines = [
        "=== TEXT ANALYSIS REPORT ===",
        f"Characters (with spaces): {result['characters']}",
        f"Characters (no spaces): {result['characters_no_spaces']}",
        f"Words: {result['words']}",
        f"Sentences: {result['sentences']}",
        f"Syllables: {result['syllables']}",
        f"Average words per sentence: {result['avg_words_per_sentence']}",
        f"Average syllables per word: {result['avg_syllables_per_word']}",
        f"Flesch Reading Ease: {ease}",
        f"Flesch-Kincaid Grade Level: {grade}",
        f"Reading level: {result['level']}",
        f"Longest word: {result['longest_word'] or 'none'}",
        f"Top words: {format_pairs(result['top_words'])}",
        f"Top bigrams: {format_pairs(result['top_bigrams'])}",
        f"Top trigrams: {format_pairs(result['top_trigrams'])}",
    ]
    return "\n".join(lines) + "\n"


def analyze_file(input_path, output_path=None):
    """Read a file, analyze it, optionally save the report, and return the report."""
    report = format_report(analyze(read_file(input_path)))
    if output_path:
        write_file(output_path, report)
    return report
