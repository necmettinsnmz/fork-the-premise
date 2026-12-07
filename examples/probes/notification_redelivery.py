"""Model the notification design's failure boundaries with synthetic state."""


def redeliver(revised, interrupt_after):
    event_id = "synthetic-event"
    claimed = set()
    completed = set()
    accepted_requests = []

    def deliver(interrupt=None):
        acknowledged_events = completed if revised else claimed
        if event_id in acknowledged_events:
            return True
        claimed.add(event_id)
        if interrupt == "database commit":
            return False
        key = event_id if revised else None
        if key is None or key not in accepted_requests:
            accepted_requests.append(key)
        if interrupt == "provider acceptance":
            return False
        completed.add(event_id)
        return True

    deliver(interrupt_after)
    acknowledged = deliver()
    return len(accepted_requests), acknowledged


if __name__ == "__main__":
    for revised in (False, True):
        design = "revised" if revised else "draft"
        for boundary in ("database commit", "provider acceptance"):
            accepted, acknowledged = redeliver(revised, boundary)
            status = "PASS" if accepted == 1 and acknowledged else "FAIL"
            print(f"{status} {design} interrupted after {boundary}: "
                  f"acceptances={accepted}, acknowledged={acknowledged}")
