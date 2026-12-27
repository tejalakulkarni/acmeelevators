#!/usr/bin/env python3
"""Prints a greeting to Acme on standard output.

Run it directly from the repository root:

    python3 src/hello_acme.py
"""

GREETING = "Hello, Acme."


def main() -> None:
    """Prints the Acme greeting to standard output."""
    print(GREETING)


if __name__ == "__main__":
    main()
