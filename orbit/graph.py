"""Org knowledge graph: merchants, gateways, tickets, alerts, runbooks."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import networkx as nx


@dataclass
class Node:
    id: str
    kind: str
    label: str
    props: dict[str, Any] = field(default_factory=dict)


class OrgGraph:
    def __init__(self) -> None:
        self.g = nx.DiGraph()

    def add(self, node: Node) -> None:
        self.g.add_node(node.id, kind=node.kind, label=node.label, **node.props)

    def link(self, src: str, dst: str, rel: str) -> None:
        self.g.add_edge(src, dst, rel=rel)

    def get(self, node_id: str) -> dict[str, Any]:
        data = dict(self.g.nodes[node_id])
        data["id"] = node_id
        return data

    def neighbors(self, node_id: str, limit: int = 16) -> dict[str, Any]:
        if node_id not in self.g:
            return {"nodes": [], "edges": []}
        ids = [node_id, *list(self.g.successors(node_id))[:limit], *list(self.g.predecessors(node_id))[:limit]]
        seen = list(dict.fromkeys(ids))
        nodes = [{"id": n, "kind": self.g.nodes[n]["kind"], "label": self.g.nodes[n]["label"]} for n in seen]
        edges = [
            {"source": u, "target": v, "rel": d.get("rel", "")}
            for u, v, d in self.g.edges(data=True)
            if u in seen and v in seen
        ]
        return {"nodes": nodes, "edges": edges}

    def search(self, q: str) -> list[dict[str, Any]]:
        q = q.lower().strip()
        hits = []
        for nid, data in self.g.nodes(data=True):
            blob = " ".join([nid, data.get("label", ""), data.get("kind", ""), str(data)])
            if q in blob.lower():
                hits.append({"id": nid, "kind": data["kind"], "label": data["label"]})
        return hits[:12]

    def seed(self) -> None:
        merchants = [
            ("mrc_swiggy", "Swiggy", "food", 0.991),
            ("mrc_flipkart", "Flipkart", "retail", 0.987),
            ("mrc_irctc", "IRCTC", "rail", 0.972),
            ("mrc_navi", "Navi", "lending", 0.981),
        ]
        gateways = [
            ("gw_icici", "ICICI PG", 0.986, 142),
            ("gw_hdfc", "HDFC PG", 0.979, 155),
            ("gw_payu", "PayU Axis", 0.941, 240),
        ]
        runbooks = [
            ("rb_ato", "ATO / new-device high value", "Step-up UPI PIN + freeze device 24h"),
            ("rb_outage", "Gateway success drop", "Shift traffic via bandit; page on-call if p99 > 800ms"),
            ("rb_recon", "Settlement mismatch", "Hold payout, open ledger ticket, match UTR in 2h"),
            ("rb_upi", "NPCI / UPI collect spike", "Throttle collect requests, prefer P2M intent"),
        ]
        for mid, label, vert, sr in merchants:
            self.add(Node(mid, "merchant", label, {"vertical": vert, "success_rate": sr}))
        for gid, label, sr, lat in gateways:
            self.add(Node(gid, "gateway", label, {"success_rate": sr, "latency_ms": lat}))
        for rid, label, action in runbooks:
            self.add(Node(rid, "runbook", label, {"action": action}))

        self.add(Node("alert_npci", "alert", "UPI collect latency spike", {"severity": "HIGH", "city": "All-India"}))
        self.add(Node("alert_payu", "alert", "PayU success -6.2% in 12m", {"severity": "HIGH"}))
        self.add(Node("tkt_4412", "ticket", "IRCTC refunds stuck after capture", {"status": "OPEN", "queue": "recon"}))
        self.add(Node("tkt_4419", "ticket", "Flipkart ATO cluster on new Android", {"status": "OPEN", "queue": "risk"}))
        self.add(Node("op_ananya", "operator", "Ananya Rao", {"role": "forward-deployed"}))
        self.add(Node("agent_inv", "agent", "Investigator", {"lane": "risk"}))
        self.add(Node("agent_rt", "agent", "Router", {"lane": "infra"}))
        self.add(Node("agent_rc", "agent", "Recon", {"lane": "ledger"}))

        self.link("alert_npci", "mrc_swiggy", "impacts")
        self.link("alert_npci", "mrc_irctc", "impacts")
        self.link("alert_npci", "rb_upi", "suggests")
        self.link("alert_payu", "gw_payu", "about")
        self.link("alert_payu", "rb_outage", "suggests")
        self.link("tkt_4412", "mrc_irctc", "about")
        self.link("tkt_4412", "rb_recon", "suggests")
        self.link("tkt_4419", "mrc_flipkart", "about")
        self.link("tkt_4419", "rb_ato", "suggests")
        self.link("mrc_flipkart", "gw_icici", "routes_via")
        self.link("mrc_irctc", "gw_hdfc", "routes_via")
        self.link("mrc_swiggy", "gw_payu", "routes_via")
        self.link("op_ananya", "tkt_4419", "owns")
