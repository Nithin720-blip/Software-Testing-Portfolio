const content = document.querySelector("#content");
const tournamentSelect = document.querySelector("#tournament-select");
const account = document.querySelector("#account");
const notice = document.querySelector("#notice");
const dialog = document.querySelector("#editor");
const editor = document.querySelector("#editor-form");
const editorError = document.querySelector("#editor-error");
const active = new Set(["INNINGS_1", "INNINGS_2"]);
const finished = new Set(["COMPLETED", "TIED", "ABANDONED"]);
const statuses = {
    SCHEDULED: "Scheduled", LINEUP_SUBMITTED: "Lineups ready", TOSS_DONE: "Toss recorded",
    INNINGS_1: "First innings", INNINGS_BREAK: "Innings break", INNINGS_2: "Second innings",
    COMPLETED: "Completed", TIED: "Tied", ABANDONED: "Abandoned",
};
const pages = { overview: "Overview", matches: "Matches", teams: "Teams", standings: "Standings" };
const roles = { BATSMAN: "Batter", BOWLER: "Bowler", ALL_ROUNDER: "All-rounder", WICKET_KEEPER: "Wicketkeeper" };
const dismissals = { BOWLED: "Bowled", CAUGHT: "Caught", LBW: "LBW", RUN_OUT: "Run out", STUMPED: "Stumped", HIT_WICKET: "Hit wicket" };
const tokenKey = "pitchside-session";
let token = sessionStorage.getItem(tokenKey);
let user = null;
let tournaments = [], teams = [], matches = [];
let tournamentId = "", revision = 0;
let edit = null, editorBusy = false, matchBusy = false;
let scoreDraft = {};

function esc(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
    })[char]);
}
function notify(message, error = false) {
    notice.textContent = message;
    notice.dataset.error = String(error);
    notice.hidden = !message;
}
function accountView() {
    account.innerHTML = user
        ? `<span class="meta"><strong>${esc(user.username)}</strong> · ${esc(user.role.toLowerCase())}</span>${button("logout", "Sign out")}`
        : button("login", "Sign in", true);
}
function endSession() {
    token = null;
    user = null;
    scoreDraft = {};
    sessionStorage.removeItem(tokenKey);
    accountView();
}
const admin = () => user?.role === "ADMIN";
const official = () => admin() || user?.role === "SCORER";

async function api(path, { method = "GET", body, authorized = method !== "GET" } = {}) {
    const headers = {};
    if (authorized && token) headers.Authorization = `Bearer ${token}`;
    if (body !== undefined) headers["Content-Type"] = "application/json";
    const response = await fetch(`/api${path}`, { method, headers, body: JSON.stringify(body) });
    if (response.ok) return response.json();
    const payload = await response.json().catch(() => null);
    if (response.status === 401 && headers.Authorization === `Bearer ${token}` && token) {
        endSession();
        notify("Your session expired. Sign in again.", true);
        void render();
    }
    const detail = payload?.detail;
    throw new Error((Array.isArray(detail) ? detail.map(item => item.msg).join("\n") : detail) || `Request failed (HTTP ${response.status}).`);
}
const post = (path, body, authorized = true) => api(path, { method: "POST", body, authorized });
const findTeam = id => teams.find(team => team.id === id);
const teamName = id => findTeam(id)?.name || `Team ${id}`;
const teamCode = id => findTeam(id)?.short_code || `#${id}`;
const tournamentName = id => tournaments.find(item => item.id === id)?.name || `Tournament ${id}`;
const inTournament = item => !tournamentId || String(item.tournament_id) === tournamentId;
const newest = items => [...items].sort((a, b) => b.scheduled_at.localeCompare(a.scheduled_at));
const dateTime = new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" });
function formatDate(value) { return dateTime.format(new Date(value)); }

function route() {
    const [page, id] = location.hash.slice(1).split("/");
    return { page: Object.hasOwn(pages, page) ? page : "overview", id: /^\d+$/.test(id) ? Number(id) : null };
}
const opt = (value, label, selected) =>
    `<option value="${esc(value)}"${String(value) === String(selected) ? " selected" : ""}>${esc(label)}</option>`;
