"""ORBIT Control Center — Streamlit."""

from __future__ import annotations

import streamlit as st

from orbit.brain import SIGNALS, Orbit

st.set_page_config(page_title="ORBIT · Org Brain", page_icon="◎", layout="wide")

st.markdown(
    """
<style>
.stApp { background: radial-gradient(1000px 480px at 10% -8%, #1a3358 0%, #070b12 44%); color: #e8eef7; }
h1, h2, h3 { letter-spacing: -0.03em; }
</style>
""",
    unsafe_allow_html=True,
)

if "brain" not in st.session_state:
    st.session_state.brain = Orbit()
if "brief" not in st.session_state:
    st.session_state.brief = None

brain: Orbit = st.session_state.brain

st.title("ORBIT  Org Brain")
st.caption("AI-native payment operations · Investigator · Router · Recon · human stays in the loop")

q = st.text_input("Search merchants, tickets, runbooks", placeholder="IRCTC, PayU, Flipkart, runbook…")
if q:
    hits = brain.search(q)
    if hits:
        st.write(" · ".join(f"{h['label']} ({h['kind']})" for h in hits))
    else:
        st.write("No hits")

st.subheader("Incoming signals")
cols = st.columns(4)
ids = list(SIGNALS)
for i, sid in enumerate(ids):
    s = SIGNALS[sid]
    with cols[i]:
        if st.button(f"{s['severity']} · {s['title']}", key=sid, use_container_width=True):
            st.session_state.brief = brain.ingest(sid)

brief = st.session_state.brief
left, right = st.columns([1.4, 1])
with left:
    st.subheader("Agent briefing")
    if not brief:
        st.info("Click a signal. Agents propose. You decide. They never capture funds.")
    else:
        st.success(brief["synthesis"])
        for a in brief["agents"]:
            with st.expander(f"{a['agent']} · {a['lane']} — {a['verdict']}", expanded=True):
                st.write(a["narrative"])
                for act in a["actions"]:
                    st.write(f"- {act}")
with right:
    st.subheader("Knowledge graph")
    if brief:
        nodes = brief["graph"]["nodes"]
        st.dataframe(
            [{"kind": n["kind"], "label": n["label"], "id": n["id"]} for n in nodes],
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.caption("Neighborhood appears after a briefing.")
