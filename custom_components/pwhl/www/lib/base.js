// Shared helpers for the PWHL cards: i18n, entity lookup, styling, base class.

const STRINGS = {
  en: {
    pre: "Upcoming", in: "Live", post: "Final", not_found: "No game",
    final: "Final", final_ot: "Final (OT)", final_so: "Final (SO)", final_unofficial: "Final (unofficial)",
    home: "Home", away: "Away", at: "@", vs: "vs",
    period: "Period", ot: "OT", so: "SO", intermission: "Intermission",
    goal: "Goal", penalty: "Penalty", starting_soon: "Starting soon", waiting_puck_drop: "Waiting for puck drop", today: "Today", tomorrow: "Tomorrow",
    venue: "Venue", tv: "TV", tickets: "Tickets", attendance: "Attendance",
    series: "Season series", form: "Last 5", record: "Record", rank: "Rank",
    goals: "Goals", penalties: "Penalties", stats: "Statistics", stars: "Three stars",
    shots: "Shots", pp: "Power play", pim: "PIM", hits: "Hits", faceoffs: "Faceoffs",
    blocks: "Blocks", periods: "By period", total: "T",
    goals_short: "G", assists_short: "A", points_short: "P",
    power_play: "PP", short_handed: "SH", empty_net: "EN", game_winning: "GWG",
    penalty_shot: "Penalty shot", unassisted: "Unassisted", served_by: "served by",
    no_game: "No upcoming game", no_data: "No data available yet",
    officials: "Officials", skaters: "Skaters", goalies: "Goalies", forwards: "Forwards",
    defense: "Defence", roster: "Roster", standings: "Standings", schedule: "Schedule",
    leaders: "League leaders", team: "Team", player: "Player",
    gp: "GP", w: "W", l: "L", otl: "OTL", pts: "PTS", gf: "GF", ga: "GA", diff: "DIFF", strk: "STRK",
    pm: "+/-", sog: "SOG", shp: "SH%", fo: "FO%", sa: "SA", sv: "SV", svp: "SV%", gaa: "GAA", so_short: "SO", toi: "TOI",
    all: "All", league: "League", conference: "Conference", upcoming: "Upcoming", past: "Results",
    rookie: "Rookie", age: "Age", shoots: "Shoots", hometown: "Hometown", height: "Height", weight: "Weight",
    cat_goals: "Goals", cat_assists: "Assists", cat_points: "Points", cat_plus_minus: "Plus/minus",
    cat_penalty_minutes: "Penalty minutes", cat_shots: "Shots on goal", cat_hits: "Hits",
    cat_wins: "Wins", cat_save_percentage: "Save %", cat_goals_against_average: "GAA", cat_shutouts: "Shutouts",
    cat_power_play_goals: "Power-play goals",
    wl_W: "W", wl_L: "L", wl_OTW: "OTW", wl_OTL: "OTL", wl_SOW: "SOW", wl_SOL: "SOL",
    missing_entity: "PWHL entity not found. Set `entity` to any entity of your team.",
    box: "Box score", lineups: "Lineups", game_type: "Game", ticket: "Buy tickets",
    team_stats: "Team stats", loading: "Loading…", of: "of",
  },
  fr: {
    pre: "À venir", in: "En direct", post: "Terminé", not_found: "Aucun match",
    final: "Final", final_ot: "Final (prol.)", final_so: "Final (tirs de barrage)", final_unofficial: "Final (non officiel)",
    home: "Domicile", away: "Visiteur", at: "@", vs: "contre",
    period: "Période", ot: "Prol.", so: "TB", intermission: "Entracte",
    goal: "But", penalty: "Pénalité", starting_soon: "Début imminent", waiting_puck_drop: "En attente de la mise au jeu", today: "Aujourd'hui", tomorrow: "Demain",
    venue: "Lieu", tv: "Télé", tickets: "Billets", attendance: "Assistance",
    series: "Confrontations", form: "5 derniers", record: "Fiche", rank: "Rang",
    goals: "Buts", penalties: "Pénalités", stats: "Statistiques", stars: "Trois étoiles",
    shots: "Tirs", pp: "Avantage numérique", pim: "Min. pén.", hits: "Mises en échec", faceoffs: "Mises en jeu",
    blocks: "Tirs bloqués", periods: "Par période", total: "T",
    goals_short: "B", assists_short: "A", points_short: "P",
    power_play: "AN", short_handed: "DN", empty_net: "FD", game_winning: "BG",
    penalty_shot: "Tir de pénalité", unassisted: "Sans aide", served_by: "purgée par",
    no_game: "Aucun match à venir", no_data: "Aucune donnée pour l'instant",
    officials: "Officielles", skaters: "Patineuses", goalies: "Gardiennes", forwards: "Attaquantes",
    defense: "Défenseures", roster: "Effectif", standings: "Classement", schedule: "Calendrier",
    leaders: "Meneuses de la ligue", team: "Équipe", player: "Joueuse",
    gp: "PJ", w: "V", l: "D", otl: "DP", pts: "PTS", gf: "BP", ga: "BC", diff: "DIFF", strk: "SÉQ",
    pm: "+/-", sog: "Tirs", shp: "%T", fo: "%MJ", sa: "TA", sv: "AR", svp: "%AR", gaa: "MBC", so_short: "BL", toi: "TG",
    all: "Toutes", league: "Ligue", conference: "Association", upcoming: "À venir", past: "Résultats",
    rookie: "Recrue", age: "Âge", shoots: "Lance", hometown: "Ville", height: "Taille", weight: "Poids",
    cat_goals: "Buts", cat_assists: "Passes", cat_points: "Points", cat_plus_minus: "Plus/moins",
    cat_penalty_minutes: "Minutes de pénalité", cat_shots: "Tirs au but", cat_hits: "Mises en échec",
    cat_wins: "Victoires", cat_save_percentage: "% d'arrêts", cat_goals_against_average: "Moy. buts contre", cat_shutouts: "Blanchissages",
    cat_power_play_goals: "Buts en avantage numérique",
    wl_W: "V", wl_L: "D", wl_OTW: "VP", wl_OTL: "DP", wl_SOW: "VTB", wl_SOL: "DTB",
    missing_entity: "Entité PWHL introuvable. Indiquez `entity` avec n'importe quelle entité de votre équipe.",
    box: "Fiche du match", lineups: "Alignements", game_type: "Match", ticket: "Acheter des billets",
    team_stats: "Stats d'équipe", loading: "Chargement…", of: "de",
  },
};

