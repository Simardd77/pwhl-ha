import { PwhlCard, define, t, esc, findEntity } from "../lib/base.js";

const COLS = {
  gp: (r) => r.games_played, w: (r) => r.wins, l: (r) => r.losses, otl: (r) => r.non_reg_losses,
  pts: (r) => r.points, gf: (r) => r.goals_for, ga: (r) => r.goals_against,
  diff: (r) => { const d = Number(r.goals_for) - Number(r.goals_against); return d > 0 ? `+${d}` : d; },
  strk: (r) => r.streak_wl || "–", pct: (r) => r.percentage,
};

class PwhlStandingsCard extends PwhlCard {
  static key = "standings";
  static check = (st) => Array.isArray(st.attributes.teams);
  static defaults = { view: "tabs", columns: ["gp", "w", "l", "otl", "pts", "gf", "ga", "diff", "strk"], show_name: true };
  static css = `
    .conf { margin: 12px 0 2px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    td.rk { color: var(--secondary-text-color); width: 1.6em; }
    td.pts, th.pts { font-weight: 700; }
    ha-card { container-type: inline-size; }
    .wrap { padding-left: 10px; padding-right: 10px; }
    td, th { padding-left: 3px; padding-right: 3px; }
    td.l .name { min-width: 0; }
    .abbr { display: none; }
    /* No scrollbar: drop the secondary columns when the card gets narrow. */
    @container (max-width: 560px) {
      .full { display: none; }
      .abbr { display: inline; }
    }
    @container (max-width: 440px) {
      .c-gf, .c-ga { display: none; }
    }
    @container (max-width: 330px) {
      .c-diff, .c-strk { display: none; }
    }
  `;

  render(st, hass) {
    const c = this._config;
    const rows = [...(st.attributes.teams || [])].sort((a, b) => Number(a.overall_rank) - Number(b.overall_rank));
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    const gameId = findEntity(hass, this._config, "game", (s) => s.attributes.team_abbr !== undefined);
    const me = c.highlight || (gameId && hass.states[gameId]?.attributes.team_abbr);
    const view = c.view === "tabs" ? (this._tab || "league") : c.view;
    const tabs = c.view === "tabs"
      ? `<div class="tabs"><button class="tab ${view === "league" ? "on" : ""}" data-tab="league">${esc(t(hass, "league"))}</button><button class="tab ${view === "conference" ? "on" : ""}" data-tab="conference">${esc(t(hass, "conference"))}</button></div>` : "";
    const head = `<tr><th class="l" colspan="2">${esc(t(hass, "team"))}</th>${c.columns.map((k) => `<th class="c-${k} ${k === "pts" ? "pts" : ""}">${esc(t(hass, k))}</th>`).join("")}</tr>`;
    const line = (r, i) => `<tr class="${r.team_code === me ? "me" : ""}"><td class="rk">${esc(i)}</td><td class="l"><span class="name"><img class="logo" src="${esc(r.logo)}" alt="">${r.clinch ? `<sup class="muted">${esc(r.clinch)}</sup>` : ""}${c.show_name ? `<span class="full">${esc(r.name)}</span><span class="abbr">${esc(r.team_code)}</span>` : esc(r.team_code)}</span></td>${c.columns.map((k) => `<td class="c-${k} ${k === "pts" ? "pts" : ""}">${esc(COLS[k]?.(r) ?? "")}</td>`).join("")}</tr>`;
    let body;
    if (view === "conference") {
      const groups = {};
      for (const r of rows) (groups[r.conference || "—"] ||= []).push(r);
      body = Object.entries(groups).map(([name, rs]) => `<div class="conf">${esc(name)}</div><table>${head}${rs.map((r, i) => line(r, i + 1)).join("")}</table>`).join("");
    } else {
      body = `<table>${head}${rows.map((r, i) => line(r, i + 1)).join("")}</table>`;
    }
    return `${tabs}<div class="wrap">${body}</div>`;
  }
  static sizeHint = 8;
}

define("pwhl-standings-card", PwhlStandingsCard, { name: "PWHL standings", description: "League or conference standings" });
