import { PwhlCard, define, t, esc, fmtDate, relative, chip, periodOrder, mmss, periodName, penaltyText } from "../lib/base.js";

const STATES = ["pre", "in", "post", "not_found"];

export function sideOf(a, p) {
  return {
    id: a[`${p}_id`], name: a[`${p}_name`], abbr: a[`${p}_abbr`], city: a[`${p}_city`],
    nickname: a[`${p}_nickname`], logo: a[`${p}_logo`], colors: a[`${p}_colors`] || [],
    homeaway: a[`${p}_homeaway`], score: a[`${p}_score`], record: a[`${p}_record`],
    rank: a[`${p}_rank`], points: a[`${p}_points`], streak: a[`${p}_streak`],
    gp: a[`${p}_games_played`], shots: a[`${p}_shots`], sbp: a[`${p}_shots_by_period`] || [],
    gbp: a[`${p}_goals_by_period`] || [], ppg: a[`${p}_pp_goals`], ppo: a[`${p}_pp_opportunities`],
    pim: a[`${p}_pim`], hits: a[`${p}_hits`], fow: a[`${p}_faceoff_wins`], foa: a[`${p}_faceoff_attempts`],
    winner: p === "team" ? a.team_winner : a.opponent_winner,
  };
}

function bar(hass, label, l, r, cl, cr, fmt = (v) => v) {
  const lv = Number(l) || 0, rv = Number(r) || 0, tot = lv + rv;
  const lp = tot ? (lv / tot) * 100 : 50;
  return `<div class="brow"><span class="bv">${esc(fmt(l))}</span><div class="bmid"><div class="blabel">${esc(label)}</div>
    <div class="bbar"><i style="width:${lp}%;background:${cl}"></i><i style="width:${100 - lp}%;background:${cr}"></i></div></div>
    <span class="bv">${esc(fmt(r))}</span></div>`;
}

// Most recent goal or penalty, written in the interface language.
function lastPlay(a, hass) {
  const events = [...(a.goals || []).map((e) => ["goal", e]), ...(a.penalties || []).map((e) => ["penalty", e])];
  if (!events.length) return null;
  events.sort((x, y) => periodOrder(x[1].period) - periodOrder(y[1].period) || mmss(x[1].time) - mmss(y[1].time));
  const [kind, e] = events[events.length - 1];
  return { kind, text: `${t(hass, kind)} · ${kind === "goal" ? e.scorer : e.player} (${periodName(hass, e.period)}, ${e.time})` };
}

class PwhlGameCard extends PwhlCard {
  static key = "game";
  static tick = 30000;
  static check = (st) => STATES.includes(st.state) && st.attributes.team_abbr !== undefined;
  static defaults = {
    show_title: true, show_rank: true, show_record: true, outline: false, outline_color: "white",
    show_period_table: true, show_stats: true, show_goals: true, show_penalties: false,
    show_stars: true, show_form: true, show_series: true, show_details: true,
    background: "logo",
  };

