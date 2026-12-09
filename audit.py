"""Summarize offline webhook delivery attempts from a JSON Lines export."""
import argparse
import json
from pathlib import Path


def audit(lines):
    events = {}
    for line_number, line in enumerate(lines, 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
            event_id = row["event_id"]
            attempt = row["attempt"]
            status = row["status"]
            if not isinstance(event_id, str) or not event_id.strip():
                raise ValueError("event_id must be a nonempty string")
            if type(attempt) is not int or attempt < 1:
                raise ValueError("attempt must be a positive integer")
            if type(status) is not int or not 100 <= status <= 599:
                raise ValueError("status must be an HTTP status code from 100 to 599")
        except (ValueError, KeyError, TypeError) as error:
            raise ValueError(f"line {line_number}: {error}") from error

        attempts = events.setdefault(event_id, {})
        previous = attempts.setdefault(attempt, status)
        if previous != status:
            raise ValueError(f"line {line_number}: conflicting status for {event_id} attempt {attempt}")

    report = []
    for event_id, attempts in sorted(events.items()):
        latest = max(attempts)
        status = attempts[latest]
        report.append({
            "event_id": event_id,
            "latest_attempt": latest,
            "status": status,
            "needs_review": not 200 <= status < 300,
        })
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    args = parser.parse_args()
    try:
        with args.export.open(encoding="utf-8") as lines:
            report = audit(lines)
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
