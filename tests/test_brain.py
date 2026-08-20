from orbit.brain import Orbit, SIGNALS


def test_all_signals_produce_agents():
    brain = Orbit()
    for sid in SIGNALS:
        b = brain.ingest(sid)
        assert b["agents"]
        assert b["synthesis"]
        assert b["graph"]["nodes"]


def test_incident_dispatches_two_agents():
    b = Orbit().ingest("upi_collect")
    names = {t["agent"] for t in b["agents"]}
    assert names == {"Investigator", "Router"}


def test_search_finds_merchant():
    hits = Orbit().search("IRCTC")
    assert any(h["id"] == "mrc_irctc" for h in hits)


def test_graph_has_runbook_edge():
    g = Orbit().graph.neighbors("tkt_4419")
    kinds = {n["kind"] for n in g["nodes"]}
    assert "runbook" in kinds
    assert "merchant" in kinds