  static css = `
    ha-card { container-type: inline-size; }
    .board { position: relative; overflow: hidden; display:grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items:center; gap: 8px; padding: 12px 12px 4px; }
    /* Each logo fits entirely inside its half of the scoreboard, centred behind its team. */
    .bg { position: absolute; top: 50%; height: 92%; width: auto; max-width: 46%; object-fit: contain; transform: translate(-50%, -50%);
          opacity: var(--pwhl-bg-opacity, .08); z-index: 0; pointer-events: none; }
    .bg-l { left: 25%; }
    .bg-r { left: 75%; }
    .board > .side, .board > .mid { position: relative; z-index: 1; }
    .side { text-align:center; min-width:0; }
    .side img.big { height: clamp(52px, 19cqi, 120px); width: clamp(52px, 19cqi, 120px); object-fit: contain; }
    .side .abbr { font-size: clamp(1.1em, 5cqi, 1.6em); font-weight: 700; margin-top: 4px; }
    .side .nm { font-size: .8em; color: var(--secondary-text-color); line-height: 1.2; }
    .side .rec { font-size: .85em; color: var(--secondary-text-color); }
    .mid { text-align:center; min-width: clamp(84px, 24cqi, 160px); }
    .score { font-size: clamp(1.9em, 9cqi, 3.4em); font-weight: 700; line-height: 1; font-variant-numeric: tabular-nums; }
    .score .dim { opacity:.45; }
    .score .sep { opacity:.5; padding: 0 .2em; font-weight: 400; }
    .big-state { font-size: 1.1em; font-weight: 700; }
    .live { color: var(--error-color, #db4437); animation: pulse 1.6s infinite; }
    @keyframes pulse { 50% { opacity:.45; } }
    .sub { font-size:.85em; color: var(--secondary-text-color); margin-top: 4px; }
    .sub.live { color: var(--warning-color, #ffa600); font-weight: 600; }
    .hr { height:1px; background: var(--divider-color); margin: 10px 0; }
    .info { display:flex; flex-wrap:wrap; gap: 4px 16px; justify-content:center; font-size:.85em; color: var(--secondary-text-color); padding: 0 12px; }
    .info b { color: var(--primary-text-color); font-weight:600; }
    .sec { padding: 0 16px; }
    .sec h4 { margin: 12px 0 6px; font-size:.78em; text-transform: uppercase; letter-spacing:.05em; color: var(--secondary-text-color); font-weight:600; }
    .brow { display:grid; grid-template-columns: 52px 1fr 52px; align-items:center; gap: 8px; margin: 6px 0; }
    .brow .bv { font-weight:600; font-variant-numeric: tabular-nums; }
    .brow .bv:last-child { text-align:right; }
    .blabel { text-align:center; font-size:.75em; color: var(--secondary-text-color); }
    .bbar { display:flex; height:5px; border-radius:3px; overflow:hidden; gap:2px; }
    .bbar i { display:block; }
    .goal { display:grid; grid-template-columns: 54px 1fr auto; gap: 8px; align-items:start; padding: 6px 0; border-left: 3px solid var(--c); padding-left: 8px; margin-bottom: 4px; }
    .goal.pen { grid-template-columns: 54px 26px 1fr auto; align-items: center; }
    .goal .when { font-size:.8em; color: var(--secondary-text-color); line-height:1.2; }
    .goal .who { font-weight:600; }
    .goal .ast { font-size:.8em; color: var(--secondary-text-color); }
    .goal .sc { font-weight:700; font-variant-numeric: tabular-nums; }
    .tag { font-size:.68em; font-weight:700; padding: 0 5px; border-radius:4px; background: var(--secondary-text-color); color:#fff; margin-left:4px; vertical-align: middle; }
    .stars { display:flex; justify-content:space-around; gap: 8px; text-align:center; }
    .stars div { font-size:.85em; }
    .stars .star { color: var(--warning-color, #ffa600); font-size: 1.1em; }
    .form { display:flex; gap: 4px; justify-content:center; align-items:center; }
    .lastplay { text-align:center; font-size:.85em; padding: 6px 12px 0; }
    .tick { cursor: pointer; }
    @container (max-width: 360px) {
      .side .nm { display: none; }
      .side .rec { font-size: .72em; line-height: 1.25; }
      .board { gap: 4px; padding-left: 6px; padding-right: 6px; }
      .big-state { font-size: 1em; }
    }
    @container (max-width: 300px) {
      .side .rec:last-child { display: none; }
      .info { font-size: .78em; }
    }
    .footer { padding-bottom: 12px; }
  `;

  _header() { return ""; }

