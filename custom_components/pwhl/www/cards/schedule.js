import { PwhlCard, define, t, esc, fmtDate, chip } from "../lib/base.js";

// "Place Bell | Laval" -> "Place Bell, Laval". Falls back to home/away when unknown.
function place(g, hass) {
  const v = (g.venue || "").split("|").map((s) => s.trim()).filter(Boolean).join(", ");
  if (v && v.toUpperCase() !== "TBD") return v;
  return g.home ? t(hass, "home") : t(hass, "away");
}

class PwhlScheduleCard extends PwhlCard {
  static key = "schedule_list";
  static check = (st) => Array.isArray(st.attributes.games) && st.attributes.games[0]?.opponent_id !== undefined;
  static defaults = { mode: "tabs", limit: 8 };
  static css = `
    .g { display:grid; grid-template-columns: 62px 1fr auto; gap: 10px; align-items:center; padding: 8px 0; border-bottom: 1px solid var(--divider-color); }
    .g:last-child { border-bottom: none; }
    .g .d { font-size:.8em; line-height:1.25; color: var(--secondary-text-color); }
    .g .d b { display:block; color: var(--primary-text-color); font-size:1.1em; }
    .g .o { display:flex; align-items:center; gap: 10px; min-width:0; }
    .g .o img { height: 30px; width: 30px; object-fit: contain; }
    .g .o .n { font-weight:600; line-height:1.2; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
    .g .o .v { font-size:.78em; color: var(--secondary-text-color); font-weight:400; }
    .g .r { text-align:right; font-variant-numeric: tabular-nums; }
    .g .r .s { font-weight:700; margin-left: 6px; }
    .g.next { background: color-mix(in srgb, var(--primary-color) 10%, transparent); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 8px; }
    .live { color: var(--error-color, #db4437); font-weight:700; }
  `;

  render(st, hass) {
    const c = this._config;
    const all = st.attributes.games || [];
    let tab = c.mode === "tabs" ? (this._tab || "upcoming") : c.mode;
    let games = all.filter((g) => (tab === "past" ? g.final : !g.final));
    if (tab === "past") games = games.reverse();
    if (c.mode === "all") games = all;
    games = games.slice(0, c.limit || 8);
    const nextId = all.find((g) => !g.final)?.game_id;
    const tabs = c.mode === "tabs"
      ? `<div class="tabs"><button class="tab ${tab === "upcoming" ? "on" : ""}" data-tab="upcoming">${esc(t(hass, "upcoming"))}</button><button class="tab ${tab === "past" ? "on" : ""}" data-tab="past">${esc(t(hass, "past"))}</button></div>` : "";
    if (!games.length) return `${tabs}<div class="empty">${esc(t(hass, "no_game"))}</div>`;
    const rows = games.map((g) => {
      const day = fmtDate(hass, g.date, { weekday: "short" });
      const dm = fmtDate(hass, g.date, { month: "short", day: "numeric" });
      const time = fmtDate(hass, g.date, { hour: "numeric", minute: "2-digit" });
      let right;
      if (g.live) right = `<span class="live">${esc(t(hass, "in"))}</span><span class="s">${esc(g.team_score)}–${esc(g.opponent_score)}</span>`;
      else if (g.final) right = `${chip(hass, g.result)}<span class="s">${esc(g.team_score)}–${esc(g.opponent_score)}</span>`;
      else right = esc(time);
      return `<div class="g ${g.game_id === nextId ? "next" : ""}">
        <div class="d">${esc(day)}<b>${esc(dm)}</b></div>
        <div class="o"><img src="${esc(g.opponent_logo)}" alt=""><div style="min-width:0"><div class="n">${esc(g.opponent_name)}</div><div class="v">${esc(place(g, hass))}</div></div></div>
        <div class="r">${right}</div></div>`;
    }).join("");
    return `${tabs}<div class="wrap">${rows}</div>`;
  }
  static sizeHint = 6;
}

define("pwhl-schedule-card", PwhlScheduleCard, { name: "PWHL schedule", description: "Upcoming games and results of a PWHL team" });
