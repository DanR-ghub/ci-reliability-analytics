// The browser report. It computes every number from one row per failed run (data.json), so filters and clicks
// can change them. scripts/render_site.mjs runs the same code in Node.js to write the first view of index.html.

const NUMBER = new Intl.NumberFormat("en-US");
const WHOLE = new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 });
const CENTS = new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const DAY = 86400000;
const PAGE = 25;
const POWER_BI = "https://github.com/DanR-ghub/ci-reliability-analytics/raw/main/powerbi/RerunStudy.pbix";

export const escape = (text) =>
  String(text).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const number = (value) => NUMBER.format(value);
const percent = (value, digits = 1) => `${(value * 100).toFixed(digits)}%`;
const usd = (value) => `$${WHOLE.format(value)}`;
const cents = (value) => `$${CENTS.format(value)}`;
const minutes = (value) => `${WHOLE.format(value)} min`;
const duration = (value) =>
  value < 1 ? "under 1 min" : value < 60 ? `${value.toFixed(0)} min` : `${(value / 60).toFixed(1)} h`;
const dash = "–";

// The same 95% interval as the Recovery Interval measure in Power BI.
export function wilson(count, total) {
  const z = 1.959963984540054;
  const rate = count / total;
  const centre = (rate + z ** 2 / (2 * total)) / (1 + z ** 2 / total);
  const half = (z * Math.sqrt((rate * (1 - rate)) / total + z ** 2 / (4 * total ** 2))) / (1 + z ** 2 / total);
  return `${((centre - half) * 100).toFixed(0)}–${((centre + half) * 100).toFixed(0)}%`;
}

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = sorted.length >> 1;
  return sorted.length % 2 ? sorted[middle] : (sorted[middle - 1] + sorted[middle]) / 2;
}

function dates(data) {
  const start = Date.parse(`${data.start}T00:00:00Z`);
  const date = (day) => new Date(start + day * DAY);
  const months = [];
  for (let day = 0; day < data.days; day++) {
    const d = date(day);
    const key = d.toISOString().slice(0, 7);
    if (!months.length || months.at(-1).key !== key) {
      months.push({ key, first: day, last: day, label: d.toLocaleString("en-US", { month: "short", year: "numeric", timeZone: "UTC" }) });
    }
    months.at(-1).last = day;
  }
  const label = (day) => date(day).toLocaleString("en-US", { month: "short", day: "numeric", timeZone: "UTC" });
  return { date, months, label };
}

export const initialState = (data) => ({ project: "", from: 0, to: data.days - 1, focus: "", show: PAGE });

