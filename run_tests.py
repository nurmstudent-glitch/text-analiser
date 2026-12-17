"""Run all Text Analyzer tests from the project root."""

import glob
import os

from text_analyzer import analyze_file, read_file


def run_all_tests():
    passed = 0
    input_files = sorted(glob.glob("input_*.txt"))

    if not input_files:
        print("No input files found.")
        return

    for input_path in input_files:
        number = os.path.basename(input_path)[6:-4]
        expected_path = f"output_{number}.txt"
        actual_path = f"actual_{number}.txt"

        try:
            actual = analyze_file(input_path, actual_path)
            expected = read_file(expected_path)

            if actual == expected:
                print(f"Test {number}: PASS")
                passed += 1
            else:
                print(f"Test {number}: FAIL")

        except FileNotFoundError as error:
            print(f"Test {number}: ERROR - {error}")

    print(f"\n{passed}/{len(input_files)} tests passed")


if __name__ == "__main__":
    run_all_tests()