const options = (values, selected) => Object.entries(values).map(([key, label]) => opt(key, label, selected)).join("");
const select = (name, label, choices, required = true) =>
    `<label class="field">${label}<select name="${name}" aria-label="${label}"${required ? " required" : ""}>${choices}</select></label>`;
const input = (name, label, type = "text", attrs = "") =>
    `<label class="field">${label}<input name="${name}" type="${type}" ${attrs} required></label>`;
const button = (action, label, primary = false, id = "") =>
    `<button type="button" class="button${primary ? " button-primary" : ""}" data-action="${action}" data-id="${id}">${label}</button>`;
const link = (path, label) => `<a class="button" href="#${path}">${label}</a>`;
const badge = code => `<span class="status" data-live="${active.has(code)}">${esc(statuses[code] || code)}</span>`;
const empty = (title, detail, next = "") => `<div class="empty"><h3>${title}</h3><p>${detail}</p>${next}</div>`;
const heading = (title, detail, next = "") =>
    `<div class="page-heading"><div><h1>${title}</h1><p>${detail}</p></div>${next}</div>`;
const standings = id => api(`/tournaments/${id}/standings`);
const selectableTournaments = () => tournaments.filter(item => item.name !== "Postman T20 Championship 2026");
function eligibleTournaments() {
    return selectableTournaments().filter(item => teams.filter(team => team.tournament_id === item.id).length >= 2);
}
async function refreshData() {
    [tournaments, teams, matches] = await Promise.all([api("/tournaments"), api("/teams"), api("/matches")]);
    const choices = selectableTournaments();
    if (!choices.some(item => String(item.id) === tournamentId)) tournamentId = "";
    tournamentSelect.innerHTML = opt("", "All tournaments", tournamentId) +
        choices.map(item => opt(item.id, item.name, tournamentId)).join("");
    tournamentSelect.disabled = !choices.length;
}
function scheduleAction() {
    if (!admin()) return "";
    if (eligibleTournaments().some(item => !tournamentId || String(item.id) === tournamentId)) {
        return button("schedule", "Schedule match", true);
    }
    return selectableTournaments().length ? link("teams", "Manage teams") : button("tournament", "Create tournament", true);
}
function fixtures(items, next = "") {
    if (!items.length) return empty("No matches scheduled", "Scheduled matches and results will appear here.", next);
    return `<ul class="list">${items.map(match => `
        <li class="list-row"><div>
            <div class="fixture-teams"><span class="team-token">${esc(teamCode(match.team_a_id))}</span>
                <span class="meta">vs</span><span class="team-token alt">${esc(teamCode(match.team_b_id))}</span></div>
            <p class="meta">${esc(match.venue)} · ${esc(formatDate(match.scheduled_at))}</p>
            ${match.result_description ? `<p class="meta">${esc(match.result_description)}</p>` : ""}
        </div><div class="row-actions">${badge(match.status)}
            <a class="button" aria-label="Open ${esc(teamName(match.team_a_id))} vs ${esc(teamName(match.team_b_id))}"
                href="#matches/${match.id}">Open <span aria-hidden="true">→</span></a>
        </div></li>`).join("")}</ul>`;
}
function table(headers, rows) {
    return `<div class="table-wrap"><table><thead><tr>${headers.map(label => `<th scope="col">${label}</th>`).join("")}</tr></thead>
        <tbody>${rows.map(row => `<tr>${row.map(value => `<td>${esc(value)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}
function standingsTable(result, short = false) {
    if (!result.standings.length) return empty("No teams in the table", "Add teams to populate the standings.");
    const entries = short ? result.standings.slice(0, 5) : result.standings;
    return table(short ? ["Team", "P", "Pts", "NRR"] : ["Team", "Played", "Won", "Lost", "Tied", "NR", "Points", "NRR"],
        entries.map(team => [
            `${team.rank}. ${short ? team.short_code : team.team_name}`, team.played,
            ...(short ? [] : [team.won, team.lost, team.tied, team.no_result]), team.points, team.net_run_rate.toFixed(3),
        ]));
}
async function overview() {
    const relevant = matches.filter(inTournament);
    const tournament = tournaments.find(item => String(item.id) === tournamentId) || tournaments.at(-1);
    const result = tournament ? await standings(tournament.id) : null;
    const metrics = [
        ["Tournaments", tournamentId ? 1 : tournaments.length], ["Teams", teams.filter(inTournament).length],
        ["In progress", relevant.filter(match => active.has(match.status) || match.status === "INNINGS_BREAK").length],
        ["Results", relevant.filter(match => finished.has(match.status)).length],
    ];
    return document.querySelector("#overview-banner").innerHTML +
        `<div class="metrics">${metrics.map(([label, count]) => `<div class="metric"><span>${label}</span><strong>${count}</strong></div>`).join("")}</div>
         <div class="split">
            <section class="card"><div class="section-title"><h2>Fixtures &amp; results</h2>${link("matches", "All matches")}</div>
                ${fixtures(newest(relevant).slice(0, 5), scheduleAction())}</section>
            <section class="card"><div class="section-title"><h2>Standings</h2>${link("standings", "Full table")}</div>
                ${result ? `<p class="meta">${esc(result.tournament_name)}</p>${standingsTable(result, true)}`
                    : empty("No standings yet", "Standings are shown by tournament.")}</section>
         </div>`;
}
function matchList() {
    return heading("Matches", "Open a fixture to view its scorecard or manage play.", scheduleAction()) +
        `<section class="card">${fixtures(newest(matches.filter(inTournament)))}</section>`;
}
function teamList() {
    const visible = teams.filter(inTournament);
    const controls = admin() ? `<div class="row-actions">${button("tournament", "New tournament")}
        ${selectableTournaments().length ? button("team", "Add team", true) : ""}</div>` : "";
    return heading("Teams", "Browse tournament squads and player details.", controls) +
        `<section class="card">${visible.length ? `<ul class="list">${visible.map(team => `
          <li class="list-row"><div><div class="fixture-teams"><span class="team-token">${esc(team.short_code)}</span>${esc(team.name)}</div>
          <p class="meta">${esc(tournamentName(team.tournament_id))} · ${team.squad_count} players</p></div>
          ${link(`teams/${team.id}`, "View squad")}</li>`).join("")}</ul>`
          : empty("No teams yet", "Teams appear after an administrator adds them to a tournament.")}</section>`;
}
async function squad(teamId) {
    const team = findTeam(teamId);
    if (!team) throw new Error("Team not found.");
    const players = await api(`/teams/${teamId}/players`);
    const next = admin() && players.length < 18 ? button("player", "Add player", true, teamId) : "";
    return `<a class="button button-quiet" href="#teams">← Teams</a>` +
        heading(esc(team.name), `${esc(team.home_ground)} · ${players.length} of 18 players`, next) +
        `<section class="card"><h2>Squad</h2>
        ${players.length ? table(["Player", "Jersey", "Age", "Role"], players.map(player => [
            player.name, player.jersey_number, player.age, roles[player.role],
        ])) : empty("No registered players", "A team needs at least 11 registered players to submit a playing XI.")}</section>`;
}
async function standingsPage() {
    const selected = tournaments.filter(item => !tournamentId || String(item.id) === tournamentId);
    const results = await Promise.all(selected.map(item => standings(item.id)));
    return heading("Standings", "Team rankings, points and net run rate by tournament.") +
        (results.map(result => `<section class="card"><h2>${esc(result.tournament_name)}</h2>${standingsTable(result)}</section>`).join("")
            || `<section class="card">${empty("No tournaments yet", "Create a tournament and add teams to see standings.")}</section>`);
}

function inningsCard(innings) {
    const batting = innings.batting_card.map(player => [
        player.player_name, player.runs, player.balls_faced, player.fours, player.sixes, player.strike_rate.toFixed(2),
        player.dismissal_type === "NOT_OUT" ? "Not out" : dismissals[player.dismissal_type] || player.dismissal_type,
    ]);
    const bowling = innings.bowling_card.map(player => [
        player.player_name, player.overs, player.maiden_overs, player.runs_conceded, player.wickets, player.economy_rate.toFixed(2),
    ]);
    return `<article class="card innings-card">
        <div class="innings-summary"><strong>${innings.total_runs}/${innings.wickets}</strong><span>${esc(teamName(innings.batting_team_id))}</span></div>
        <p class="meta">Innings ${innings.innings_number} · ${esc(innings.overs)} overs · ${innings.extras} extras</p>
        ${batting.length ? `<h3>Batting</h3>${table(["Batter", "R", "B", "4s", "6s", "SR", "Dismissal"], batting)}` : ""}
        ${bowling.length ? `<h3>Bowling</h3>${table(["Bowler", "O", "M", "R", "W", "Econ"], bowling)}` : ""}
    </article>`;
}
function playerOptions(players, selected, prompt = "Select player") {
    return opt("", prompt, selected) + players.map(player => opt(player.id, player.name, selected)).join("");
}
function lineupEditor(id, teamId, players, lineup) {
    const captain = lineup.find(player => player.is_captain)?.player_id;
    const keeper = lineup.find(player => player.is_wicket_keeper)?.player_id;
    if (players.length < 11) {
        return `<fieldset class="lineup"><legend>${esc(teamName(teamId))}</legend>
            <p class="meta">Register ${11 - players.length} more players to submit this lineup.</p>
            ${link(`teams/${teamId}`, "View squad")}</fieldset>`;
    }
    return `<form data-form="lineup" data-match="${id}" data-team="${teamId}"><fieldset class="lineup">
        <legend>${esc(teamName(teamId))}</legend>
        <p class="meta" data-lineup-count>${lineup.length} of 11 selected${lineup.length === 11 ? " · submitted" : ""}</p>
        <div class="lineup-options">${players.map(player => `
            <label><input type="checkbox" name="player" value="${player.id}"${lineup.some(entry => entry.player_id === player.id) ? " checked" : ""}>
            ${esc(player.name)}</label>`).join("")}</div>
        <div class="form-grid">${select("captain", "Captain", playerOptions(players, captain))}
        ${select("keeper", "Wicketkeeper", playerOptions(players, keeper))}</div>
        <p class="form-error" role="alert" hidden></p>
        <button class="button button-primary" type="submit">Save playing XI</button>
    </fieldset></form>`;
}
function scoringForm(match, innings, squads, lineup) {
    const nominated = new Set(lineup.map(player => player.player_id));
    const out = new Set(innings.batting_card.filter(player => player.dismissal_type !== "NOT_OUT").map(player => player.player_id));
    const batters = squads[innings.batting_team_id].filter(player => nominated.has(player.id) && !out.has(player.id));
    const bowlers = squads[innings.bowling_team_id].filter(player => nominated.has(player.id));
    const draft = scoreDraft.id === match.id && scoreDraft.innings === innings.innings_number ? scoreDraft : {};
    const types = { regular: "Legal delivery", wide: "Wide", no_ball: "No-ball", bye: "Byes", leg_bye: "Leg byes" };
    const runs = [0, 1, 2, 3, 4, 5, 6];
    return `<h2>Record delivery</h2><p class="meta">Innings ${innings.innings_number} · ${esc(teamName(innings.batting_team_id))} batting</p>
        <form class="scoring-controls" data-form="delivery" data-match="${match.id}" data-innings="${innings.innings_number}" data-balls="${innings.legal_balls_bowled}">
            <div class="form-grid">${select("batsman_id", "Batter", playerOptions(batters, draft.batsman))}
            ${select("bowler_id", "Bowler", playerOptions(bowlers, draft.bowler))}</div>
            <span class="meta">Quick runs off the bat</span>
            <div class="scoring-buttons">${runs.map(run => `
                <button type="submit" class="button${[4, 6].includes(run) ? " boundary" : ""}" name="quick" value="${run}" aria-label="${run === 1 ? "1 run" : run + " runs"}">${run}</button>`).join("")}</div>
            <div class="form-grid">${select("delivery_type", "Delivery type", options(types))}
            ${select("runs", "Runs", runs.map(run => opt(run, run)).join(""))}</div>
            <label class="check-label"><input name="wicket" type="checkbox"> Wicket</label>
            <div class="form-grid" data-dismissal hidden>
                ${select("dismissal_type", "Dismissal", options(dismissals))}
                ${select("dismissed_player_id", "Dismissed batter", playerOptions(batters, "", "Selected batter"), false)}
            </div>
            <p class="form-error" role="alert" hidden></p>
            <button type="submit" class="button button-primary">Record delivery</button>
        </form>`;
}
async function matchDetail(id) {
    const [match, scorecard] = await Promise.all([api(`/matches/${id}`), api(`/matches/${id}/scorecard`)]);
    const teamIds = [match.team_a_id, match.team_b_id];
    const innings = [scorecard.innings_1, scorecard.innings_2].filter(Boolean);
    let controls = "";
    if (official() && (["SCHEDULED", "LINEUP_SUBMITTED"].includes(match.status) || active.has(match.status))) {
        const [lineup, ...squadLists] = await Promise.all([
            api(`/matches/${id}/lineup`), ...teamIds.map(teamId => api(`/teams/${teamId}/players`)),
        ]);
        const squads = Object.fromEntries(teamIds.map((teamId, i) => [teamId, squadLists[i]]));
        if (active.has(match.status) && innings.length) {
            controls = scoringForm(match, innings.at(-1), squads, lineup);
        } else if (!active.has(match.status)) {
            controls = `<h2>Playing XIs</h2><p class="meta">Select 11 players, a captain and a wicketkeeper for each team.</p>
                ${teamIds.map(teamId => lineupEditor(id, teamId, squads[teamId], lineup.filter(player => player.team_id === teamId))).join("")}
                ${match.status === "LINEUP_SUBMITTED" ? button("toss", "Record toss", true, id) : ""}`;
        }
    } else if (official() && ["TOSS_DONE", "INNINGS_BREAK"].includes(match.status)) {
        const second = match.status === "INNINGS_BREAK";
        controls = `<h2>${second ? "Chase setup" : "Innings setup"}</h2>
            <p class="meta">${second ? `Target: ${scorecard.innings_1.total_runs + 1} runs` : `${esc(teamName(match.toss_winner_id))} won the toss and chose to ${esc(match.toss_decision.toLowerCase())}.`}</p>
            <div class="section-gap">${button("start", second ? "Start second innings" : "Start first innings", true, id)}</div>`;
    }
    return `<div class="match-nav"><a class="button button-quiet" href="#matches">← Matches</a>${button("refresh", "Refresh scorecard")}</div>
        <header class="match-header">${badge(match.status)}
            <h1>${esc(teamName(match.team_a_id))} vs ${esc(teamName(match.team_b_id))}</h1>
            <p class="meta">${esc(tournamentName(match.tournament_id))} · ${esc(match.venue)} · ${esc(formatDate(match.scheduled_at))}</p>
            ${scorecard.result ? `<p class="result">${match.winner_team_id ? `${esc(teamName(match.winner_team_id))} · ` : ""}${esc(scorecard.result)}</p>` : ""}
        </header>
        <div class="${controls ? "split" : ""}"><div>
            ${innings.length ? innings.map(inningsCard).join("") : `<section class="card"><h2>Scorecard</h2>${empty("Play has not started", "The scorecard will appear when the first innings begins.")}</section>`}
        </div>${controls ? `<section class="card">${controls}</section>` : ""}</div>`;
}
async function render() {
    const request = ++revision;
    const { page, id } = route();
    document.querySelector("#section-name").textContent = pages[page];
    document.querySelectorAll("[data-page]").forEach(item => {
        if (item.dataset.page === page) item.setAttribute("aria-current", "page");
        else item.removeAttribute("aria-current");
    });
    content.setAttribute("aria-busy", "true");
    try {
        const html = await ({
            overview, matches: () => id ? matchDetail(id) : matchList(),
            teams: () => id ? squad(id) : teamList(), standings: standingsPage,
        })[page]();
        if (request !== revision) return;
        content.innerHTML = html;
        const form = content.querySelector('[data-form="delivery"]');
        if (form) updateDeliveryFields(form);
    } catch (error) {
        if (request !== revision) return;
        content.innerHTML = `<section class="card">${empty("Could not load this view", esc(error.message), button("reload", "Try again"))}</section>`;
    } finally {
        if (request === revision) content.removeAttribute("aria-busy");
    }
}

function openEditor(name, id) {
    const tournamentOptions = items => items.map(item => opt(item.id, item.name, tournamentId)).join("");
    const views = {
        login: () => ["Sign in", input("username_or_email", "Username or email", "text", 'autocomplete="username"') +
            input("password", "Password", "password", 'autocomplete="current-password"'), "Sign in", button("register", "Create account")],
        register: () => ["Create account", input("username", "Username", "text", 'minlength="3" maxlength="50" autocomplete="username"') +
            input("email", "Email", "email", 'autocomplete="email"') + input("password", "Password", "password", 'minlength="8" autocomplete="new-password"') +
            '<p class="meta">Use at least 8 characters with uppercase, lowercase, a number and a symbol.</p>' +
            select("role", "Role", opt("VIEWER", "Viewer") + opt("SCORER", "Scorer")), "Create account", button("login", "Back to sign in")],
        tournament: () => ["New tournament", input("name", "Tournament name", "text", 'minlength="3" maxlength="100"') +
            `<div class="form-grid">${input("start_date", "Start date", "date")}${input("end_date", "End date", "date")}</div>`, "Create tournament"],
        team: () => ["Add team", select("tournament_id", "Tournament", tournamentOptions(selectableTournaments())) +
            input("name", "Team name", "text", 'minlength="3" maxlength="60"') +
            input("short_code", "Three-letter code", "text", 'pattern="[A-Z]{3}" maxlength="3" placeholder="ABC"') +
            input("home_ground", "Home ground", "text", 'minlength="3" maxlength="100"'), "Add team"],
        player: () => ["Add player", input("name", "Player name", "text", 'minlength="2" maxlength="80"') +
            `<div class="form-grid">${input("age", "Age", "number", 'min="15" max="50"')}${input("jersey_number", "Jersey number", "number", 'min="1" max="99"')}</div>` +
            select("role", "Playing role", options(roles)) +
            select("batting_style", "Batting style", opt("RIGHT_HAND", "Right-handed") + opt("LEFT_HAND", "Left-handed")), "Add player"],
        schedule: () => ["Schedule match", select("tournament_id", "Tournament", tournamentOptions(eligibleTournaments())) +
            `<div class="form-grid">${select("team_a_id", "Team A", "")}${select("team_b_id", "Team B", "")}</div>` +
            input("venue", "Venue", "text", 'minlength="3" maxlength="100"') + input("scheduled_at", "Start date and time", "datetime-local"), "Schedule match"],
        toss: () => {
            const match = matches.find(item => item.id === id);
            const sides = [match.team_a_id, match.team_b_id].map(teamId => opt(teamId, teamName(teamId))).join("");
            return ["Record toss", select("toss_winner_id", "Toss winner", sides) +
                select("toss_decision", "Decision", opt("BAT", "Bat") + opt("BOWL", "Bowl")), "Save toss"];
        },
    };
    const [title, fields, label, alternate = ""] = views[name]();
    edit = { name, id };
    document.querySelector("#dialog-title").textContent = title;
    document.querySelector("#editor-fields").innerHTML = fields;
    document.querySelector("#editor-actions").innerHTML = alternate + `<button type="submit" class="button button-primary">${label}</button>`;
    editorError.hidden = true;
    if (name === "schedule") setScheduleTeams();
    if (!dialog.open) dialog.showModal();
    editor.querySelector("input, select")?.focus();
}
function setScheduleTeams() {
    const { tournament_id, team_a_id, team_b_id } = editor.elements;
    const available = teams.filter(team => team.tournament_id === Number(tournament_id.value));
    const [first, second] = [team_a_id.value, team_b_id.value];
    team_a_id.innerHTML = available.map(team => opt(team.id, team.name, first)).join("");
    team_b_id.innerHTML = available.filter(team => String(team.id) !== team_a_id.value)
        .map(team => opt(team.id, team.name, second)).join("");
}
async function refreshView() {
    try {
        await refreshData();
        await render();
    } catch (error) {
        notify(`Could not refresh the match centre. ${error.message}`, true);
    }
}
async function submitEditor(event) {
    event.preventDefault();
    if (!edit || editorBusy) return;
    const { name, id } = edit;
    const data = Object.fromEntries(new FormData(editor));
    const endpoints = { tournament: "/tournaments", team: "/teams", player: `/teams/${id}/players`, schedule: "/matches", toss: `/matches/${id}/toss` };
    const submit = event.submitter || editor.querySelector('button[type="submit"]');
    editorBusy = true;
    submit.disabled = true;
    editorError.hidden = true;
    try {
        if (name === "register") await post("/auth/register", data, false);
        if (name === "login" || name === "register") {
            const result = await post("/auth/login", { username_or_email: data.username_or_email || data.username, password: data.password }, false);
            token = result.access_token;
            user = { username: result.username, role: result.role };
            sessionStorage.setItem(tokenKey, token);
            accountView();
            dialog.close();
            notify(`Signed in as ${user.username}.`);
            await refreshView();
            return;
        }
        for (const key of ["tournament_id", "age", "jersey_number", "team_a_id", "team_b_id", "toss_winner_id"]) {
            if (key in data) data[key] = Number(data[key]);
        }
        const result = await post(endpoints[name], data);
        dialog.close();
        notify({
            tournament: "Tournament created.", team: "Team added.", player: "Player added.",
            schedule: "Match scheduled.", toss: "Toss recorded.",
        }[name]);
        if (name === "tournament") tournamentId = String(result.id);
        if (name === "schedule" || name === "team") tournamentId = String(result.tournament_id);
        try {
            await refreshData();
            if (name === "schedule") location.hash = `matches/${result.id}`;
            else if (name === "team") location.hash = `teams/${result.id}`;
            else await render();
        } catch (error) {
            notify(`Saved, but the match centre could not refresh. ${error.message}`, true);
        }
    } catch (error) {
        editorError.textContent = error.message;
        editorError.hidden = false;
    } finally {
        editorBusy = false;
        submit.disabled = false;
    }
}
function formError(form, message) {
    const error = form.querySelector(".form-error");
    error.textContent = message;
    error.hidden = !message;
}
async function saveLineup(form) {
    const data = new FormData(form);
    const players = data.getAll("player").map(playerId => ({
        player_id: Number(playerId),
        is_captain: playerId === data.get("captain"),
        is_wicket_keeper: playerId === data.get("keeper"),
    }));
    if (players.length !== 11) throw new Error("Select exactly 11 players.");
    if (!players.some(player => player.is_captain) || !players.some(player => player.is_wicket_keeper)) {
        throw new Error("The captain and wicketkeeper must be selected in the playing XI.");
    }
    await post(`/matches/${form.dataset.match}/lineup`, { team_id: Number(form.dataset.team), players });
    notify("Playing XI saved.");
}
function updateDeliveryFields(form) {
    const { delivery_type, wicket, runs, dismissal_type, dismissed_player_id } = form.elements;
    const type = delivery_type.value;
    const bye = ["bye", "leg_bye"].includes(type);
    const selected = runs.value;
    runs.querySelectorAll("option").forEach(item => {
        const value = Number(item.value);
        item.disabled = (type === "wide" && value !== 0) || (bye && (value < 1 || value > 4));
    });
    runs.value = type === "wide" ? "0" : bye && (Number(selected) < 1 || Number(selected) > 4) ? "1" : selected;
    form.querySelector("[data-dismissal]").hidden = !wicket.checked;
    dismissal_type.disabled = !wicket.checked;
    dismissed_player_id.disabled = !wicket.checked;
    form.querySelectorAll("[name=quick]").forEach(item => { item.disabled = type !== "regular" || wicket.checked; });
}
async function recordDelivery(form, submit) {
    const data = new FormData(form);
    const quick = submit?.name === "quick";
    const type = quick ? "regular" : data.get("delivery_type");
    const runs = Number(quick ? submit.value : data.get("runs"));
    const wicket = !quick && data.has("wicket");
    const batsman = Number(data.get("batsman_id"));
    const bowler = Number(data.get("bowler_id"));
    const dismissed = wicket ? Number(data.get("dismissed_player_id") || batsman) : null;
    if (wicket && dismissed !== batsman && data.get("dismissal_type") !== "RUN_OUT") {
        throw new Error("Only a run-out can dismiss a batter other than the one facing the delivery.");
    }
    const id = Number(form.dataset.match);
    const result = await post(`/matches/${id}/score/delivery`, {
        bowler_id: bowler, batsman_id: batsman, runs_off_bat: ["regular", "no_ball"].includes(type) ? runs : 0,
        is_wide: type === "wide", is_no_ball: type === "no_ball",
        byes: type === "bye" ? runs : 0, leg_byes: type === "leg_bye" ? runs : 0,
        is_wicket: wicket, dismissal_type: wicket ? data.get("dismissal_type") : "NOT_OUT", dismissed_player_id: dismissed,
    });
    const overFinished = result.legal_balls > Number(form.dataset.balls) && result.legal_balls % 6 === 0;
    scoreDraft = { id, innings: Number(form.dataset.innings), batsman: dismissed === batsman ? "" : batsman, bowler: overFinished ? "" : bowler };
    notify(`Delivery recorded. ${result.score} from ${result.overs} overs.`);
}

async function submitMatchAction(event) {
    const form = event.target;
    if (!form.dataset.form) return;
    event.preventDefault();
    if (matchBusy || content.getAttribute("aria-busy") === "true") return;
    const submit = event.submitter;
    matchBusy = true;
    if (submit) submit.disabled = true;
    formError(form, "");
    try {
        if (form.dataset.form === "lineup") await saveLineup(form);
        else await recordDelivery(form, submit);
        await refreshView();
    } catch (error) {
        formError(form, error.message);
    } finally {
        matchBusy = false;
        if (submit) submit.disabled = false;
    }
}
async function initialize() {
    if (token) {
        try { user = await api("/auth/me", { authorized: true }); }
        catch { endSession(); }
    }
    accountView();
    try {
        await refreshData();
        await render();
    } catch (error) {
        content.innerHTML = `<section class="card">${empty("Match centre unavailable", esc(error.message), button("reload", "Try again"))}</section>`;
    }
}
editor.addEventListener("submit", submitEditor);
editor.addEventListener("change", event => {
    if (edit?.name === "schedule" && ["tournament_id", "team_a_id"].includes(event.target.name)) setScheduleTeams();
});
dialog.addEventListener("cancel", event => { if (editorBusy) event.preventDefault(); });
content.addEventListener("submit", submitMatchAction);
content.addEventListener("change", event => {
    const form = event.target.form;
    if (form?.dataset.form === "lineup" && event.target.name === "player") {
        form.querySelector("[data-lineup-count]").textContent = `${new FormData(form).getAll("player").length} of 11 selected`;
    }
    if (form?.dataset.form === "delivery") updateDeliveryFields(form);
});
tournamentSelect.addEventListener("change", () => {
    tournamentId = tournamentSelect.value;
    const { page, id } = route();
    if (id) location.hash = page;
    else void render();
});
window.addEventListener("hashchange", () => {
    window.scrollTo(0, 0);
    void render().then(() => content.focus({ preventScroll: true }));
});
document.querySelector(".skip-link").addEventListener("click", event => {
    event.preventDefault();
    content.focus();
});
document.addEventListener("click", async event => {
    const trigger = event.target.closest("button[data-action]");
    if (!trigger || editorBusy) return;
    const { action, id } = trigger.dataset;
    if (action === "close") dialog.close();
    else if (action === "reload") await initialize();
    else if (action === "refresh" || action === "start") {
        if (matchBusy) return;
        matchBusy = true;
        trigger.disabled = true;
        try {
            if (action === "start") {
                await post(`/matches/${Number(id)}/innings/start`);
                notify("Innings started.");
            }
            await refreshView();
        } catch (error) {
            notify(error.message, true);
        } finally {
            matchBusy = false;
            trigger.disabled = false;
        }
    } else if (action === "logout") {
        endSession();
        notify("Signed out.");
        await render();
    } else {
        openEditor(action, Number(id));
    }
});

void initialize();