// Penalty names and classes come from the feed in English.
const PENALTIES_FR = {
  "roughing": "Rudesse", "slashing": "Coup de bâton", "interference": "Obstruction", "hooking": "Accrochage",
  "tripping": "Croc-en-jambe", "holding": "Retenue", "high sticking": "Bâton élevé", "high-sticking": "Bâton élevé",
  "cross checking": "Double-échec", "cross-checking": "Double-échec", "boarding": "Mise en échec contre la bande",
  "charging": "Charge", "elbowing": "Coup de coude", "kneeing": "Mise en échec avec le genou",
  "illegal body checking": "Mise en échec illégale", "body checking": "Mise en échec illégale",
  "checking from behind": "Mise en échec par derrière", "delay of game": "Retard de la partie",
  "too many players": "Trop de joueuses sur la glace", "unsportsmanlike conduct": "Conduite antisportive",
  "fighting": "Bagarre", "spearing": "Coup de lance", "butt ending": "Coup de bout de bâton",
  "head contact": "Contact à la tête", "hand pass": "Passe de la main", "diving": "Plongeon",
  "bench minor": "Mineure au banc", "goalkeeper interference": "Obstruction envers la gardienne",
  "roughing the goalkeeper": "Rudesse envers la gardienne", "closing hand on puck": "Main fermée sur la rondelle",
  "illegal equipment": "Équipement illégal", "face-off violation": "Violation à la mise en jeu",
  "minor": "Mineure", "major": "Majeure", "misconduct": "Inconduite", "game misconduct": "Inconduite de partie",
  "match": "Match", "double minor": "Double mineure", "bench": "Banc",
};
export function penaltyText(hass, raw) {
  if (!raw) return "";
  if (!lang(hass).startsWith("fr")) return raw;
  return PENALTIES_FR[String(raw).trim().toLowerCase()] || raw;
}

export function t(hass, key, vars) {
  const lang = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  let s = (STRINGS[lang] && STRINGS[lang][key]) ?? STRINGS.en[key] ?? key;
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replace(`{${k}}`, v);
  return s;
}

export const lang = (hass) => (hass?.locale?.language || hass?.language || "en");

// Period labels from the game sensor: "1", "2", "3", "OT", "OT2"...
export function periodOrder(label) {
  if (/^\d+$/.test(label)) return Number(label);
  return label === "OT" ? 4 : 3 + (Number(String(label).replace("OT", "")) || 1);
}
export function mmss(time) {
  const m = String(time || "0:0").split(":").slice(-2).map(Number);
  return (m[0] || 0) * 60 + (m[1] || 0);
}
export function periodName(hass, label) {
  return label === "OT" || String(label).startsWith("OT") ? t(hass, "ot") : `${t(hass, "period")} ${label}`;
}

