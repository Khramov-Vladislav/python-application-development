"""Launch the REST service with python -m reed_solomon."""

import argparse

import uvicorn


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the Reed–Solomon REST service")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    uvicorn.run("reed_solomon.api:app", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