// Sum everything the report shows for each project, within the filters.
export function compute(data, state) {
  const projects = data.projects.map((p, index) => ({
    ...p, index, workflowRuns: 0, failed: 0, rerun: 0, green: 0, times: [], firstRuns: 0, firstGreen: 0,
    secondRuns: 0, secondGreen: 0, people: 0, peopleGreen: 0, bots: 0, botsGreen: 0, reruns: 0, usd: 0,
    pricedSeconds: 0, ownSeconds: 0, greenInCostPeriod: 0, failuresRunAgain: 0, passedLater: 0, jobs: new Map(),
    partialReruns: 0, repeated: new Map(),
  }));
  const keep = (project, day) =>
    (!state.project || data.projects[project].repository === state.project) && day >= state.from && day <= state.to;
  for (const [project, day, runs] of data.dailyRuns) if (keep(project, day)) projects[project].workflowRuns += runs;

  const f = data.failed;
  const kept = new Uint8Array(f.day.length);
  for (let i = 0; i < f.day.length; i++) {
    if (!keep(f.project[i], f.day[i])) continue;
    kept[i] = 1;
    const p = projects[f.project[i]];
    p.failed++;
    if (f.rerun[i]) {
      p.rerun++;
      if (f.recovered[i]) {
        p.green++;
        p.times.push(f.seconds_to_green[i]);
      }
      if (f.started_by[i] === "P") {
        p.people++;
        p.peopleGreen += f.recovered[i];
      } else if (f.started_by[i] === "B") {
        p.bots++;
        p.botsGreen += f.recovered[i];
      }
      if (f.first[i] !== null) {
        p.firstRuns++;
        p.firstGreen += f.first[i];
      }
      if (f.second[i] !== null) {
        p.secondRuns++;
        p.secondGreen += f.second[i];
      }
    }
    if (f.in_cost_period[i]) {
      p.reruns += f.reruns[i];
      p.usd += f.usd[i];
      p.pricedSeconds += f.priced_seconds[i];
      p.ownSeconds += f.own_seconds[i];
      p.greenInCostPeriod += f.recovered[i];
    }
  }
  const c = data.cases;
  for (let i = 0; i < c.run.length; i++) {
    if (!kept[c.run[i]]) continue;
    const p = projects[f.project[c.run[i]]];
    const job = p.jobs.get(c.job[i]) ?? { failed: 0, passed: 0 };
    job.failed++;
    job.passed += c.passed[i];
    p.jobs.set(c.job[i], job);
    p.failuresRunAgain++;
    p.passedLater += c.passed[i];
  }
  // Reruns that kept other jobs, and the jobs that started again in them.
  for (const run of data.partialReruns) if (kept[run]) projects[f.project[run]].partialReruns++;
  const r = data.repeatedJobs;
  for (let i = 0; i < r.partial.length; i++) {
    const run = data.partialReruns[r.partial[i]];
    if (!kept[run]) continue;
    const p = projects[f.project[run]];
    p.repeated.set(r.job[i], (p.repeated.get(r.job[i]) ?? 0) + 1);
  }
  return projects.filter((p) => p.failed > 0).map((p) => derive(data, p));
}

// The rules that hide small groups are the same as in the Power BI report.
function derive(data, p) {
  const share = (part, total) => (total ? part / total : null);
  const enoughSecond = p.secondRuns >= 25 && p.people > p.bots;
  const enoughStarters = p.people >= 10 && p.bots >= 10;
  let top = null;
  for (const [job, counts] of p.jobs) {
    const name = data.jobs[job];
    if (!top || counts.passed > top.passed || (counts.passed === top.passed && name < top.name)) top = { name, ...counts };
  }
  const cost = p.allJobsRead ? p.usd : null;
  return {
    ...p,
    rerunRate: share(p.rerun, p.failed),
    recovery: share(p.green, p.rerun),
    minutesToGreen: p.times.length ? median(p.times) / 60 : null,
    firstSuccess: enoughSecond ? share(p.firstGreen, p.firstRuns) : null,
    secondSuccess: enoughSecond ? share(p.secondGreen, p.secondRuns) : null,
    afterPerson: enoughStarters ? share(p.peopleGreen, p.people) : null,
    afterBot: enoughStarters ? share(p.botsGreen, p.bots) : null,
    cost,
    costPerGreenRun: cost === null ? null : share(cost, p.greenInCostPeriod),
    pricedHours: p.allJobsRead ? p.pricedSeconds / 3600 : null,
    ownHours: p.allJobsRead && p.ownSeconds ? p.ownSeconds / 3600 : null,
    randomShare: share(p.passedLater, p.failuresRunAgain),
    topJob: top,
    // Power BI hides projects with fewer than 100 partial reruns.
    repeatedJobs: p.partialReruns < 100 ? [] : [...p.repeated]
      .map(([job, count]) => ({ name: data.jobs[job], count, share: count / p.partialReruns }))
      .sort((a, b) => b.count - a.count || (a.name < b.name ? -1 : 1)),
  };
}

