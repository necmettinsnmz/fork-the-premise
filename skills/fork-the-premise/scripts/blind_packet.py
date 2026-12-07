"""Read candidate records from stdin and emit an anonymous, shuffled JSON packet."""

import json
import secrets
import sys


FIELDS = ("mechanism", "impact", "evidence", "test")


def blind_packet(records):
    if not isinstance(records, list) or len(records) < 2:
        raise ValueError("provide an array of at least two candidates")
    candidates = []
    for record in records:
        if not isinstance(record, dict) or any(
            not isinstance(record.get(key), str) or not record[key].strip()
            for key in FIELDS
        ):
            raise ValueError("every candidate needs nonempty mechanism, impact, evidence and test")
        candidates.append({key: record[key].strip() for key in FIELDS})
    secrets.SystemRandom().shuffle(candidates)
    return [dict(id=f"C{i}", **row) for i, row in enumerate(candidates, start=1)]


if __name__ == "__main__":
    try:
        print(json.dumps(blind_packet(json.load(sys.stdin))))
    except ValueError as exc:
        sys.exit(str(exc))
