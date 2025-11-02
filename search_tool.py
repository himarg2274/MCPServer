# search_tool.py
import argparse
import re
from pathlib import Path

def find_keyword(file_path, keyword, regex=False, ignore_case=True, context=0):
    flags = re.IGNORECASE if ignore_case else 0
    pattern = keyword if regex else re.escape(keyword)
    regexc = re.compile(pattern, flags)
    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()
    for idx, line in enumerate(lines, start=1):
        if regexc.search(line):
            start = max(0, idx - 1 - context)
            end = min(len(lines), idx - 1 + context + 1)
            ctx = "".join(lines[start:end]).rstrip("\n")
            print(f"Line {idx}: {line.rstrip()}")
            if context>0:
                print("--- context ---")
                print(ctx)
                print("---------------")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Search keyword in file")
    parser.add_argument("file", help="Path to text file")
    parser.add_argument("keyword", help="Keyword or regex")
    parser.add_argument("--regex", action="store_true")
    parser.add_argument("--no-ignore-case", dest="ignore_case", action="store_false")
    parser.add_argument("--context", type=int, default=0)
    args = parser.parse_args()
    find_keyword(args.file, args.keyword, regex=args.regex, ignore_case=args.ignore_case, context=args.context)