function tiles(items) {
  return `<dl class="tiles">${items.map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`).join("")}</dl>`;
}

function slug(text) {
  return text.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

// A table in a region that scrolls sideways on small screens. Clicking a project highlights it everywhere.
function table(caption, head, body, { numeric, focus = "", note = "", compact = false } = {}) {
  const key = slug(caption);
  const align = (i) => (numeric.includes(i) ? ' class="num"' : "");
  const cells = head.map((h, i) => `<th scope="col"${align(i)}>${h}</th>`).join("");
  const lines = body.map(({ project, cells: [first, ...rest] }) => {
    const state = !focus ? "" : project === focus ? ' class="on"' : ' class="dim"';
    const label = project
      ? `<button type="button" class="pick" data-project="${escape(project)}" data-key="${key}:${escape(project)}" aria-pressed="${project === focus}">${first}</button>`
      : first;
    return `<tr${state}><th scope="row">${label}</th>${rest.map((cell, i) => `<td${align(i + 1)}>${cell}</td>`).join("")}</tr>`;
  });
  const empty = body.length ? "" : `<p class="empty">No runs match the filters.</p>`;
  return `<h3 class="table-title" id="${key}">${caption}</h3>${note}` +
    `<div class="scroll" role="region" aria-labelledby="${key}" tabindex="0"><table aria-labelledby="${key}"${compact ? ' class="compact"' : ""}>` +
    `<thead><tr>${cells}</tr></thead><tbody>${lines.join("")}</tbody></table></div>${empty}`;
}

// Horizontal bars with the value next to each bar. Each row is a button that highlights its project.
function bars(title, items, series, { colors = ["s0", "s1"], top = null, focus = "", empty = "" } = {}) {
  const key = slug(title);
  const largest = top ?? Math.max(1e-9, ...items.flatMap((item) => item.values.filter((v) => v !== null)));
  const legend = series.length === 1 ? "" :
    `<ul class="legend">${series.map((label, i) => `<li><span class="key ${colors[i]}" aria-hidden="true"></span>${label}</li>`).join("")}</ul>`;
  // "VS Code (Microsoft)" takes two short lines, so the bars keep more room.
  const name = (label) => {
    const [, short, owner] = /^(.*) \((.*)\)$/.exec(label) ?? [null, label, ""];
    return escape(short) + (owner ? `<span class="owner"> (${escape(owner)})</span>` : "");
  };
  const rows = items.map(({ project, label, values, texts }) => {
    const marks = values.map((value, i) => value === null ? "" :
      `<span class="bar"><span class="fill ${colors[i]}" style="width:${((100 * value) / largest).toFixed(1)}%" aria-hidden="true"></span>` +
      `<span class="value"><span class="sr">${series[i]}: </span>${texts[i]}</span></span>`).join("");
    const state = !focus ? "" : project === focus ? " on" : " dim";
    return `<li><button type="button" class="row${state}" data-project="${escape(project)}" data-key="${key}:${escape(project)}" ` +
      `aria-pressed="${project === focus}"><span class="label">${name(label)}</span><span class="marks">${marks}</span></button></li>`;
  });
  const body = items.length ? `<ul class="bars">${rows.join("")}</ul>` : `<p class="empty">${empty || "No project has enough data with these filters."}</p>`;
  return `<figure class="chart"><figcaption><h3>${title}</h3>${legend}</figcaption>${body}</figure>`;
}

const sum = (projects, key) => projects.reduce((total, p) => total + (p[key] ?? 0), 0);
const by = (key) => (a, b) => (b[key] ?? -1) - (a[key] ?? -1) || a.name.localeCompare(b.name);

function results(projects, focus) {
  const chosen = focus ? projects.filter((p) => p.repository === focus) : projects;
  const order = [...projects].sort(by("recovery"));
  const rows = order.map((p) => ({
    project: p.repository,
    cells: [escape(p.name), number(p.failed), number(p.rerun), percent(p.rerunRate), number(p.green),
      p.recovery === null ? dash : percent(p.recovery), p.rerun ? wilson(p.green, p.rerun) : dash,
      p.minutesToGreen === null ? dash : minutes(p.minutesToGreen)],
  }));
  const shown = (key) => order.filter((p) => p[key] !== null);
  return `
