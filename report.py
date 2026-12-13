#!/usr/bin/env python3
"""Print the README results block (a fenced code block) from the oracle's own output."""
import evaluate


def main():
    print("```")
    print(evaluate.results())
    print("```")


if __name__ == "__main__":
    main()
