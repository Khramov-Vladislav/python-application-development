"""Demonstrate the codec through the REST service."""

import argparse
import sys

import httpx

from .codec import K, MAX_ERRORS, N


def main() -> int:
    parser = argparse.ArgumentParser(description="Encode, damage, and decode a block via HTTP")
    parser.add_argument("--url", default="http://127.0.0.1:8000", help="Service base URL")
    parser.add_argument("--errors", type=int, default=4, help=f"Number of byte errors (0–{MAX_ERRORS})")
    args = parser.parse_args()
    if not 0 <= args.errors <= MAX_ERRORS:
        parser.error(f"--errors must be between 0 and {MAX_ERRORS}")

    original = b"Reed-Solomon: a message restored after transmission."
    message = original.ljust(K, b"\0")
    try:
        with httpx.Client(base_url=args.url, timeout=10, trust_env=False) as client:
            response = client.post("/encode", json={"message": list(message)})
            response.raise_for_status()
            codeword = response.json()["codeword"]

            damaged = codeword.copy()
            for index in range(args.errors):
                position = (index * 47) % N
                damaged[position] ^= index + 1

            response = client.post("/decode", json={"codeword": damaged})
            response.raise_for_status()
            decoded = response.json()
    except httpx.HTTPStatusError as error:
        print(f"HTTP {error.response.status_code}: {error.response.text}", file=sys.stderr)
        return 1
    except httpx.RequestError as error:
        print(f"Request failed: {error}", file=sys.stderr)
        return 1

    restored = bytes(decoded["message"])
    print(f"Original message: {original.decode('ascii')}")
    print(f"Introduced errors: {args.errors}")
    print(f"Corrected positions: {decoded['corrected_positions']}")
    print(f"Restored message: {restored.rstrip(bytes(1)).decode('ascii', errors='replace')}")
    if restored != message or decoded["codeword"] != codeword:
        print("Decoded block differs from the original", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