<section id="results" aria-labelledby="results-title">
<h2 id="results-title">Results</h2>
${tiles([["Workflow runs", number(sum(chosen, "workflowRuns"))], ["Failed runs", number(sum(chosen, "failed"))],
    ["Failed runs that were rerun", number(sum(chosen, "rerun"))], ["Turned green after a rerun", number(sum(chosen, "green"))]])}
<div class="panel">${table("Results by project", ["Project", "Failed", "Rerun", "Rerun rate", "Turned green", "Recovery", "95% interval", "Time to green"], rows, { numeric: [1, 2, 3, 4, 5, 6, 7], focus })}</div>
<div class="grid three">
<div class="panel">${bars("Rerun failures that turned green", shown("recovery").map((p) => ({ project: p.repository, label: p.name, values: [p.recovery], texts: [percent(p.recovery)] })), ["Recovery"], { top: 1, focus })}</div>
<div class="panel">${bars("Does a second rerun help?", [...shown("firstSuccess")].sort(by("firstSuccess")).map((p) => ({ project: p.repository, label: p.name, values: [p.firstSuccess, p.secondSuccess], texts: [percent(p.firstSuccess, 0), percent(p.secondSuccess, 0)] })), ["First rerun succeeded", "Second rerun succeeded"], { top: 1, focus, empty: "No project has 25 second reruns with these filters." })}</div>
<div class="panel">${bars("Who started the rerun?", [...shown("afterPerson")].sort(by("afterPerson")).map((p) => ({ project: p.repository, label: p.name, values: [p.afterPerson, p.afterBot], texts: [percent(p.afterPerson, 0), percent(p.afterBot, 0)] })), ["Green after a person reran it", "Green after a bot reran it"], { colors: ["s0", "s2"], top: 1, focus, empty: "No project has 10 runs rerun by people and 10 by bots with these filters." })}</div>
</div>
<p class="note">Recovery is the share of rerun failures that later turned green. Time to green is the median time from the end of the failed run to the end of the first successful rerun. The second and third charts leave out small groups: under 25 second reruns, under 10 runs rerun by people or by bots, or projects where bots start at least half of the reruns.</p>
</section>`;
}

function costs(projects, focus) {
  const chosen = focus ? projects.filter((p) => p.repository === focus) : projects;
  const order = projects.filter((p) => p.cost !== null && p.reruns > 0).sort(by("cost"));
  const rows = order.map((p) => ({
    project: p.repository,
    cells: [escape(p.name), number(p.reruns), WHOLE.format(p.pricedHours), p.ownHours ? WHOLE.format(p.ownHours) : dash,
      usd(p.cost), p.costPerGreenRun === null ? dash : cents(p.costPerGreenRun)],
  }));
  return `
<section id="cost" aria-labelledby="cost-title">
<h2 id="cost-title">Cost of reruns</h2>
<p>Job time in reruns during the last 56 days of each project, at <a href="https://docs.github.com/en/billing/reference/actions-runner-pricing">GitHub list prices</a> from December 3, 2026. The projects may pay less or nothing.</p>
${tiles([["Reruns", number(sum(chosen, "reruns"))], ["Hours at GitHub prices", WHOLE.format(sum(chosen, "pricedHours"))],
    ["Hours on own machines", WHOLE.format(sum(chosen, "ownHours"))], ["Estimated cost", usd(sum(chosen, "cost"))]])}
