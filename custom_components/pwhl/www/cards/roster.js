import { PwhlCard, define, t, esc, age } from "../lib/base.js";

const GROUPS = [
  ["forwards", ["C", "LW", "RW", "F", "W"]],
  ["defense", ["LD", "RD", "D"]],
  ["goalies", ["G"]],
];

class PwhlRosterCard extends PwhlCard {
  static key = "roster";
  static check = (st) => Array.isArray(st.attributes.players);
  static defaults = { show_photo: true, show_hometown: true, show_age: true };
  static css = `
    .grp { margin: 14px 0 4px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .p { display:grid; grid-template-columns: 40px 34px 1fr auto; gap: 10px; align-items:center; padding: 6px 0; border-bottom: 1px solid var(--divider-color); }
    .p:last-child { border-bottom:none; }
    .p img.ph { height: 40px; width: 40px; border-radius: 50%; object-fit: cover; background: var(--divider-color); }
    .p .no { font-weight:700; color: var(--pwhl-accent, var(--primary-color)); text-align:center; }
    .p .nm { font-weight:600; }
    .p .ht { font-size:.78em; color: var(--secondary-text-color); }
    .p .ps { text-align:right; font-size:.85em; color: var(--secondary-text-color); }
    .badge { font-size:.65em; font-weight:700; padding: 0 5px; border-radius: 4px; background: var(--info-color, #039be5); color:#fff; margin-left: 6px; vertical-align: middle; }
  `;

  render(st, hass) {
    const c = this._config;
    const players = st.attributes.players || [];
    if (!players.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    let h = '<div class="wrap">';
    for (const [name, positions] of GROUPS) {
      const list = players.filter((p) => positions.includes(p.position)).sort((a, b) => Number(a.number) - Number(b.number));
      if (!list.length) continue;
      h += `<div class="grp">${esc(t(hass, name))} (${list.length})</div>`;
      for (const p of list) {
        const sub = [c.show_age && age(p.birthdate) ? `${t(hass, "age")} ${age(p.birthdate)}` : "", c.show_hometown ? p.hometown : "", p.height].filter(Boolean).join(" · ");
        h += `<div class="p">
          ${c.show_photo ? `<img class="ph" src="${esc(p.image)}" alt="">` : "<span></span>"}
          <div class="no">${esc(p.number)}</div>
          <div><div class="nm">${esc(p.name)}${p.rookie ? `<span class="badge">${esc(t(hass, "rookie"))}</span>` : ""}</div><div class="ht">${esc(sub)}</div></div>
          <div class="ps">${esc(p.position)}${p.shoots ? ` · ${esc(p.shoots)}` : ""}</div></div>`;
      }
    }
    return h + "</div>";
  }
  static sizeHint = 10;
}

define("pwhl-roster-card", PwhlRosterCard, { name: "PWHL roster", description: "Team roster grouped by position" });
