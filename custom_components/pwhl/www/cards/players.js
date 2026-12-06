import { PwhlCard, define, t, esc, findEntity } from "../lib/base.js";

const num = (v) => { const n = Number(v); return Number.isFinite(n) ? n : -Infinity; };

// column key -> [translation key, row field, formatter, default sort direction]
const SKATER_COLS = {
  gp: ["gp", "games_played"], g: ["goals_short", "goals"], a: ["assists_short", "assists"],
  pts: ["points_short", "points"], pm: ["pm", "plus_minus", (v) => (num(v) > 0 ? `+${v}` : v)],
  pim: ["pim", "penalty_minutes"], sog: ["sog", "shots"], shp: ["shp", "shooting_percentage", (v) => (v === "" || v == null ? "–" : `${v}`)],
  hits: ["hits", "hits"], blk: ["blocks", "shots_blocked_by_player"], fo: ["fo", "faceoff_pct", (v) => (num(v) > 0 ? `${v}` : "–")],
  ppg: ["power_play", "power_play_goals"], toi: ["toi", "ice_time_per_game_avg", (v) => v || "–"],
};
const GOALIE_COLS = {
  gp: ["gp", "games_played"], w: ["w", "wins"], l: ["l", "losses"], otl: ["otl", "ot_losses"],
  svp: ["svp", "save_percentage", (v) => (v ? Number(v).toFixed(3).replace(/^0/, "") : "–"), "desc"],
  gaa: ["gaa", "goals_against_average", (v) => (v ? Number(v).toFixed(2) : "–"), "asc"],
  so: ["so_short", "shutouts"], sa: ["sa", "shots"], sv: ["sv", "saves"], ga: ["ga", "goals_against"], toi: ["toi", "minutes_played"],
};

class StatsTable extends PwhlCard {
  static css = `
    ha-card { container-type: inline-size; }
    .wrap { padding-left: 10px; padding-right: 10px; }
    td, th { padding-left: 3px; padding-right: 3px; }
    td.rk { color: var(--secondary-text-color); width: 1.4em; }
    td.l { width: 100%; max-width: 0; }
    td.l .name { display: block; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
    td.hl, th.hl { font-weight:700; }
    /* No scrollbar: drop the secondary columns when the card gets narrow. */
    @container (max-width: 480px) {
      .c-shp, .c-hits, .c-blk, .c-fo, .c-ppg, .c-toi, .c-sa, .c-sv, .c-ga { display: none; }
    }
    @container (max-width: 380px) {
      .c-sog, .c-pim, .c-otl, .c-so, .c-gp { display: none; }
    }
  `;
  _table(hass, rows, cols, defs, defaultSort, logos) {
    const sortKey = defs[this._sort] ? this._sort : defaultSort;
    const [, field, , dir] = defs[sortKey];
    rows = [...rows].sort((a, b) => (dir === "asc" ? num(a[field]) - num(b[field]) : num(b[field]) - num(a[field])));
    if (this._config.limit) rows = rows.slice(0, this._config.limit);
    const head = cols.map((k) => `<th class="sort c-${k} ${k === sortKey ? "active" : ""}" data-sort="${k}">${esc(t(hass, defs[k][0]))}</th>`).join("");
    const body = rows.map((r, i) => `<tr><td class="rk">${i + 1}</td><td class="l"><span class="name">${logos?.[r.team_code] ? `<img class="logo" src="${esc(logos[r.team_code])}" alt="">` : ""}${esc(r.name)} <span class="muted">${esc(r.position || "")}</span></span></td>${cols.map((k) => {
      const [, f, fmt] = defs[k]; const v = r[f];
      return `<td class="c-${k} ${k === sortKey ? "hl" : ""}">${esc(fmt ? fmt(v) : v ?? "")}</td>`;
    }).join("")}</tr>`).join("");
    return `<div class="wrap"><table><tr><th class="l" colspan="2">${esc(t(hass, "player"))}</th>${head}</tr>${body}</table></div>`;
  }
}

class PwhlSkatersCard extends StatsTable {
  static key = "top_scorer";
  static check = (st) => Array.isArray(st.attributes.skaters);
  static defaults = { columns: ["gp", "g", "a", "pts", "pm", "pim", "sog", "shp"], limit: 0, sort: "pts" };
  render(st, hass) {
    const rows = st.attributes.skaters || [];
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    return this._table(hass, rows, this._config.columns, SKATER_COLS, this._config.sort);
  }
  static sizeHint = 8;
}