<div class="panel">${table("Cost of reruns by project", ["Project", "Reruns", "Hours at GitHub prices", "Hours on own machines", "Estimated cost", "Per green run"], rows, { numeric: [1, 2, 3, 4, 5], focus })}</div>
<div class="grid wide-right">
<div class="panel">${bars("Estimated cost of reruns, by project", order.map((p) => ({ project: p.repository, label: p.name, values: [p.cost], texts: [usd(p.cost)] })), ["Estimated cost"], { focus, empty: "No reruns in the last 56 days match the filters." })}</div>
<div class="panel">${repeated(projects, focus)}</div>
</div>
<p class="note">Per green run divides the estimated cost by the failed runs that turned green. It is too low for PyTorch, VS Code, and Airflow, which also use their own machines.</p>
</section>`;
}

// The top job of each project, or the top ten when one project is selected or highlighted, as in Power BI.
function repeated(projects, focus) {
  const single = focus ? projects.filter((p) => p.repository === focus) : projects.length === 1 ? projects : null;
  const rows = single
    ? single.flatMap((p) => p.repeatedJobs.slice(0, 10).map((job) => ({ project: p, job })))
    : projects.filter((p) => p.repeatedJobs.length).map((p) => ({ project: p, job: p.repeatedJobs[0] }))
      .sort((a, b) => b.job.share - a.job.share || a.project.name.localeCompare(b.project.name));
  const hint = single ? "" : " Select a project to see its top ten jobs.";
  return table("Jobs that start again most often", ["Project", "Job", '<span class="small">Partial reruns with the job</span>', "Share"],
    rows.map(({ project, job }) => ({
      project: project.repository,
      cells: [escape(project.name), `<code>${escape(job.name)}</code>`, number(job.count), percent(job.share, 0)],
    })), { numeric: [2, 3], focus: single ? "" : focus, compact: true,
      note: `<p class="note">How often a job started again in reruns that kept other jobs from the previous attempt. Covers all reruns, not only the last 56 days. Projects with fewer than 100 such reruns and jobs under a minute are left out.${hint}</p>` });
}

function random(projects, focus) {
  const order = projects.filter((p) => p.randomShare !== null).sort(by("randomShare"));
  return `
<section id="random" aria-labelledby="random-title">
<h2 id="random-title">Random failures</h2>
<p>A job failed at random if it later passed in a rerun of the same commit. Jobs with a median time under a minute are left out.</p>
<div class="grid">
<div class="panel">${bars("Job failures that passed on the same commit", order.map((p) => ({ project: p.repository, label: p.name, values: [p.randomShare], texts: [percent(p.randomShare, 0)] })), ["Passed on the same commit"], { top: 1, focus })}</div>
<div class="panel">${table("Random failures by project", ["Project", "Job failures that ran again", "Passed on the same commit", "Share"], order.map((p) => ({ project: p.repository, cells: [escape(p.name), number(p.failuresRunAgain), number(p.passedLater), percent(p.randomShare, 0)] })), { numeric: [1, 2, 3], focus })}</div>
</div>
<div class="panel">${table("Job with the most random failures in each project", ["Project", "Job", "Failed and ran again", "Then passed"], order.map((p) => ({ project: p.repository, cells: [escape(p.name), `<code>${escape(p.topJob.name)}</code>`, number(p.topJob.failed), number(p.topJob.passed)] })), { numeric: [2, 3], focus })}</div>
</section>`;
}

// The cards start with the projects of Microsoft, Meta, and Google, then CPython, then the rest by name.
const FIRST_CARDS = ["microsoft/vscode", "pytorch/pytorch", "angular/angular", "python/cpython"];

// On a wide screen the cards fill a grid of three columns, row by row. Each group of five shows two columns
// of two cards with one recommendation, and next to them one card with more recommendations, as tall as two.
function cardOrder(cards) {
  const rank = (card) => (FIRST_CARDS.includes(card.repository) ? FIRST_CARDS.indexOf(card.repository) : FIRST_CARDS.length);
  const sorted = [...cards].sort((a, b) => rank(a) - rank(b) || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
  const short = sorted.filter((card) => !card.tall);
  const tall = sorted.filter((card) => card.tall);
  const order = [];
  while (short.length || tall.length) {
    const [a, b, c, d] = short.splice(0, 4);
    order.push(...[a, c, tall.shift(), b, d].filter(Boolean));
  }
  return order;
}

function advice(data, projects, focus) {
  const chosen = cardOrder((focus ? projects.filter((p) => p.repository === focus) : projects).map((p) => {
    const items = data.recommendations.filter((r) => r.repository === p.repository);
    return { ...p, items, tall: items.length > 1 };
  }));
  const cards = chosen.map((p) => {
    const items = p.items;
    const list = items.length
      ? `<ul>${items.map((r) => `<li><strong>${escape(r.recommendation)}.</strong> ${escape(r.reason)}</li>`).join("")}</ul>`
      : "<p>The data is not enough for a recommendation.</p>";
    return `<article class="card${p.tall ? " tall" : ""}"><h3>${escape(p.name)}</h3>${list}<p class="links"><a href="${data.numbers}${p.slug}.md">See numbers<span class="sr"> for ${escape(p.name)}</span> ↗</a></p></article>`;
  });
  return `
