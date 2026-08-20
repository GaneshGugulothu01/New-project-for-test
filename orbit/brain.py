"""Org Brain: classify a signal, dispatch the right agents, write one briefing."""

from __future__ import annotations

from typing import Any

from orbit.agents import AGENTS
from orbit.graph import OrgGraph

ROUTING = {
    "risk": ["investigator"],
    "infra": ["router"],
    "ledger": ["recon"],
    "incident": ["investigator", "router"],
}


SIGNALS = {
    "flipkart_ato": {
        "title": "Flipkart ATO cluster",
        "queue": "risk",
        "node_id": "tkt_4419",
        "severity": "HIGH",
        "why": "New Android devices draining gift-card VPAs after password reset.",
    },
    "payu_drop": {
        "title": "PayU success rate drop",
        "queue": "infra",
        "node_id": "alert_payu",
        "severity": "HIGH",
        "why": "Gateway posterior fell 6.2% in 12 minutes — classic arm to degrade.",
    },
    "irctc_recon": {
        "title": "IRCTC refund vs capture break",
        "queue": "ledger",
        "node_id": "tkt_4412",
        "severity": "MEDIUM",
        "why": "Payouts will double-spend if we auto-retry the refund.",
    },
    "upi_collect": {
        "title": "UPI collect latency (All-India)",
        "queue": "incident",
        "node_id": "alert_npci",
        "severity": "CRITICAL",
        "why": "Collect path is sick; Swiggy + IRCTC sit on it. Need risk + routing in one room.",
    },
}


class Orbit:
    def __init__(self) -> None:
        self.graph = OrgGraph()
        self.graph.seed()
        self.briefings: list[dict[str, Any]] = []

    def ingest(self, signal_id: str) -> dict[str, Any]:
        if signal_id not in SIGNALS:
            raise KeyError(signal_id)
        signal = dict(SIGNALS[signal_id])
        signal["id"] = signal_id
        lanes = ROUTING[signal["queue"]]
        traces = [AGENTS[name](self.graph, signal) for name in lanes]
        briefing = {
            "signal": signal,
            "agents": traces,
            "synthesis": _synthesize(signal, traces),
            "graph": self.graph.neighbors(signal["node_id"]),
        }
        self.briefings.append(briefing)
        return briefing

    def snapshot(self) -> dict[str, Any]:
        return {
            "signals": [{"id": k, **v} for k, v in SIGNALS.items()],
            "briefings": list(reversed(self.briefings[-12:])),
            "search_hint": "try: Flipkart, IRCTC, PayU, runbook, Ananya",
        }

    def search(self, q: str) -> list[dict[str, Any]]:
        return self.graph.search(q)


def _synthesize(signal: dict[str, Any], traces: list[dict[str, Any]]) -> str:
    voices = " + ".join(t["agent"] for t in traces)
    verb = "recommend" if len(traces) > 1 else "recommends"
    return (
        f"{signal['title']} is a {signal['severity']} {signal['queue']} event. "
        f"{voices} {verb}: "
        + " | ".join(t["verdict"] for t in traces)
        + ". Human operator stays in the loop — agents propose, they do not capture funds."
    )
