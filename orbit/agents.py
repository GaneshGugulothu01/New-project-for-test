"""Specialist agents. Each is a tool-using function, not a chatbot wrapper."""

from __future__ import annotations

from typing import Any, Callable

from orbit.graph import OrgGraph


def _runbook_action(graph: OrgGraph, node_id: str) -> str:
    if node_id not in graph.g:
        return "Escalate to on-call with the briefing below."
    for succ in graph.g.successors(node_id):
        if graph.g.nodes[succ]["kind"] == "runbook":
            return str(graph.g.nodes[succ].get("action", ""))
    return "Escalate to on-call with the briefing below."


def investigator(graph: OrgGraph, signal: dict[str, Any]) -> dict[str, Any]:
    nid = signal.get("node_id", "tkt_4419")
    nb = graph.neighbors(nid)
    action = _runbook_action(graph, nid)
    merchants = [n["label"] for n in nb["nodes"] if n["kind"] == "merchant"]
    return {
        "agent": "Investigator",
        "lane": "risk",
        "verdict": "CHALLENGE then freeze device if step-up fails",
        "citations": [n["id"] for n in nb["nodes"]],
        "narrative": (
            f"Risk graph around {nid} touches {', '.join(merchants) or 'no merchant'}. "
            f"Playbook: {action}"
        ),
        "actions": [
            "Issue step-up (UPI PIN / 3DS) on the cluster",
            "Bind device to the registered VPA before capture",
            "Open SAR-style note if the same device fans out to >3 accounts",
        ],
    }


def router(graph: OrgGraph, signal: dict[str, Any]) -> dict[str, Any]:
    nid = signal.get("node_id", "alert_payu")
    nb = graph.neighbors(nid)
    gws = [n for n in nb["nodes"] if n["kind"] == "gateway"]
    sick = gws[0]["label"] if gws else "PayU Axis"
    return {
        "agent": "Router",
        "lane": "infra",
        "verdict": f"Steer live traffic off {sick}",
        "citations": [n["id"] for n in nb["nodes"]],
        "narrative": (
            f"Control loop: treat {sick} as a degraded Beta arm. "
            "Reward = success − λ·cost − μ·latency. Shift to ICICI/HDFC until posterior recovers."
        ),
        "actions": [
            "Degrade the sick gateway arm (raise β)",
            "Cap it at 5% canary for 15 minutes",
            "Page only if healthy arms cannot absorb TPS",
        ],
    }


def recon(graph: OrgGraph, signal: dict[str, Any]) -> dict[str, Any]:
    nid = signal.get("node_id", "tkt_4412")
    nb = graph.neighbors(nid)
    return {
        "agent": "Recon",
        "lane": "ledger",
        "verdict": "Hold merchant payout until UTR match",
        "citations": [n["id"] for n in nb["nodes"]],
        "narrative": (
            f"Settlement break on {nid}. Do not auto-retry capture. "
            "Match bank UTR against order_id; if capture exists and refund is duplicate, reverse the refund leg only."
        ),
        "actions": [
            "Freeze IRCTC payout batch for the mismatched window",
            "Diff capture vs refund ledgers by UTR",
            "Re-open the ticket to the merchant TAM with evidence pack",
        ],
    }


AGENTS: dict[str, Callable[[OrgGraph, dict[str, Any]], dict[str, Any]]] = {
    "investigator": investigator,
    "router": router,
    "recon": recon,
}