<section id="recommendations" aria-labelledby="advice-title">
<h2 id="advice-title">What should each project do?</h2>
<p>The same rules apply to every project. A recommendation needs at least 25 cases behind it, and it uses all the data, not only the filtered runs.</p>
<div class="cards">${cards.join("")}</div>
</section>`;
}

function evidence(data, state, projects, when) {
  const f = data.failed;
  const visible = new Set(projects.map((p) => p.index));
  const focus = state.focus ? data.projects.findIndex((p) => p.repository === state.focus) : -1;
  const runs = [];
  for (let i = 0; i < f.day.length; i++) {
    if (!f.rerun[i] || !visible.has(f.project[i]) || f.day[i] < state.from || f.day[i] > state.to) continue;
    if (focus >= 0 && f.project[i] !== focus) continue;
    runs.push(i);
  }
  runs.sort((a, b) => f.day[b] - f.day[a] || Number(f.run_id[b]) - Number(f.run_id[a]));
  const starter = { P: "Person", B: "Bot" };
  const rows = runs.slice(0, state.show).map((i) => {
    const p = data.projects[f.project[i]];
    return {
      project: "",
      cells: [escape(p.name), `<a href="https://github.com/${p.repository}/actions/runs/${f.run_id[i]}">${f.run_id[i]}<span class="sr">, open on GitHub</span> ↗</a>`,
        when.date(f.day[i]).toISOString().slice(0, 10), starter[f.started_by[i]] ?? dash, number(f.reruns[i]),
        f.recovered[i] ? "Turned green" : "Still failed", f.recovered[i] ? duration(f.seconds_to_green[i] / 60) : dash],
    };
  });
  const more = runs.length > state.show
    ? `<p><button type="button" class="more" data-more data-key="more">Show ${Math.min(PAGE, runs.length - state.show)} more runs</button> <span class="muted">${number(state.show)} of ${number(runs.length)} shown</span></p>`
    : "";
  const pages = [...data.projects].sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()))
    .map((p) => `<li><a href="runs/${p.slug}.html">${escape(p.name)}</a></li>`).join("");
  return `
<section id="runs" aria-labelledby="runs-title">
<h2 id="runs-title">Run evidence</h2>
<p>Failed runs that were rerun, newest first. Each run links to GitHub.</p>
<div class="panel">${table(`Failed runs that were rerun (${number(runs.length)})`, ["Project", "Run", "Created (UTC)", "First rerun by", "Reruns", "Result", "Time to green"], rows, { numeric: [4, 6] })}${more}</div>
<h3 class="list-title">All runs of one project on one page</h3>
<ul class="projects">${pages}</ul>
</section>`;
}

export function renderReport(data, state) {
  const projects = compute(data, state);
  const focus = projects.some((p) => p.repository === state.focus) ? state.focus : "";
  if (!projects.length) return `<p class="empty big">No failed runs match the filters. <button type="button" class="more" data-clear data-key="clear">Clear filters</button></p>`;
  return results(projects, focus) + costs(projects, focus) + random(projects, focus) + advice(data, projects, focus) +
    evidence(data, { ...state, focus }, projects, dates(data));
}

function filters(data, state) {
  const { months } = dates(data);
  const option = (value, label, selected) => `<option value="${value}"${selected ? " selected" : ""}>${escape(label)}</option>`;
  const projects = [...data.projects].sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
  return `<form class="filters" id="filters" aria-label="Filters" hidden>
