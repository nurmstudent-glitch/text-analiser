"""Command-line entry point.

Usage:
    python main.py tests/input_01.txt            -> prints the report
    python main.py tests/input_01.txt out.txt    -> prints and saves the report
"""

import sys

from text_analyzer import analyze_file


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py <input_file> [output_file]")
        return
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    try:
        print(analyze_file(input_path, output_path))
    except FileNotFoundError:
        print(f"Error: file '{input_path}' not found.")


if __name__ == "__main__":
    main()
