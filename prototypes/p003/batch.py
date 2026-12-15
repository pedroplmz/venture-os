"""Read one confirmed investigation request from stdin and emit a versioned report."""
import json
import sys
from time import perf_counter

from workspace_server import dispatch


def main():
    try:
        body = sys.stdin.buffer.read(7 * 1024 * 1024 + 1)
        if len(body) > 7 * 1024 * 1024:
            raise ValueError("Request exceeds the local import limit.")
        request = json.loads(body)
        started = perf_counter()
        report = dispatch("/investigate", request)
        result = {key: report[key] for key in ("cases", "payment_exceptions", "summary",
                                              "unknowns", "source_records", "source_mapping")}
        result.update(schema_version="1.0", elapsed_ms=round((perf_counter() - started) * 1000, 3))
        print(json.dumps(result, allow_nan=False))
    except (KeyError, TypeError, ValueError, RecursionError, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
