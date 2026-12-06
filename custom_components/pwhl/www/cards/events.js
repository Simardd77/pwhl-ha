import { PwhlCard, define, t, esc, periodOrder, mmss, periodName, penaltyText } from "../lib/base.js";
import { sideOf } from "./game.js";

const STATES = ["pre", "in", "post", "not_found"];

class PwhlEventsCard extends PwhlCard {
  static key = "game";
  static check = (st) => STATES.includes(st.state) && st.attributes.team_abbr !== undefined;
  static defaults = { show_goals: true, show_penalties: true, latest_first: false };
  static css = `
    .ev { display:grid; grid-template-columns: 46px 28px 1fr auto; gap: 8px; align-items:center; padding: 7px 0; border-bottom: 1px solid var(--divider-color); }
    .ev:last-child { border-bottom: none; }
    .ev .tm { font-size:.85em; color: var(--secondary-text-color); font-variant-numeric: tabular-nums; }
    .ev ha-icon { --mdc-icon-size: 20px; vertical-align: -4px; }
    .goal-ico { color: var(--primary-text-color); }
    .pen-ico { color: var(--warning-color, #ffa600); }
    .ev .who { font-weight:600; }
    .ev .ast { font-size:.8em; color: var(--secondary-text-color); }
    .ev .sc { font-weight:700; font-variant-numeric: tabular-nums; text-align: right; white-space: nowrap; }
    .ev .sc small { display: block; font-size: .7em; font-weight: 400; color: var(--secondary-text-color); }
    .ph { margin: 12px 0 2px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .tag { font-size:.68em; font-weight:700; padding: 0 5px; border-radius:4px; background: var(--secondary-text-color); color:#fff; margin-left:4px; vertical-align: middle; }
  `;

  render(st, hass) {
    const a = st.attributes, c = this._config;
    const items = [];
    if (c.show_goals) for (const g of a.goals || []) items.push({ k: "goal", e: g });
    if (c.show_penalties) for (const p of a.penalties || []) items.push({ k: "pen", e: p });
    if (!items.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    items.sort((x, y) => periodOrder(x.e.period) - periodOrder(y.e.period) || mmss(x.e.time) - mmss(y.e.time));
    if (c.latest_first) items.reverse();
    const T = sideOf(a, "team"), O = sideOf(a, "opponent");
    let last = null, h = '<div class="wrap">';
    for (const { k, e } of items) {
      if (e.period !== last) { h += `<div class="ph">${esc(periodName(hass, e.period))}</div>`; last = e.period; }
      const S = e.side === "team" ? T : O;
      if (k === "goal") {
        const tags = [e.power_play && t(hass, "power_play"), e.short_handed && t(hass, "short_handed"), e.empty_net && t(hass, "empty_net"), e.game_winning && t(hass, "game_winning"), e.penalty_shot && t(hass, "penalty_shot")].filter(Boolean);
        const ast = e.assists?.length ? e.assists.map((x) => esc(x.name)).join(", ") : t(hass, "unassisted");
        h += `<div class="ev"><span class="tm">${esc(e.time)}</span><img class="logo" src="${esc(S.logo)}" alt="">
          <div><div class="who"><ha-icon class="ico goal-ico" icon="mdi:hockey-puck"></ha-icon> ${esc(e.scorer)}${e.number ? ` #${esc(e.number)}` : ""}${tags.map((x) => `<span class="tag">${esc(x)}</span>`).join("")}</div><div class="ast">${ast}</div></div>
          <span class="sc">${esc(e.team_score)} – ${esc(e.opponent_score)}<small>${esc(T.abbr)} – ${esc(O.abbr)}</small></span></div>`;
      } else {
        h += `<div class="ev"><span class="tm">${esc(e.time)}</span><img class="logo" src="${esc(S.logo)}" alt="">
          <div><div class="who"><ha-icon class="ico pen-ico" icon="mdi:whistle"></ha-icon> ${esc(e.player || "")}${e.number ? ` #${esc(e.number)}` : ""}</div>
          <div class="ast">${esc(penaltyText(hass, e.description))}${e.served_by ? ` (${esc(t(hass, "served_by"))} ${esc(e.served_by)})` : ""}${e.class ? ` · ${esc(penaltyText(hass, e.class))}` : ""}</div></div>
          <span class="sc">${esc(e.minutes)}'</span></div>`;
      }
    }
    return h + "</div>";
  }
  static sizeHint = 5;
}

define("pwhl-events-card", PwhlEventsCard, { name: "PWHL game events", description: "Goals and penalties timeline" });