<label>Project <select id="filter-project">${option("", "All projects", !state.project)}${projects.map((p) => option(p.repository, p.name, p.repository === state.project)).join("")}</select></label>
<label>From <select id="filter-from">${months.map((m) => option(m.first, m.label, m.first === state.from)).join("")}</select></label>
<label>To <select id="filter-to">${months.map((m) => option(m.last, m.label, m.last === state.to)).join("")}</select></label>
<button type="button" id="filter-clear">Clear filters</button>
<p id="filter-status" class="status" role="status"></p>
</form>`;
}

export function render(data, state = initialState(data)) {
  const when = dates(data);
  return `
<section class="hero" aria-labelledby="title">
<h1 id="title">Do CI reruns help?</h1>
<p class="lead">How often does a rerun turn a failed pull request run green, and what does it cost? I measured it in ten open-source projects, including VS Code (Microsoft), PyTorch (Meta), and Angular (Google).</p>
<p class="subtitle">56 days per project, 41 weeks for Angular and Netty · runs from ${when.label(0)} to ${when.label(data.days - 1)}, ${when.date(data.days - 1).getUTCFullYear()} · ${escape(data.projects.map((p) => p.sample).filter(Boolean).join(" "))}</p>
<aside class="about"><strong>A lighter version of the <a href="${POWER_BI}">Power BI report</a>.</strong> The filters work, and a click on a project in a chart or table highlights it on every page, as in Power BI. A static page has limits, so some details are only in Power BI: the reruns and jobs of each run, and drill-through between pages.</aside>
</section>
${filters(data, state)}
<div id="report">${renderReport(data, state)}</div>
<nav class="pager" id="pager" aria-label="Previous and next page" hidden></nav>`;
}

function readState(data) {
  const state = initialState(data);
  const query = new URLSearchParams(location.search);
  const known = new Set(data.projects.map((p) => p.repository));
  const day = (value, fallback) => (Number.isInteger(Number(value)) && value !== null && value !== "" ? Math.min(Math.max(Number(value), 0), data.days - 1) : fallback);
  if (known.has(query.get("project"))) state.project = query.get("project");
  if (known.has(query.get("focus"))) state.focus = query.get("focus");
  state.from = day(query.get("from"), state.from);
  state.to = day(query.get("to"), state.to);
  return state;
}

function writeState(data, state) {
  const query = new URLSearchParams();
  if (state.project) query.set("project", state.project);
  if (state.focus) query.set("focus", state.focus);
  if (state.from !== 0) query.set("from", state.from);
  if (state.to !== data.days - 1) query.set("to", state.to);
  const search = query.toString();
  history.replaceState(null, "", `${location.pathname}${search ? `?${search}` : ""}${location.hash}`);
}

// One page at a time, like the pages of the Power BI report. The address keeps the page, so Back and links work.
// Without JavaScript all five stay on one long page.
function pages() {
  const root = document.documentElement;
  const links = [...document.querySelectorAll(".side a[data-page]")];
  const list = links.map((a) => ({ id: a.dataset.page, label: a.textContent }));
  const pager = document.getElementById("pager");
  const title = document.title;
  const fromHash = () => list.find((page) => `#${page.id}` === location.hash)?.id;
  const enter = (element) => {
    element.classList.remove("enter");
    void element.offsetWidth;
    element.classList.add("enter");
  };
  const show = (id, moved) => {
    const at = list.findIndex((page) => page.id === id);
    root.dataset.page = id;
    for (const link of links) {
      if (link.dataset.page === id) link.setAttribute("aria-current", "page");
      else link.removeAttribute("aria-current");
    }
    // On a phone the menu is a row of tabs that scrolls sideways. Keep the open page in view.
    const current = links.find((link) => link.dataset.page === id);
    const bar = current?.parentElement;
    if (bar && bar.scrollWidth > bar.clientWidth) {
      bar.scrollLeft += current.getBoundingClientRect().left - bar.getBoundingClientRect().left - (bar.clientWidth - current.offsetWidth) / 2;
    }
    const link = (page, rel, text) =>
      page ? `<a href="#${page.id}" rel="${rel}"><span>${text}</span>${escape(page.label)}</a>` : "<span></span>";
    pager.innerHTML = link(list[at - 1], "prev", "Previous") + link(list[at + 1], "next", "Next");
    pager.hidden = false;
    document.title = at ? `${list[at].label} · ${title}` : title;
    window.scrollTo({ top: 0 });
    if (!moved) return;
    for (const element of document.querySelectorAll(".hero, #report")) enter(element);
    const heading = document.querySelector(id === "results" ? "#title" : `#${id} h2`);
    heading?.setAttribute("tabindex", "-1");
    heading?.focus({ preventScroll: true });
  };
  addEventListener("hashchange", () => {
    const id = fromHash();
    if (id) show(id, true);
  });
  show(fromHash() ?? "results", false);
  // A browser scrolls to the part of a long page that the address names. Here each page starts at the top.
  if (fromHash()) addEventListener("load", () => setTimeout(() => window.scrollTo({ top: 0 })), { once: true });
}

