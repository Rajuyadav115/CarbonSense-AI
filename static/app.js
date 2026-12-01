const COLORS = ["#1b7f5c","#2aa198","#e08a1e","#d64545","#5b7fd6","#8e6bbf","#9aa5a0"];
const $ = s => document.querySelector(s);

async function post(url, body) {
  const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
  return r.json();
}

function donut(parts) {
  const entries = Object.entries(parts), sum = entries.reduce((a, [, v]) => a + v, 0) || 1;
  let ang = -Math.PI / 2, paths = "";
  entries.forEach(([k, v], i) => {
    const a2 = ang + (v / sum) * 2 * Math.PI, large = (a2 - ang) > Math.PI ? 1 : 0, R = 80, r = 50;
    const p = (a, rad) => [100 + rad * Math.cos(a), 100 + rad * Math.sin(a)].join(",");
    paths += `<path d="M${p(ang, R)} A${R},${R} 0 ${large} 1 ${p(a2 - 0.001, R)} L${p(a2 - 0.001, r)} A${r},${r} 0 ${large} 0 ${p(ang, r)}Z" fill="${COLORS[i % 7]}"/>`;
    ang = a2;
  });
  const legend = entries.map(([k, v], i) =>
    `<div><i style="background:${COLORS[i % 7]}"></i>${k}: <b>${v}</b> kg (${Math.round(100 * v / sum)}%)</div>`).join("");
  $("#donut").innerHTML = `<div class="donutwrap"><svg width="190" height="190" viewBox="0 0 200 200">${paths}
    <text x="100" y="98" text-anchor="middle" font-size="20" font-weight="700" fill="#0e5c42">${Math.round(sum)}</text>
    <text x="100" y="116" text-anchor="middle" font-size="11" fill="#5f7a71">kg / month</text></svg>
    <div class="legend">${legend}</div></div>`;
}

function compare(r) {
  const max = Math.max(r.total_kg, r.world_avg, r.india_avg, r.target) * 1.1;
  const row = (l, v, c) => `<div class="bar"><div class="lbl"><span>${l}</span><b>${v} kg</b></div>
    <div class="track"><div class="fill" style="width:${100 * v / max}%;background:${c}"></div></div></div>`;
  $("#compare").innerHTML = row("You", r.total_kg, "#1b7f5c") + row("World average", r.world_avg, "#9aa5a0") +
    row("India average", r.india_avg, "#e08a1e") + row("Sustainable target (1.5\u00b0C)", r.target, "#5b7fd6");
}

function recs(list) {
  $("#recs").innerHTML = list.map((x, i) => `<div class="rec"><div class="n">${i + 1}</div>
    <div class="t">${x.title}<span>${x.category}</span></div>
    <div class="s">-${x.saving_kg} kg<span>${x.saving_pct}% per month</span></div></div>`).join("");
}

function proj(r) {
  const pts = r.projection, W = 560, H = 190, pad = 34, mx = Math.max(...pts) * 1.1, mn = Math.min(r.target, ...pts) * 0.8;
  const x = i => pad + i * (W - 2 * pad) / (pts.length - 1), y = v => H - 26 - (v - mn) / (mx - mn) * (H - 50);
  const line = pts.map((v, i) => `${x(i)},${y(v)}`).join(" ");
  const dots = pts.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="4" fill="#1b7f5c"/><text x="${x(i)}" y="${y(v) - 9}" font-size="11" text-anchor="middle" fill="#17302a">${Math.round(v)}</text>
    <text x="${x(i)}" y="${H - 6}" font-size="11" text-anchor="middle" fill="#5f7a71">${i == 0 ? "Now" : "M" + i}</text>`).join("");
  const ty = y(r.target);
  $("#proj").innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%"><line x1="${pad}" x2="${W - pad}" y1="${ty}" y2="${ty}" stroke="#5b7fd6" stroke-dasharray="5 4"/>
    <text x="${pad}" y="${ty + 15}" font-size="11" text-anchor="start" fill="#5b7fd6">Sustainable target ${r.target} kg</text>
    <polyline points="${line}" fill="none" stroke="#1b7f5c" stroke-width="3"/>${dots}</svg>`;
  $("#after").innerHTML = `Following the top 3 recommendations could bring you to <b>${r.after_kg} kg/month</b>, saving about
    <b>${(r.total_kg - r.after_kg).toFixed(0)} kg</b> monthly &mdash; equal to planting about <b>${r.trees_equivalent} trees</b> a year.`;
}

async function run() {
  const body = {};
  new FormData($("#f")).forEach((v, k) => body[k] = v);
  $("#go").textContent = "Analysing...";
  const r = await post("/api/analyse", body);
  $("#go").textContent = "Recalculate";
  $("#results").classList.remove("hidden");
  $("#total").textContent = r.total_kg; $("#yearly").textContent = r.yearly_tonnes;
  $("#rating").textContent = r.rating + " footprint"; $("#rating").className = "rating " + r.rating;
  $("#msg").textContent = r.message;
  donut(r.breakdown); compare(r); recs(r.recommendations); proj(r);
}

function add(cls, t) { const d = document.createElement("div"); d.className = cls; d.textContent = t; $("#log").appendChild(d); $("#log").scrollTop = 1e6; }
async function ask(t) {
  t = (t || $("#q").value).trim(); if (!t) return;
  add("me", t); $("#q").value = "";
  add("bot", (await post("/api/chat", {message: t})).reply);
}
$("#go").addEventListener("click", run);
$("#s").addEventListener("click", () => ask());
$("#q").addEventListener("keydown", e => { if (e.key === "Enter") ask(); });
document.querySelectorAll(".chip").forEach(c => c.addEventListener("click", () => ask(c.textContent)));
