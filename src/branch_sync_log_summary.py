"""Branch Sync Log Summary."""
import argparse
import json
import sys
from pathlib import Path
from collections import Counter


def summarize(events, span):
    """Yield nonempty summaries for an ordered sequence of events."""
    counts = Counter()
    start, previous = None, -1
    for event in events:
        stamp, kind = event["at"], event["type"]
        if type(stamp) is not int or stamp < 0 or stamp < previous:
            raise ValueError("event timestamps must be nonnegative and ordered")
        if not isinstance(kind, str) or not kind:
            raise ValueError("event type must be nonempty")
        window = stamp // span * span
        if start is not None and start != window:
            yield {"start": start, "end": start + span, "total": counts.total(), "types": dict(sorted(counts.items()))}
            counts.clear()
        counts[kind] += 1
        start, previous = window, stamp
    if start is not None:
        yield {"start": start, "end": start + span, "total": counts.total(), "types": dict(sorted(counts.items()))}


def run(scenario):
    """Build the report using the configured window length in seconds."""
    span = scenario["seconds"]
    if type(span) is not int or span <= 0:
        raise ValueError("window length must be a positive number of seconds")
    return list(summarize(scenario["events"], span))


def main():
    """Read one JSON scenario and print its result."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    try:
        result = run(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(error, file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0