export function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function fmtDate(hass, iso, opts) {
  if (!iso) return "";
  return new Date(iso).toLocaleString(lang(hass), opts);
}

export function relative(hass, iso) {
  const ms = new Date(iso).getTime() - Date.now();
  if (Number.isNaN(ms)) return "";
  const rtf = new Intl.RelativeTimeFormat(lang(hass), { numeric: "auto" });
  const m = Math.round(ms / 60000);
  if (Math.abs(m) < 60) return rtf.format(m, "minute");
  const h = Math.round(m / 60);
  if (Math.abs(h) < 48) return rtf.format(h, "hour");
  return rtf.format(Math.round(h / 24), "day");
}

// Find the PWHL entity with the given translation key, next to `config.entity`.
export function findEntity(hass, config, key, check) {
  const reg = hass.entities || {};
  const given = config.entity;
  if (given && reg[given]?.translation_key === key) return given;
  if (given && hass.states[given] && check && check(hass.states[given])) return given;
  const device = given ? reg[given]?.device_id : null;
  for (const [id, e] of Object.entries(reg)) {
    if (e.platform !== "pwhl" || e.translation_key !== key) continue;
    if (!device || e.device_id === device) return id;
  }
  if (check) {
    for (const [id, st] of Object.entries(hass.states)) {
      if (id.startsWith("sensor.") && check(st)) {
        if (!device || reg[id]?.device_id === device) return id;
      }
    }
  }
  return null;
}

export const BASE_CSS = `
  :host { display: block; }
  ha-card { overflow: hidden; }
  .wrap { padding: 12px 16px 16px; }
  .title { display:flex; align-items:center; gap:8px; font-size: 0.95em; font-weight: 600;
           color: var(--secondary-text-color); padding: 12px 16px 0; text-transform: uppercase; letter-spacing: .04em; }
  .title img { height: 20px; }
  .muted { color: var(--secondary-text-color); }
  .center { text-align:center; }
  .empty { padding: 24px 16px; text-align:center; color: var(--secondary-text-color); }
  table { width:100%; border-collapse: collapse; font-size: 0.9em; }
  th { text-align:right; color: var(--secondary-text-color); font-weight: 600; font-size: .78em; padding: 6px 4px;
       border-bottom: 1px solid var(--divider-color); white-space: nowrap; }
  td { text-align:right; padding: 6px 4px; border-bottom: 1px solid var(--divider-color); white-space: nowrap;
       font-variant-numeric: tabular-nums; }
  th:first-child, td:first-child, th.l, td.l { text-align:left; }
  tr:last-child td { border-bottom: none; }
  tr.me td { background: color-mix(in srgb, var(--pwhl-accent, var(--primary-color)) 14%, transparent); }
  th.sort { cursor:pointer; }
  th.active { color: var(--primary-text-color); }
  .logo { height: 22px; width: 22px; object-fit: contain; vertical-align: middle; }
  .name { display:inline-flex; align-items:center; gap:8px; }
  .chip { display:inline-block; min-width: 1.6em; text-align:center; border-radius: 6px; padding: 1px 6px; font-size: .78em;
          font-weight: 700; color: #fff; background: var(--secondary-text-color); }
  .chip.W, .chip.OTW, .chip.SOW { background: var(--success-color, #43a047); }
  .chip.L { background: var(--error-color, #db4437); }
  .chip.OTL, .chip.SOL { background: var(--warning-color, #ffa600); }
  .tabs { display:flex; gap:4px; padding: 8px 12px 0; flex-wrap: wrap; }
  .tab { cursor:pointer; padding: 4px 12px; border-radius: 16px; font-size:.85em; color: var(--secondary-text-color);
         border: 1px solid var(--divider-color); background: none; }
  .tab.on { color: var(--text-primary-color, #fff); background: var(--pwhl-accent, var(--primary-color)); border-color: transparent; }
  .scroll { overflow-x:auto; }
  a { color: var(--primary-color); }
`;

export class PwhlCard extends HTMLElement {
  // Subclasses set: static key (translation_key of the entity to read).
  static key = "game";
  static check = null;

