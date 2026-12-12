from lab.canary import StickyRouter


def test_traffic_increase_only_changes_new_sessions(monkeypatch):
    router = StickyRouter()
    monkeypatch.setattr(router, "bucket", lambda session_id: 12)

    router.set_percent(5)
    assert router.assign("opened-at-5") == "stable"
    router.set_percent(25)
    assert router.assign("opened-at-5") == "stable"
    assert router.assign("opened-at-25") == "canary"
    router.set_percent(50)
    assert router.assign("opened-at-5") == "stable"
    assert router.assign("opened-at-25") == "canary"


def test_abort_drains_existing_canary_sessions_and_routes_new_ones_to_stable():
    router = StickyRouter()
    router.set_percent(100)
    assert router.assign("ticket-b") == "canary"
    assert router.assign("ticket-a") == "canary"

    assert router.abort() == ["ticket-a", "ticket-b"]
    assert router.canary_percent == 0
    assert router.assign("ticket-c") == "stable"
    assert router.assign("ticket-a") == "canary"
    router.set_percent(100)
    assert router.assign("ticket-d") == "stable"

    router.end_session("ticket-a")
    assert router.abort() == ["ticket-b"]
    assert router.assign("ticket-a") == "stable"