class PwhlGoaliesCard extends StatsTable {
  static key = "top_goalie";
  static check = (st) => Array.isArray(st.attributes.goalies);
  static defaults = { columns: ["gp", "w", "l", "otl", "svp", "gaa", "so"], sort: "svp" };
  render(st, hass) {
    const rows = st.attributes.goalies || [];
    if (!rows.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;
    return this._table(hass, rows, this._config.columns, GOALIE_COLS, this._config.sort);
  }
  static sizeHint = 4;
}

// League leaders: several categories, top N each.
const LEADER_CATS = {
  goals: ["skaters", "goals", "desc"], assists: ["skaters", "assists", "desc"], points: ["skaters", "points", "desc"],
  plus_minus: ["skaters", "plus_minus", "desc", (v) => (num(v) > 0 ? `+${v}` : v)],
  penalty_minutes: ["skaters", "penalty_minutes", "desc"], shots: ["skaters", "shots", "desc"], hits: ["skaters", "hits", "desc"],
  power_play_goals: ["skaters", "power_play_goals", "desc"],
  wins: ["goalies", "wins", "desc"], shutouts: ["goalies", "shutouts", "desc"],
  save_percentage: ["goalies", "save_percentage", "desc", (v) => Number(v).toFixed(3).replace(/^0/, "")],
  goals_against_average: ["goalies", "goals_against_average", "asc", (v) => Number(v).toFixed(2)],
};

class PwhlLeadersCard extends PwhlCard {
  static key = "league_skaters";
  static check = null;
  static defaults = { categories: ["points", "goals", "assists", "save_percentage"], limit: 5, min_games: 1 };
  static css = `
    .cat { margin: 4px 0 14px; }
    .cat h4 { margin: 8px 0 4px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .row { display:grid; grid-template-columns: 1.4em 24px 1fr auto; gap: 8px; align-items:center; padding: 5px 0; border-bottom: 1px solid var(--divider-color); }
    .row:last-child { border-bottom:none; }
    .row .v { font-weight:700; font-variant-numeric: tabular-nums; }
    .row.first .nm { font-weight:700; }
    .row .rk { color: var(--secondary-text-color); }
  `;

  render(st, hass) {
    const c = this._config;
    const goaliesId = findEntity(hass, c, "league_goalies", (s) => Array.isArray(s.attributes.goalies));
    const standingsId = findEntity(hass, c, "standings", (s) => Array.isArray(s.attributes.teams));
    const data = { skaters: st.attributes.skaters || [], goalies: (goaliesId && hass.states[goaliesId]?.attributes.goalies) || [] };
    const logos = {};
    for (const r of (standingsId && hass.states[standingsId]?.attributes.teams) || []) logos[r.team_code] = r.logo;
    const gameId = findEntity(hass, c, "game", (s) => s.attributes.team_abbr !== undefined);
    const me = c.highlight || (gameId && hass.states[gameId]?.attributes.team_abbr);
    if (!data.skaters.length && !data.goalies.length) return `<div class="empty">${esc(t(hass, "no_data"))}</div>`;

    let h = '<div class="wrap">';
    for (const cat of c.categories) {
      const def = LEADER_CATS[cat];
      if (!def) continue;
      const [group, field, dir, fmt] = def;
      let rows = data[group].filter((r) => num(r[field]) > -Infinity && r[field] !== "" && r[field] != null);
      if (group === "goalies") rows = rows.filter((r) => num(r.games_played) >= c.min_games);
      rows.sort((a, b) => (dir === "asc" ? num(a[field]) - num(b[field]) : num(b[field]) - num(a[field])));
      rows = rows.slice(0, c.limit);
      if (!rows.length) continue;
      h += `<div class="cat"><h4>${esc(t(hass, "cat_" + cat))}</h4>${rows.map((r, i) => `
        <div class="row ${i === 0 ? "first" : ""}" ${r.team_code === me ? 'style="background:color-mix(in srgb, var(--primary-color) 12%, transparent)"' : ""}>
          <span class="rk">${i + 1}</span><img class="logo" src="${esc(logos[r.team_code] || "")}" alt="">
          <span class="nm">${esc(r.name)} <span class="muted">${esc(r.team_code || "")}</span></span>
          <span class="v">${esc(fmt ? fmt(r[field]) : r[field])}</span></div>`).join("")}</div>`;
    }
    return h + "</div>";
  }
  static sizeHint = 8;
}

define("pwhl-skaters-card", PwhlSkatersCard, { name: "PWHL skater stats", description: "Sortable skater statistics for a team" });
define("pwhl-goalies-card", PwhlGoaliesCard, { name: "PWHL goalie stats", description: "Goalie statistics for a team" });
define("pwhl-leaders-card", PwhlLeadersCard, { name: "PWHL league leaders", description: "Statistical leaders across the league" });