  setConfig(config) {
    this._config = { ...(this.constructor.defaults || {}), ...config };
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
    this._lastSig = null;
    if (this._hass) this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  // Masonry views place a card in the shortest column, using this size (1 = 50 px).
  // Before the first render there is nothing to measure, so use the class estimate.
  getCardSize() {
    const height = this.offsetHeight || 0;
    if (height > 0) return Math.max(2, Math.ceil(height / 50));
    return this.constructor.sizeHint ?? 6;
  }

  // Sections views: full width, height follows the content.
  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  connectedCallback() {
    if (this.constructor.tick) {
      this._timer = setInterval(() => { this._lastSig = null; this._update(); }, this.constructor.tick);
    }
  }
  disconnectedCallback() { clearInterval(this._timer); }

  _entityId() {
    return findEntity(this._hass, this._config, this.constructor.key, this.constructor.check);
  }

  _update() {
    if (!this._hass || !this._config) return;
    const id = this._entityId();
    const st = id ? this._hass.states[id] : null;
    const sig = st ? st : id;
    if (sig === this._lastSig && lang(this._hass) === this._lang && !this._dirty) return;
    this._lastSig = sig;
    this._lang = lang(this._hass);
    this._dirty = false;
    this._entity = id;
    this._st = st;
    let body;
    try {
      body = st ? this.render(st, this._hass) : `<div class="empty">${esc(t(this._hass, "missing_entity"))}</div>`;
    } catch (err) {
      console.error(`[pwhl] ${this.localName} failed to render ${id}`, err);
      body = `<div class="empty">${esc(this.localName)}: ${esc(err?.message || err)}<br><small>${esc(id || "")}</small></div>`;
    }
    const html = `<style>${BASE_CSS}${this.constructor.css || ""}</style><ha-card>${this._header(st)}${body}</ha-card>`;
    // Nothing visible changed (for example only "last_update"): leave the DOM alone.
    if (html === this._html) return;
    this._html = html;

    // Keep the images that are already loaded instead of recreating them, which
    // makes them flash on every refresh.
    const kept = new Map();
    for (const img of this.shadowRoot.querySelectorAll("img")) {
      const src = img.getAttribute("src");
      if (!kept.has(src)) kept.set(src, []);
      kept.get(src).push(img);
    }
    this.shadowRoot.innerHTML = html;
    for (const fresh of this.shadowRoot.querySelectorAll("img")) {
      const old = kept.get(fresh.getAttribute("src"))?.shift();
      if (!old) continue;
      old.className = fresh.className;
      old.style.cssText = fresh.style.cssText;
      old.alt = fresh.alt;
      fresh.replaceWith(old);
    }
    this._bind();
  }

  _header(st) {
    const c = this._config;
    if (!c.card_title && !c.title) return "";
    return `<div class="title">${esc(c.card_title || c.title)}</div>`;
  }

  _bind() {
    this.shadowRoot.querySelectorAll("[data-tab]").forEach((el) =>
      el.addEventListener("click", () => { this._tab = el.dataset.tab; this._dirty = true; this._update(); }));
    this.shadowRoot.querySelectorAll("[data-sort]").forEach((el) =>
      el.addEventListener("click", () => { this._sort = el.dataset.sort; this._dirty = true; this._update(); }));
    this.shadowRoot.querySelectorAll("img").forEach((img) =>
      img.addEventListener("error", () => { img.style.visibility = "hidden"; }, { once: true }));
    this.shadowRoot.querySelectorAll("[data-url]").forEach((el) =>
      el.addEventListener("click", () => this._open(el.dataset.url)));
  }

  _open(url) {
    if (!url) return;
    if (url === "more-info") {
      this.dispatchEvent(new CustomEvent("hass-more-info", { bubbles: true, composed: true, detail: { entityId: this._entity } }));
    } else {
      window.open(url, "_blank", "noopener");
    }
  }

  accent(st) { return st?.attributes?.team_colors?.[0] || "var(--primary-color)"; }
}

export function define(name, cls, meta) {
  if (!customElements.get(name)) customElements.define(name, cls);
  window.customCards = window.customCards || [];
  if (!window.customCards.some((c) => c.type === name)) {
    window.customCards.push({ type: name, name: meta.name, description: meta.description, preview: false });
  }
}

export function chip(hass, result) {
  if (!result) return "";
  return `<span class="chip ${esc(result)}">${esc(t(hass, "wl_" + result))}</span>`;
}

export function age(birthdate) {
  if (!birthdate) return "";
  const b = new Date(birthdate);
  if (Number.isNaN(b.getTime())) return "";
  return Math.floor((Date.now() - b.getTime()) / 31557600000);
}
