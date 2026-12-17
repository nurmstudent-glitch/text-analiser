# Text Analyzer

A Python program that reads a text file and produces a linguistic and readability report using only string processing (no external libraries).

- **Presentation:** PASTE_PRESENTATION_LINK_HERE
- **Video demo:** PASTE_VIDEO_LINK_HERE
- **Author:** Abdusaminov Nurmukhammad

## Overview

### What it does
For any input text the program calculates:
- characters (with and without spaces), words, sentences, syllables
- average words per sentence and syllables per word
- Flesch Reading Ease and Flesch-Kincaid Grade Level, with a reading-level label
- the longest word, the top words (stop words ignored), and the top bigrams and trigrams

### Design
The code is split into small functions (22 in `text_analyzer.py`), grouped by task:

| Group | Functions |
|---|---|
| File I/O | `read_file`, `write_file`, `analyze_file` |
| Cleaning and splitting | `normalize_text`, `protect_dots`, `restore_dots`, `split_sentences`, `tokenize_words` |
| Syllables | `count_syllables`, `count_total_syllables` |
| Readability | `safe_divide`, `flesch_reading_ease`, `flesch_kincaid_grade`, `readability_label` |
| Frequencies and n-grams | `sort_counter`, `top_words`, `generate_ngrams`, `top_ngrams`, `longest_word` |
| Analysis and report | `analyze`, `format_pairs`, `format_report` |

`main.py` is the command-line entry point and `run_tests.py` runs all test cases.

### Challenges
1. **Sentence splitting.** A dot is not always a sentence end: `Mr.`, `e.g.`, `3.14`, `J. Smith` and `...` must not split a sentence.
2. **Syllable counting.** English spelling is irregular, so the result is an estimate.
3. **Edge cases.** Empty files and text without words must not crash the program (no division by zero).

### Possible improvements
- Support more languages (for example Russian syllables)
- Use a dictionary for exact syllable counts
- Add a graphical or web interface

## Algorithms and data structures

- **Sentence splitting (placeholder technique):** dots that are not sentence ends (decimals, abbreviations, initials, ellipses) are replaced with special characters, the text is split on `. ! ?` followed by whitespace, and the original dots are restored. An ellipsis followed by a capital letter does end a sentence.
- **Syllable estimation:** count groups of vowels (`aeiouy`), then subtract one for a silent `e`, `ed` or `es` ending. Words of 3 letters or fewer count as 1. Minimum is 1 per word.
- **Flesch Reading Ease:** `206.835 - 1.015 * (words / sentences) - 84.6 * (syllables / words)`
- **Flesch-Kincaid Grade:** `0.39 * (words / sentences) + 11.8 * (syllables / words) - 15.59`
- **Frequencies:** `collections.Counter` (a dictionary) sorted by count, then alphabetically so results are always the same.
- **N-grams:** a sliding window over the list of words (`words[i:i+n]`); only n-grams that repeat are reported.

## How to run

```
python main.py tests/input_01.txt              # print the report
python main.py tests/input_01.txt report.txt   # print and save the report
python run_tests.py                            # run all tests
```
Requires Python 3.8+. No installation of packages is needed.

## Tests

The `tests/` folder has 10 pairs of files: `input_XX.txt` (text) and `output_XX.txt` (expected report). `run_tests.py` analyzes every input and compares the result with the expected output.

| Test | Case |
|---|---|
| 01 | Normal simple text |
| 02 | Abbreviations (`Mr.`, `Dr.`, `e.g.`, `p.m.`) |
| 03 | Decimal numbers and prices |
| 04 | Ellipses |
| 05 | Empty file |
| 06 | One word |
| 07 | Only punctuation and digits |
| 08 | Repeated words, bigrams and trigrams |
| 09 | Very complex vocabulary |
| 10 | Several paragraphs and extra spaces |

## Screenshots

Add your screenshots here:

![Program run](screenshots/run.png)
![Tests passing](screenshots/tests.png)
