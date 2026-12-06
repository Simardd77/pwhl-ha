import { PwhlCard, define, t, esc, fmtDate, findEntity } from "../lib/base.js";

class PwhlLeagueScheduleCard extends PwhlCard {
  static key = "league_schedule_list";
  static tick = 60000;
  static check = (st) => Array.isArray(st.attributes.games) && st.attributes.games[0]?.home !== undefined;
  static defaults = { mode: "tabs", limit: 12, show_names: false, group_by_date: true };
  static css = `
    .day { margin: 12px 0 2px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .day:first-child { margin-top: 0; }
    .m { display:grid; grid-template-columns: 1fr 74px 1fr; gap: 6px; align-items:center; padding: 7px 0; border-bottom: 1px solid var(--divider-color); }
    .m:last-child { border-bottom: none; }
    .m.me { background: color-mix(in srgb, var(--primary-color) 10%, transparent); margin: 0 -8px; padding-left: 8px; padding-right: 8px; border-radius: 8px; }
    .tm { display:flex; align-items:center; gap: 8px; min-width:0; font-weight:600; }
    .tm.r { flex-direction: row-reverse; text-align: right; }
    .tm img { height: 28px; width: 28px; object-fit: contain; flex: none; }
    .tm span { overflow:hidden; text-overflow: ellipsis; white-space:nowrap; }
    .tm.lose { opacity: .55; font-weight: 400; }
    .c { text-align:center; font-variant-numeric: tabular-nums; }
    .c .s { font-weight:700; font-size:1.05em; }
    .c .x { font-size:.72em; color: var(--secondary-text-color); }
    .c .live { color: var(--error-color, #db4437); font-weight:700; font-size:.8em; }
  `;

  render(st, hass) {
    const c = this._config;
    let all = st.attributes.games || [];
    if (c.team) all = all.filter((g) => g.home.abbr === c.team || g.away.abbr === c.team);
    const gameId = findEntity(hass, c, "game", (s) => s.attributes.team_abbr !== undefined);
    const me = c.highlight || (gameId && hass.states[gameId]?.attributes.team_abbr);

    const tab = c.mode === "tabs" ? (this._tab || "upcoming") : c.mode;
    let games = tab === "all" ? all : all.filter((g) => (tab === "past" ? g.final : !g.final));
    if (tab === "past") games = [...games].reverse();
    games = games.slice(0, c.limit);

    const tabs = c.mode === "tabs"
      ? `<div class="tabs"><button class="tab ${tab === "upcoming" ? "on" : ""}" data-tab="upcoming">${esc(t(hass, "upcoming"))}</button><button class="tab ${tab === "past" ? "on" : ""}" data-tab="past">${esc(t(hass, "past"))}</button></div>`
      : "";
    if (!games.length) return `${tabs}<div class="empty">${esc(t(hass, "no_game"))}</div>`;

    const today = new Date().toDateString();
    const tomorrow = new Date(Date.now() + 86400000).toDateString();
    let last = "", h = '<div class="wrap">';
    for (const g of games) {
      const d = new Date(g.date);
      if (c.group_by_date && d.toDateString() !== last) {
        last = d.toDateString();
        const label = last === today ? t(hass, "today") : last === tomorrow ? t(hass, "tomorrow")
          : fmtDate(hass, g.date, { weekday: "long", month: "short", day: "numeric" });
        h += `<div class="day">${esc(label)}</div>`;
      }
      const hw = g.final && g.home.score > g.away.score, aw = g.final && g.away.score > g.home.score;
      const name = (s) => esc(c.show_names ? s.name : s.abbr);
      let mid;
      if (g.live) mid = `<div class="live">${esc(t(hass, "in"))}</div><div class="s">${esc(g.away.score)}–${esc(g.home.score)}</div><div class="x">${esc(g.status || "")}</div>`;
      else if (g.final) mid = `<div class="s">${esc(g.away.score)}–${esc(g.home.score)}</div><div class="x">${esc(g.shootout ? t(hass, "so") : g.overtime ? t(hass, "ot") : t(hass, "final"))}</div>`;
      else mid = `<div class="s">${esc(fmtDate(hass, g.date, { hour: "numeric", minute: "2-digit" }))}</div>`;
      const mine = me && (g.home.abbr === me || g.away.abbr === me);
      h += `<div class="m ${mine ? "me" : ""}">
        <div class="tm ${hw ? "lose" : ""}"><img src="${esc(g.away.logo)}" alt=""><span>${name(g.away)}</span></div>
        <div class="c">${mid}</div>
        <div class="tm r ${aw ? "lose" : ""}"><img src="${esc(g.home.logo)}" alt=""><span>${name(g.home)}</span></div></div>`;
    }
    return `${tabs}${h}</div>`;
  }
  static sizeHint = 7;
}

define("pwhl-league-schedule-card", PwhlLeagueScheduleCard, { name: "PWHL league schedule", description: "Upcoming games and results for every team in the league" });
