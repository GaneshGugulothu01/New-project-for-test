const FALLBACK = {
  signals: [
    { id: "flipkart_ato", title: "Flipkart ATO cluster", queue: "risk", severity: "HIGH", why: "New Android devices draining gift-card VPAs after password reset." },
    { id: "payu_drop", title: "PayU success rate drop", queue: "infra", severity: "HIGH", why: "Gateway posterior fell 6.2% in 12 minutes." },
    { id: "irctc_recon", title: "IRCTC refund vs capture break", queue: "ledger", severity: "MEDIUM", why: "Payouts will double-spend if we auto-retry." },
    { id: "upi_collect", title: "UPI collect latency (All-India)", queue: "incident", severity: "CRITICAL", why: "Collect path is sick; Swiggy + IRCTC sit on it." },
  ],
};

const $ = (id) => document.getElementById(id);
const API = "";

async function getJSON(url, opts) {
  try {
    const res = await fetch(API + url, opts);
    if (!res.ok) throw new Error("bad");
    return await res.json();
  } catch {
    return null;
  }
}

function renderSignals(signals) {
  $("signals").innerHTML = signals
    .map(
      (s) => `<button class="signal" data-id="${s.id}">
        <b>${s.title}</b>
        <span class="${s.severity}">${s.severity} · ${s.queue}</span><br/>
        <span>${s.why}</span>
      </button>`
    )
    .join("");
  document.querySelectorAll(".signal").forEach((b) =>
    b.addEventListener("click", () => ingest(b.dataset.id))
  );
}

function renderBrief(b) {
  if (!b) return;
  const agents = (b.agents || [])
    .map(
      (a) => `<div class="agent">
        <h3>${a.agent} · ${a.lane}</h3>
        <p><b>${a.verdict}</b></p>
        <p>${a.narrative}</p>
        <ul>${(a.actions || []).map((x) => `<li>${x}</li>`).join("")}</ul>
      </div>`
    )
    .join("");
  const nodes = ((b.graph && b.graph.nodes) || [])
    .map((n) => `<span class="node">${n.kind}: ${n.label}</span>`)
    .join("");
  $("brief").innerHTML = `<p class="synth">${b.synthesis}</p>${agents}`;
  $("graph").innerHTML = nodes || "No neighborhood.";
}

async function ingest(id) {
  const live = await getJSON(`/v1/ingest/${id}`, { method: "POST" });
  if (live) {
    renderBrief(live);
    return;
  }
  $("brief").innerHTML = `<p class="synth">Start the brain to dispatch live agents:</p>
    <p class="hint"><code>python -m orbit serve --port 8090</code> then click again. Offline preview only lists signals.</p>`;
}

async function boot() {
  const snap = await getJSON("/v1/snapshot");
  renderSignals((snap && snap.signals) || FALLBACK.signals);
  $("search").addEventListener("submit", async (e) => {
    e.preventDefault();
    const q = new FormData(e.target).get("q");
    const data = await getJSON("/v1/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q }),
    });
    $("hits").textContent = data
      ? (data.hits || []).map((h) => h.label + " (" + h.kind + ")").join(" · ") || "No hits"
      : "Search needs the local server.";
  });
}

boot();
