import { PwhlCard, define, t, esc, fmtDate } from "../lib/base.js";
import { sideOf } from "./game.js";

const STATES = ["pre", "in", "post", "not_found"];

class PwhlBoxscoreCard extends PwhlCard {
  static key = "game";
  static check = (st) => STATES.includes(st.state) && st.attributes.team_abbr !== undefined;
  static defaults = { tabs: ["skaters", "goalies", "info"] };
  static css = `
    .team { display:flex; align-items:center; gap:8px; margin: 14px 0 4px; font-weight:700; }
    .team img { height: 26px; }
    ha-card { container-type: inline-size; }
    .wrap { padding-left: 10px; padding-right: 10px; }
    td, th { padding-left: 3px; padding-right: 3px; }
    /* No scrollbar: drop the secondary columns when the card gets narrow. */
    @container (max-width: 560px) { .c-fo { display: none; } }
    @container (max-width: 470px) { .c-blk { display: none; } }
    @container (max-width: 400px) { .c-hits, .c-toi { display: none; } }
    td.num { color: var(--secondary-text-color); width: 1.8em; }
    td.l { max-width: 150px; overflow: hidden; text-overflow: ellipsis; }
    .dec { font-weight:700; }
    dl { display:grid; grid-template-columns: auto 1fr; gap: 4px 12px; margin: 8px 0; font-size:.9em; }
    dt { color: var(--secondary-text-color); }
    dd { margin:0; }
  `;

  render(st, hass) {
    const a = st.attributes;
    if (!a.team_lineup || !(a.team_lineup.skaters || []).length) {
      return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    }
    const tabs = this._config.tabs;
    const cur = tabs.includes(this._tab) ? this._tab : tabs[0];
    const T = sideOf(a, "team"), O = sideOf(a, "opponent");
    const labels = { skaters: t(hass, "skaters"), goalies: t(hass, "goalies"), info: t(hass, "officials") };
    const bar = `<div class="tabs">${tabs.map((k) => `<button class="tab ${k === cur ? "on" : ""}" data-tab="${k}">${esc(labels[k])}</button>`).join("")}</div>`;
    let body = "";
    for (const [S, L] of [[T, a.team_lineup], [O, a.opponent_lineup]]) {
      if (cur === "skaters") body += this._skaters(hass, S, L);
      else if (cur === "goalies") body += this._goalies(hass, S, L);
    }
    if (cur === "info") body = this._info(hass, a);
    return `${bar}<div class="wrap">${body}</div>`;
  }

  _head(S) {
    return `<div class="team"><img src="${esc(S.logo)}" alt="">${esc(S.name)}<span class="muted" style="margin-left:auto">${esc(S.score)}</span></div>`;
  }

  _skaters(hass, S, L) {
    const rows = [...L.skaters].sort((x, y) => y.points - x.points || y.goals - x.goals || x.pim - y.pim);
    const fo = (p) => (p.faceoff_attempts ? `${p.faceoff_wins}/${p.faceoff_attempts}` : "–");
    return `${this._head(S)}<table><tr><th class="l" colspan="2">${esc(t(hass, "player"))}</th><th>${esc(t(hass, "goals_short"))}</th><th>${esc(t(hass, "assists_short"))}</th><th>${esc(t(hass, "points_short"))}</th><th>${esc(t(hass, "pm"))}</th><th>${esc(t(hass, "pim"))}</th><th>${esc(t(hass, "sog"))}</th><th class="c-blk">${esc(t(hass, "blocks"))}</th><th class="c-hits">${esc(t(hass, "hits"))}</th><th class="c-fo">${esc(t(hass, "fo"))}</th></tr>
      ${rows.map((p) => `<tr><td class="num">${esc(p.number)}</td><td class="l">${esc(p.name)} <span class="muted">${esc(p.position)}</span></td><td>${p.goals}</td><td>${p.assists}</td><td><b>${p.points}</b></td><td>${p.plus_minus > 0 ? "+" : ""}${p.plus_minus}</td><td>${p.pim}</td><td>${p.shots}</td><td class="c-blk">${p.blocks}</td><td class="c-hits">${p.hits}</td><td class="c-fo">${fo(p)}</td></tr>`).join("")}</table>`;
  }

  _goalies(hass, S, L) {
    const dec = { W: "wl_W", L: "wl_L", OTL: "wl_OTL", SOL: "wl_SOL" };
    return `${this._head(S)}<table><tr><th class="l" colspan="2">${esc(t(hass, "player"))}</th><th class="c-toi">${esc(t(hass, "toi"))}</th><th>${esc(t(hass, "sa"))}</th><th>${esc(t(hass, "sv"))}</th><th>${esc(t(hass, "ga"))}</th><th>${esc(t(hass, "svp"))}</th><th></th></tr>
      ${L.goalies.map((g) => `<tr><td class="num">${esc(g.number)}</td><td class="l">${esc(g.name)}</td><td class="c-toi">${esc(g.time || "–")}</td><td>${g.shots_against}</td><td>${g.saves}</td><td>${g.goals_against}</td><td>${g.save_pct != null ? g.save_pct.toFixed(3).replace(/^0/, "") : "–"}</td><td class="dec">${g.decision ? esc(t(hass, dec[g.decision])) : ""}</td></tr>`).join("")}</table>`;
  }

  _info(hass, a) {
    const rows = [];
    if (a.venue) rows.push([t(hass, "venue"), `${a.venue}${a.location ? ", " + a.location : ""}`]);
    if (a.date) rows.push([t(hass, "game_type"), `${fmtDate(hass, a.date, { dateStyle: "long", timeStyle: "short" })}${a.game_number ? " · #" + a.game_number : ""}`]);
    if (a.attendance) rows.push([t(hass, "attendance"), a.attendance]);
    if (a.game_length) rows.push([t(hass, "period"), a.game_length]);
    for (const o of a.officials || []) rows.push([o.role, `${o.name}${o.number ? " #" + o.number : ""}`]);
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    return `<dl>${rows.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("")}</dl>`;
  }
  static sizeHint = 8;
}

define("pwhl-boxscore-card", PwhlBoxscoreCard, { name: "PWHL box score", description: "Player lines, goalies and officials for the current or last game" });