async function start() {
  pages();
  const data = await (await fetch(`data.json?v=${document.documentElement.dataset.version}`)).json();
  let state = readState(data);
  const report = document.getElementById("report");
  const form = document.getElementById("filters");
  const control = (id) => document.getElementById(id);
  const status = control("filter-status");

  const update = () => {
    const key = document.activeElement?.dataset?.key;
    if (state.to < state.from) [state.from, state.to] = [state.to, state.from];
    control("filter-project").value = state.project;
    control("filter-from").value = String(dates(data).months.find((m) => m.last >= state.from)?.first ?? 0);
    control("filter-to").value = String(dates(data).months.findLast((m) => m.first <= state.to)?.last ?? data.days - 1);
    report.innerHTML = renderReport(data, state);
    const name = data.projects.find((p) => p.repository === state.focus)?.name;
    status.textContent = name ? `${name} is highlighted. Select it again or press Escape to clear.` : "";
    writeState(data, state);
    if (key) report.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus();
  };

  form.hidden = false;
  control("filter-project").addEventListener("change", (event) => {
    state = { ...state, project: event.target.value, focus: "", show: PAGE };
    update();
  });
  control("filter-from").addEventListener("change", (event) => {
    state = { ...state, from: Number(event.target.value), show: PAGE };
    update();
  });
  control("filter-to").addEventListener("change", (event) => {
    state = { ...state, to: Number(event.target.value), show: PAGE };
    update();
  });
  const clear = () => {
    state = initialState(data);
    update();
  };
  control("filter-clear").addEventListener("click", clear);
  report.addEventListener("click", (event) => {
    const target = event.target.closest("[data-project], [data-more], [data-clear]");
    if (!target) return;
    if (target.hasAttribute("data-clear")) return clear();
    if (target.hasAttribute("data-more")) state = { ...state, show: state.show + PAGE };
    else state = { ...state, focus: state.focus === target.dataset.project ? "" : target.dataset.project, show: PAGE };
    update();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && state.focus) {
      state = { ...state, focus: "" };
      update();
    }
  });

  update();
}

if (typeof document !== "undefined") start();
