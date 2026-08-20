"""CLI."""

from __future__ import annotations

import argparse
import json
import sys

from orbit.brain import SIGNALS, Orbit


def main(argv: list[str] | None = None) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="orbit")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("demo", help="Run all four incident briefings in the terminal")
    serve = sub.add_parser("serve", help="Open the Control Center")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8090)
    ing = sub.add_parser("ingest", help="Ingest one signal id")
    ing.add_argument("signal_id", choices=list(SIGNALS))

    args = p.parse_args(argv)
    if args.cmd == "demo":
        brain = Orbit()
        for sid in SIGNALS:
            b = brain.ingest(sid)
            print("=" * 64)
            print(b["signal"]["title"], "->", b["synthesis"])
            for t in b["agents"]:
                print(f"  [{t['agent']}] {t['verdict']}")
        return
    if args.cmd == "ingest":
        print(json.dumps(Orbit().ingest(args.signal_id), indent=2))
        return
    import uvicorn

    print(f"ORBIT Control Center → http://{args.host}:{args.port}/")
    uvicorn.run("orbit.api:app", host=args.host, port=args.port)


if __name__ == "__main__":
    main()