  render(st, hass) {
    const a = st.attributes;
    const c = this._config;
    const state = st.state;
    if (state === "not_found") {
      return `<div class="empty">${esc(t(hass, "no_game"))}</div>`;
    }
    let L = sideOf(a, "team"), R = sideOf(a, "opponent");
    if (c.home_side === "left" || c.home_side === "right") {
      const home = L.homeaway === "home" ? L : R, away = home === L ? R : L;
      [L, R] = c.home_side === "left" ? [home, away] : [away, home];
    }
    const teamIsLeft = L.id === a.team_id;
    const cl = c.colors?.[teamIsLeft ? 0 : 1] || L.colors[0] || "var(--primary-color)";
    const cr = c.colors?.[teamIsLeft ? 1 : 0] || R.colors[0] || "var(--primary-color)";
    this.style.setProperty("--pwhl-accent", cl);
    const outline = c.outline ? `filter: drop-shadow(0 0 1px ${c.outline_color}) drop-shadow(0 0 1px ${c.outline_color});` : "";

    const head = this._head(a, hass, state);
    const sideHtml = (S, key, url) => `
      <div class="side ${url ? "tick" : ""}" ${url ? `data-url="${esc(url)}"` : ""}>
        <img class="big" style="${outline}" src="${esc(S.logo)}" alt="">
        <div class="abbr">${esc(S.abbr)}</div>
        <div class="nm">${esc(S.name)}</div>
        ${c.show_record && S.record ? `<div class="rec">${esc(S.record)}${S.points != null ? ` · ${esc(S.points)} ${esc(t(hass, "pts"))}` : ""}</div>` : ""}
        ${c.show_rank && S.rank ? `<div class="rec">${esc(t(hass, "rank"))} #${esc(S.rank)}${S.streak ? ` · ${esc(S.streak)}` : ""}</div>` : ""}
      </div>`;
    // Background of the scoreboard: the two logos, large and faint (like Team Tracker),
    // team colours as a gradient, or nothing.
    const bg = c.background === "color"
      ? `background:linear-gradient(90deg, color-mix(in srgb, ${cl} 22%, transparent), transparent 38%, transparent 62%, color-mix(in srgb, ${cr} 22%, transparent));`
      : "";
    const bgLogos = c.background === "color" || c.background === "none" ? ""
      : `<img class="bg bg-l" src="${esc(L.logo)}" alt=""><img class="bg bg-r" src="${esc(R.logo)}" alt="">`;
    // Dark logos are hard to see on a dark theme, so the default is a little stronger there.
    const bgOpacity = c.background_opacity != null && Number.isFinite(Number(c.background_opacity))
      ? Number(c.background_opacity) : hass.themes?.darkMode ? 0.1 : 0.08;
    const board = `<div class="board" style="${bg}--pwhl-bg-opacity:${bgOpacity}">
      ${bgLogos}
      ${sideHtml(L, "l", teamIsLeft ? c.team_url : c.opponent_url)}
      <div class="mid">${this._mid(a, hass, state, L, R)}</div>
      ${sideHtml(R, "r", teamIsLeft ? c.opponent_url : c.team_url)}
    </div>`;

    let body = "";
    const info = [];
    if (a.venue) info.push(`<span>${esc(t(hass, "venue"))}: <b>${esc(a.venue)}${a.location ? `, ${esc(a.location)}` : ""}</b></span>`);
    if (a.tv_network) info.push(`<span>${esc(t(hass, "tv"))}: <b>${esc(a.tv_network)}</b></span>`);
    if (a.attendance) info.push(`<span>${esc(t(hass, "attendance"))}: <b>${esc(a.attendance.toLocaleString?.(this._lang) ?? a.attendance)}</b></span>`);
    if (state === "pre" && a.tickets_url) info.push(`<a href="${esc(a.tickets_url)}" target="_blank" rel="noopener">${esc(t(hass, "ticket"))}</a>`);
    if (info.length) body += `<div class="info">${info.join("")}</div>`;
    if (a.notes) body += `<div class="info"><span>${esc(a.notes)}</span></div>`;

    // The last play is only worth a line of its own when no section below lists it.
    const last = state === "in" ? lastPlay(a, hass) : null;
    if (last) {
      const listed = c.show_details && (last.kind === "goal" ? c.show_goals : c.show_penalties);
      if (!listed) body += `<div class="lastplay">${esc(last.text)}</div>`;
    }

    if (c.show_details) {
      if (state === "pre") body += this._pre(a, hass, L, R, cl, cr);
      else body += this._played(a, hass, state, L, R, cl, cr);
    }
    return `${head}${board}${body}<div class="footer"></div>`;
  }

  _head(a, hass) {
    const c = this._config;
    // show_league: false is the former name of show_title: false
    if (c.show_title === false || c.show_league === false) return "";
    const label = c.card_title || `${t(hass, "game_type")} - ${a.team_name}`;
    return `<div class="title"><img src="${esc(a.team_logo)}" alt="">${esc(label)}</div>`;
  }

  _mid(a, hass, state, L, R) {
    if (state === "pre") {
      const d = a.date;
      const day = fmtDate(hass, d, { weekday: "short", month: "short", day: "numeric" });
      const time = fmtDate(hass, d, { hour: "numeric", minute: "2-digit" });
      return `<div class="big-state">${esc(time)}</div><div class="sub">${esc(day)}</div>
        ${new Date(d).getTime() > Date.now()
          ? `<div class="sub">${esc(relative(hass, d))}</div>`
          : `<div class="sub live">${esc(t(hass, Date.now() - new Date(d).getTime() > 15 * 60000 ? "waiting_puck_drop" : "starting_soon"))}</div>`}
        <div class="sub">${esc(L.homeaway === "home" ? t(hass, "vs") : t(hass, "at"))}</div>`;
    }
    const win = (S) => (state === "post" && !S.winner ? "dim" : "");
    const score = `<div class="score"><span class="${win(L)}">${esc(L.score)}</span><span class="sep">–</span><span class="${win(R)}">${esc(R.score)}</span></div>`;
    if (state === "in") {
      const per = a.period_label ? (a.period_label === "OT" || a.period_label.startsWith("OT") ? a.period_label : `${t(hass, "period")} ${a.period_label}`) : "";
      return `${score}<div class="big-state live" style="margin-top:6px">${esc(per)}${a.clock ? ` · ${esc(a.clock)}` : ""}</div>
        ${L.shots != null ? `<div class="sub">${esc(t(hass, "shots"))} ${esc(L.shots)}–${esc(R.shots)}</div>` : ""}`;
    }
    const fin = a.unofficial ? t(hass, "final_unofficial") : a.shootout ? t(hass, "final_so") : a.overtime ? t(hass, "final_ot") : t(hass, "final");
    return `${score}<div class="big-state" style="margin-top:6px">${esc(fin)}</div>
      <div class="sub">${esc(fmtDate(hass, a.date, { month: "short", day: "numeric" }))}</div>`;
  }

  _pre(a, hass, L, R, cl, cr) {
    const c = this._config;
    let h = "";
    if (c.show_series && a.series_summary) {
      const rows = (a.season_series || []).map((g) => `<div class="form">${chip(hass, g.result)}<span class="sub" style="margin:0">${esc(g.team_score)}–${esc(g.opponent_score)} · ${esc(fmtDate(hass, g.date, { month: "short", day: "numeric" }))}</span></div>`).join("");
      h += `<div class="sec"><h4>${esc(t(hass, "series"))} · ${esc(a.series_summary)}</h4>${rows}</div>`;
    }
    if (c.show_form && (a.last_five || []).length) {
      h += `<div class="sec"><h4>${esc(a.team_abbr)} · ${esc(t(hass, "form"))}</h4><div class="form">${a.last_five.map((g) => `<span title="${esc(g.opponent)} ${esc(g.team_score)}-${esc(g.opponent_score)}">${chip(hass, g.result)}</span>`).join("")}</div></div>`;
    }
    return h;
  }

  _played(a, hass, state, L, R, cl, cr) {
    const c = this._config;
    let h = "";
    const periods = a.periods || [];
    if (c.show_period_table && periods.length && L.gbp.length) {
      const th = periods.map((p) => `<th>${esc(p === "OT" || p.startsWith("OT") ? t(hass, "ot") : p)}</th>`).join("");
      const who = (S) => `<td class="l"><span class="name"><img class="logo" src="${esc(S.logo)}" alt="">${esc(S.abbr)}</span></td>`;
      const head = (label) => `<tr><th class="l">${esc(label)}</th>${th}<th>${esc(t(hass, "total"))}</th></tr>`;
      const goals = (S) => `<tr>${who(S)}${S.gbp.map((g) => `<td>${esc(g)}</td>`).join("")}<td><b>${esc(S.score)}</b></td></tr>`;
      const shots = (S) => `<tr>${who(S)}${S.sbp.map((g) => `<td>${esc(g)}</td>`).join("")}<td><b>${esc(S.shots)}</b></td></tr>`;
      h += `<div class="sec"><h4>${esc(t(hass, "periods"))}</h4><table>${head(t(hass, "goals"))}${goals(L)}${goals(R)}${head(t(hass, "shots"))}${shots(L)}${shots(R)}</table></div>`;
    }
    if (c.show_stats && L.shots != null) {
      const pct = (S) => (S.foa ? Math.round((S.fow / S.foa) * 100) : 0);
      h += `<div class="sec"><h4>${esc(t(hass, "stats"))}</h4>
        ${bar(hass, t(hass, "shots"), L.shots, R.shots, cl, cr)}
        ${bar(hass, t(hass, "pp"), `${L.ppg}/${L.ppo}`, `${R.ppg}/${R.ppo}`, cl, cr)}
        ${bar(hass, t(hass, "pim"), L.pim, R.pim, cl, cr)}
        ${bar(hass, t(hass, "hits"), L.hits, R.hits, cl, cr)}
        ${bar(hass, t(hass, "faceoffs"), pct(L), pct(R), cl, cr, (v) => `${v}%`)}
      </div>`;
    }
    if (c.show_goals && (a.goals || []).length) h += `<div class="sec"><h4>${esc(t(hass, "goals"))}</h4>${a.goals.map((g) => this._goal(a, hass, g, cl, cr, L)).join("")}</div>`;
    if (c.show_penalties && (a.penalties || []).length) {
      const logoOf = { team: sideOf(a, "team").logo, opponent: sideOf(a, "opponent").logo };
      h += `<div class="sec"><h4>${esc(t(hass, "penalties"))}</h4>${a.penalties.map((p) => `
        <div class="goal pen" style="--c:${(p.side === "team") === (L.id === a.team_id) ? cl : cr}">
          <div class="when">${esc(p.period)}<br>${esc(p.time)}</div>
          <img class="logo" src="${esc(logoOf[p.side])}" alt="">
          <div><div class="who">${esc(p.player || "")}${p.number ? ` #${esc(p.number)}` : ""}</div>
          <div class="ast">${esc(penaltyText(hass, p.description))}${p.served_by ? ` (${esc(t(hass, "served_by"))} ${esc(p.served_by)})` : ""}</div></div>
          <div class="sc">${esc(p.minutes)}'</div></div>`).join("")}</div>`;
    }
    if (c.show_stars && state === "post" && (a.three_stars || []).length) {
      h += `<div class="sec"><h4>${esc(t(hass, "stars"))}</h4><div class="stars">${a.three_stars.map((s) => `<div><span class="star">${"★".repeat(4 - s.star)}</span><br><b>${esc(s.name)}</b><br><span class="muted">${esc(s.side === "team" ? a.team_abbr : a.opponent_abbr)} #${esc(s.number)}</span></div>`).join("")}</div></div>`;
    }
    return h;
  }

  _goal(a, hass, g, cl, cr, L) {
    const mine = g.side === "team";
    const color = mine === (L.id === a.team_id) ? cl : cr;
    const tags = [g.power_play && t(hass, "power_play"), g.short_handed && t(hass, "short_handed"), g.empty_net && t(hass, "empty_net"), g.game_winning && t(hass, "game_winning"), g.penalty_shot && t(hass, "penalty_shot")].filter(Boolean);
    const ast = g.assists?.length ? g.assists.map((x) => esc(x.name)).join(", ") : t(hass, "unassisted");
    const score = L.id === a.team_id ? `${g.team_score}–${g.opponent_score}` : `${g.opponent_score}–${g.team_score}`;
    const logo = g.side === "team" ? a.team_logo : a.opponent_logo;
    return `<div class="goal pen" style="--c:${color}"><div class="when">${esc(g.period === "OT" || g.period.startsWith("OT") ? t(hass, "ot") : g.period)}<br>${esc(g.time)}</div>
      <img class="logo" src="${esc(logo)}" alt="">
      <div><div class="who">${esc(g.scorer)}${g.number ? ` #${esc(g.number)}` : ""}${tags.map((x) => `<span class="tag">${esc(x)}</span>`).join("")}</div><div class="ast">${ast}</div></div>
      <div class="sc">${esc(score)}</div></div>`;
  }

  static sizeHint = 18;
  static getStubConfig() { return {}; }
}

define("pwhl-game-card", PwhlGameCard, { name: "PWHL game", description: "Scoreboard for the current, last or next game of a PWHL team" });
