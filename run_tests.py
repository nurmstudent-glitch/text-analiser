"""Run every test: tests/input_XX.txt -> compare with tests/output_XX.txt."""

import glob
import os

from text_analyzer import analyze_file, read_file


def run_all_tests():
    passed = 0
    input_files = sorted(glob.glob("tests/input_*.txt"))
    os.makedirs("output", exist_ok=True)
    for input_path in input_files:
        number = os.path.basename(input_path)[len("input_"):-len(".txt")]
        expected_path = f"tests/output_{number}.txt"
        actual_path = f"output/actual_{number}.txt"
        actual = analyze_file(input_path, actual_path)
        ok = actual == read_file(expected_path)
        passed += ok
        print(f"Test {number}: {'PASS' if ok else 'FAIL'}")
    print(f"\n{passed}/{len(input_files)} tests passed")


if __name__ == "__main__":
    run_all_tests()
