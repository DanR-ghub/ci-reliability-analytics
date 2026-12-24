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

// The same 95% interval as the Recovery Interval measure in Power BI. Runs of the same week often fail together, so the
// interval is as wide as for `fewer` times fewer runs: fewerRuns of the project, from all its weeks.
export function bounds(count, runs, fewer) {
  const total = runs / fewer;
  const z = 1.959963984540054;
  const rate = count / runs;
  const centre = (rate + z ** 2 / (2 * total)) / (1 + z ** 2 / total);
  const half = (z * Math.sqrt((rate * (1 - rate)) / total + z ** 2 / (4 * total ** 2))) / (1 + z ** 2 / total);
  return [centre - half, centre + half];
}

export function interval(count, runs, fewer) {
  const [low, high] = bounds(count, runs, fewer);
  return `${(low * 100).toFixed(0)}–${(high * 100).toFixed(0)}%`;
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

// data.json stores run IDs and row numbers as differences from the number before, which keeps it small. unpack adds
// them up again, and gives each failed run its ID, or "" if it was not rerun.
export function unpack(file) {
  const sums = (steps) => {
    let total = 0;
    return steps.map((step) => (total += step));
  };
  const { rerun_ids: rerunIds, ...failed } = file.failed;
  const ids = sums(rerunIds);
  let next = 0;
  failed.run_id = failed.rerun.map((rerun) => (rerun ? String(ids[next++]) : ""));
  return {
    ...file, failed, cases: { ...file.cases, run: sums(file.cases.run) }, partialReruns: sums(file.partialReruns),
    repeatedJobs: { ...file.repeatedJobs, partial: sums(file.repeatedJobs.partial) },
  };
}

export const initialState = (data) => ({ project: "", from: 0, to: data.days - 1, focus: "", show: PAGE, metric: "rerun", cause: "" });

// A share or an average needs at least this many runs behind it, as the 95% intervals elsewhere in the report.
const ENOUGH = 25;

// One row per project and month, as report_months. A week runs from Monday to Sunday and belongs to the month of
// its Thursday, which holds most of its days, so no week is split between two months.
export function months(data) {
  const when = dates(data);
  const key = (day) => when.date(day).toISOString().slice(0, 7);
  const newest = Math.max(...data.projects.map((p) => p.last));
  const rows = new Map();
  const row = (project, day) => {
    const id = `${project}|${key(day + 3)}`;
    if (!rows.has(id)) rows.set(id, { project, key: key(day + 3), weeks: 0, lastMonday: day, runs: 0, failed: 0, rerun: 0, green: 0, usd: 0, ownSeconds: 0 });
    return rows.get(id);
  };
  // Each window starts on a Monday, so every seventh day from its first day is a Monday.
  data.projects.forEach((p, project) => {
    for (let day = p.first; day <= p.last; day += 7) {
      const r = row(project, day);
      r.weeks++;
      r.lastMonday = day;
    }
  });
  const monday = (day) => day - ((when.date(day).getUTCDay() + 6) % 7);
  for (const [project, day, runs] of data.dailyRuns) row(project, monday(day)).runs += runs;
  const f = data.failed;
  for (let i = 0; i < f.day.length; i++) {
    const r = row(f.project[i], monday(f.day[i]));
    r.failed++;
    r.rerun += f.rerun[i];
    r.green += f.recovered[i];
    r.usd += f.usd[i];
    r.ownSeconds += f.own_seconds[i];
  }
  return [...rows.values()].map((r) => {
    const [year, month] = r.key.split("-").map(Number);
    const first = Date.UTC(year, month - 1, 1);
    const next = Date.UTC(year, month, 1);
    let weeksInMonth = 0;
    for (let t = first; t < next; t += DAY) weeksInMonth += new Date(t).getUTCDay() === 4;
    // The month ends with the data if the Thursday of the next week falls in the next month.
    const endsWithMonth = when.date(r.lastMonday + 10).getTime() >= next;
    const status = r.weeks === weeksInMonth ? "Complete"
      : !endsWithMonth && data.projects[r.project].last === newest ? "In progress" : "Partial";
    const share = (part, total) => (total ? part / total : null);
    return {
      ...r, weeksInMonth, status,
      label: new Date(first).toLocaleString("en-US", { month: "short", year: "numeric", timeZone: "UTC" }),
      rerunRate: share(r.rerun, r.failed), recovery: share(r.green, r.rerun), costPerGreenRun: share(r.usd, r.green),
      ownHours: r.ownSeconds / 3600,
    };
  }).sort((a, b) => a.project - b.project || a.key.localeCompare(b.key));
}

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
        // The time is unknown if GitHub deleted the run before it was read.
        if (f.seconds_to_green[i] !== null) p.times.push(f.seconds_to_green[i]);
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
  // A project whose data ends before the cost month has no costs: empty, not zero.
  const priced = p.allJobsRead && p.hasCostMonth;
  const cost = priced ? p.usd : null;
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
    reruns: p.hasCostMonth ? p.reruns : null,
    pricedHours: priced ? p.pricedSeconds / 3600 : null,
    ownHours: priced ? p.ownSeconds / 3600 : null,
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
function table(caption, head, body, { numeric, focus = "", note = "", compact = false, rows = 0, empty: none = "No runs match the filters." } = {}) {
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
  const empty = body.length ? "" : `<p class="empty">${none}</p>`;
  return `<h3 class="table-title" id="${key}">${caption}</h3>${note}` +
    `<div class="scroll${rows ? " limited" : ""}"${rows ? ` style="--rows: ${rows}"` : ""} role="region" aria-labelledby="${key}" tabindex="0"><table aria-labelledby="${key}"${compact ? ' class="compact"' : ""}>` +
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
  // A percent sign is wider than a digit, so the longest value gets one more.
  const room = Math.max(0, ...items.flatMap(({ texts }) => texts.map((text) => text.length))) + 1;
  const body = items.length ? `<ul class="bars" style="--room:${room}ch">${rows.join("")}</ul>` : `<p class="empty">${empty || "No project has enough data with these filters."}</p>`;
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
      p.recovery === null ? dash : percent(p.recovery), p.rerun ? interval(p.green, p.rerun, p.fewerRuns) : dash,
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
<div class="panel">${bars("Who started the rerun?", [...shown("afterPerson")].sort(by("afterPerson")).map((p) => ({ project: p.repository, label: p.name, values: [p.afterPerson, p.afterBot], texts: [percent(p.afterPerson, 0), percent(p.afterBot, 0)] })), ["Green after a person reran it", "Green after a bot reran it"], { colors: ["s0", "s2"], top: 1, focus, empty: "No project has 10 runs rerun by people and 10 by bots with these filters." })}${starters(projects)}</div>
</div>
<p class="note">Recovery is the share of rerun failures that later turned green. Its 95% interval is wider in projects where runs of the same week often fail together. Time to green is the median time from the end of the failed run to the end of the first successful rerun. The second and third charts leave out small groups: under 25 second reruns, under 10 runs rerun by people or by bots, or projects where bots start at least half of the reruns.</p>
</section>`;
}

// The projects that the chart of who started the rerun leaves out because bots reran fewer than 10 of their runs.
function starters(projects) {
  const others = projects.filter((p) => p.rerun > 0 && p.bots < 10);
  if (!others.length) return "";
  const withBots = others.filter((p) => p.bots > 0).sort((a, b) => b.bots - a.bots);
  const except = withBots.map((p) => `${number(p.bots)} in ${escape(p.name)}`).join(" and ");
  return `<p class="note">Other projects: people reran every failed run${except ? ` except ${except}` : ""}.</p>`;
}

function costs(data, projects, focus) {
  const chosen = focus ? projects.filter((p) => p.repository === focus) : projects;
  const order = projects.filter((p) => p.cost !== null && p.reruns > 0).sort(by("cost"));
  // As in Power BI, the table lists the projects with data for the cost month. 0 hours is a counted zero.
  const rows = order.map((p) => ({
    project: p.repository,
    cells: [escape(p.name), number(p.reruns),
      WHOLE.format(p.pricedHours), WHOLE.format(p.ownHours), usd(p.cost), p.costPerGreenRun === null ? dash : cents(p.costPerGreenRun)],
  }));
  return `
<section id="cost" aria-labelledby="cost-title">
<h2 id="cost-title">Cost of reruns</h2>
<p>Job time in reruns in ${escape(data.costMonth)}, the last complete month of the data, at <a href="https://docs.github.com/en/billing/reference/actions-runner-pricing">GitHub list prices</a> from December 3, 2026. The projects may pay less or nothing.${escape(withoutCosts(data))}</p>
${tiles([["Reruns", number(sum(chosen, "reruns"))], ["Hours at GitHub prices", WHOLE.format(sum(chosen, "pricedHours"))],
    ["Hours on own machines", WHOLE.format(sum(chosen, "ownHours"))], ["Estimated cost", usd(sum(chosen, "cost"))]])}
<div class="panel">${table("Cost of reruns by project", ["Project", "Reruns", "Hours at GitHub prices", "Hours on own machines", "Estimated cost", "Per green run"], rows, { numeric: [1, 2, 3, 4, 5], focus })}</div>
<div class="grid wide-right">
<div class="panel">${bars("Estimated cost of reruns, by project", order.map((p) => ({ project: p.repository, label: p.name, values: [p.cost], texts: [usd(p.cost)] })), ["Estimated cost"], { focus, empty: "No reruns in the cost month match the filters." })}</div>
<div class="panel">${repeated(projects, focus)}</div>
</div>
<p class="note">Per green run divides the estimated cost by the failed runs that turned green. It is too low for a project that also uses its own machines, such as VS Code and Airflow.</p>
</section>`;
}

// The measures of the trend. Each one is a share or an average, and "count" is the number of runs behind it.
const MEASURES = {
  rerun: { label: "Rerun rate", title: "Share of failed runs that were rerun", of: "failed runs",
    value: (m) => m.rerunRate, part: (m) => m.rerun, count: (m) => m.failed, text: (v) => percent(v), tick: (v) => percent(v, 0) },
  recovery: { label: "Recovery", title: "Share of rerun failures that turned green", of: "rerun failures",
    value: (m) => m.recovery, part: (m) => m.green, count: (m) => m.rerun, text: (v) => percent(v), tick: (v) => percent(v, 0) },
  cost: { label: "Cost per green run", title: "Cost of the reruns per failed run that turned green", of: "runs turned green",
    value: (m) => m.costPerGreenRun, count: (m) => m.green, text: (v) => cents(v), tick: (v) => cents(v) },
};

// The cost of the reruns in each month. A month whose reruns ran only on the project's own machines costs $0 and is a
// dot on the axis.
const MONTH_COST = { label: "Estimated cost", title: "Estimated cost of reruns, by month",
  value: (m) => m.usd, count: () => Infinity, text: (v) => cents(v), tick: (v) => usd(v) };

// The top of a scale: the next 1, 2, 2.5, or 5 times a power of ten.
function niceTop(value) {
  if (!(value > 0)) return 1;
  const power = 10 ** Math.floor(Math.log10(value));
  return [1, 2, 2.5, 5, 10].map((step) => step * power).find((top) => top >= value);
}

function monthTick(key, first) {
  const [year, month] = key.split("-").map(Number);
  const name = new Date(Date.UTC(year, month - 1, 1)).toLocaleString("en-US", { month: "short", timeZone: "UTC" });
  return first || month === 1 ? `${name} ’${String(year).slice(2)}` : name;
}

function weeksText(m) {
  return `${m.weeks} of ${m.weeksInMonth}`;
}

// The class of each project's color, as in the Power BI report. style.css sets the colors of both themes.
const PROJECT_COLORS = {
  "apache/airflow": "airflow", "angular/angular": "angular", "containerd/containerd": "containerd",
  "python/cpython": "cpython", "moby/moby": "moby", "netty/netty": "netty", "vercel/next.js": "nextjs",
  "pytorch/pytorch": "pytorch", "trinodb/trino": "trino", "microsoft/vscode": "vscode",
};
const colorOf = (repository) => `p-${PROJECT_COLORS[repository] ?? "other"}`;

// The text of the tooltip for each month of the chart, kept between renders for the pointer handler.
let trendTips = new Map();

// Every project on one line chart, in the colors of the Power BI report. A month with fewer than 25 runs behind it
// is a small dot that no line reaches. The highlighted project is drawn last and thicker, and the others fade.
function trendChart(id, series, axis, measure, top, notes, focus) {
  const [width, height, left, right, above, below] = [480, 270, 46, 14, 22, 26];
  const x = (key) => left + (axis.length === 1 ? (width - left - right) / 2 : (axis.indexOf(key) * (width - left - right)) / (axis.length - 1));
  const y = (value) => above + (height - above - below) * (1 - Math.min(value, top) / top);
  const few = (m) => measure.count(m) < ENOUGH;
  const steps = top === 1 ? [0, 0.25, 0.5, 0.75, 1] : [0, top / 2, top];
  const grid = steps.map((v) =>
    `<line class="t-grid" x1="${left}" x2="${width - right}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/>` +
    `<text class="t-tick" x="${left - 6}" y="${(y(v) + 3.5).toFixed(1)}" text-anchor="end">${measure.tick(v)}</text>`).join("");
  const ticks = axis.map((key, i) =>
    `<text class="t-tick" x="${x(key).toFixed(1)}" y="${height - 6}" text-anchor="middle">${monthTick(key, i === 0)}</text>`).join("");
  // Notes in the same month share one line, and their numbers stand side by side.
  const byMonth = Map.groupBy(notes, (n) => n.month);
  const marks = [...byMonth].map(([month, list]) =>
    `<line class="t-note" x1="${x(month).toFixed(1)}" x2="${x(month).toFixed(1)}" y1="${above - 4}" y2="${height - below}"/>` +
    `<text class="t-note-number" x="${(x(month) + 4).toFixed(1)}" y="${above - 8}">${list.map((n) => n.number).join(" ")}</text>`).join("");
  const ordered = [...series].sort((a, b) => (a.p.repository === focus) - (b.p.repository === focus));
  const lines = ordered.map(({ p, rows }) => {
    const shown = rows.filter((m) => measure.value(m) !== null);
    const segments = shown.slice(1).map((m, i) => {
      const before = shown[i];
      if (axis.indexOf(m.key) !== axis.indexOf(before.key) + 1 || few(m) || few(before)) return "";
      return `<line class="t-line" x1="${x(before.key).toFixed(1)}" y1="${y(measure.value(before)).toFixed(1)}" x2="${x(m.key).toFixed(1)}" y2="${y(measure.value(m)).toFixed(1)}"/>`;
    }).join("");
    const dots = shown.map((m) => {
      const kind = `t-dot${few(m) ? " few" : ""}`;
      // Only a month with too few runs can be above the scale. It shows as a triangle at the top.
      if (measure.value(m) > top) {
        const [cx, cy] = [x(m.key), y(top)];
        return `<path class="${kind}" d="M${(cx - 4).toFixed(1)} ${(cy + 3).toFixed(1)}L${cx.toFixed(1)} ${(cy - 4).toFixed(1)}L${(cx + 4).toFixed(1)} ${(cy + 3).toFixed(1)}Z"/>`;
      }
      return `<circle class="${kind}" cx="${x(m.key).toFixed(1)}" cy="${y(measure.value(m)).toFixed(1)}" r="${few(m) ? 2.5 : 3.5}"/>`;
    }).join("");
    const state = !focus ? "" : p.repository === focus ? " on" : " dim";
    return `<g class="t-series ${colorOf(p.repository)}${state}">${segments}${dots}</g>`;
  }).join("");
  // Each month is a column that shows the tooltip. The table below gives the same values to a screen reader.
  const step = axis.length > 1 ? (width - left - right) / (axis.length - 1) : width - left - right;
  const hits = axis.map((key) =>
    `<rect class="t-hit" data-tip="${id}|${key}" data-x="${x(key).toFixed(1)}" x="${(x(key) - step / 2).toFixed(1)}" y="${above}" width="${step.toFixed(1)}" height="${height - above - below}"/>`).join("");
  const label = `${measure.label} of each project by month. The table below lists every value.`;
  return `<div class="trend-box"><div class="trend-scroll" role="region" aria-labelledby="${id}-chart-title" tabindex="0"><svg class="trend" viewBox="0 0 ${width} ${height}" role="img" aria-label="${escape(label)}">` +
    `${grid}${ticks}${marks}${lines}<line class="t-cross" x1="0" x2="0" y1="${above}" y2="${height - below}" visibility="hidden"/>` +
    `<g aria-hidden="true">${hits}</g></svg></div><div class="trend-tip" hidden></div></div>`;
}

// The projects, as buttons that highlight a line, and the marks of the chart.
function trendLegend(charted, focus) {
  const icon = (body) => `<svg viewBox="0 0 28 14" aria-hidden="true">${body}</svg>`;
  const projects = charted.map((p) =>
    `<li><button type="button" class="pick ${colorOf(p.repository)}" data-project="${escape(p.repository)}" data-key="legend:${escape(p.repository)}" aria-pressed="${p.repository === focus}">` +
    `${icon('<line class="t-line" x1="2" y1="7" x2="26" y2="7"/><circle class="t-dot" cx="14" cy="7" r="3.5"/>')}${escape(p.name)}</button></li>`).join("");
  return `<ul class="legend trend-projects">${projects}</ul>
<ul class="legend trend-legend t-series p-key">
<li>${icon('<circle class="t-dot few" cx="14" cy="7" r="2.5"/>')}Under 25 runs, too few to compare</li>
<li>${icon('<line class="t-note" x1="14" y1="1" x2="14" y2="13"/>')}Change in the project’s CI, see the notes</li>
</ul>`;
}

// The tooltip of one month: every project, the highest value first.
function trendTip(label, entries, measure) {
  const rows = entries
    .sort((a, b) => (measure.value(b.m) ?? -1) - (measure.value(a.m) ?? -1))
    .map(({ p, m }) => {
      const value = measure.value(m);
      const small = measure.count(m) < ENOUGH;
      const counts = measure.part ? `${number(measure.part(m))} of ${number(measure.count(m))}` : `${number(measure.count(m))} ${measure.of}`;
      const notes = [counts, small ? "under 25 runs" : ""].filter(Boolean).join(" · ");
      return `<li class="${colorOf(p.repository)}${small ? " few" : ""}"><span class="swatch"></span><span class="tip-name">${escape(p.name)}</span>` +
        `<span class="tip-value">${value === null ? dash : measure.text(value)}</span><span class="tip-note">${notes}</span></li>`;
    }).join("");
  return `<strong>${label}</strong><ul>${rows}</ul>`;
}

// The tooltip of one month of the cost chart: every project with a complete month, the highest cost first.
function costTip(label, entries) {
  const rows = entries
    .filter(({ m }) => m.status === "Complete")
    .sort((a, b) => b.m.usd - a.m.usd)
    .map(({ p, m }) => {
      const notes = [`${number(m.rerun)} failed runs rerun`, m.ownHours >= 0.5 ? `${WHOLE.format(m.ownHours)} h on own machines, no price` : ""]
        .filter(Boolean).join(" · ");
      return `<li class="${colorOf(p.repository)}"><span class="swatch"></span><span class="tip-name">${escape(p.name)}</span>` +
        `<span class="tip-value">${cents(m.usd)}</span><span class="tip-note">${notes}</span></li>`;
    }).join("");
  return `<strong>${label}</strong>${rows ? `<ul>${rows}</ul>` : "<p>Not a complete month.</p>"}`;
}

function overTime(data, state, focus) {
  const measure = MEASURES[state.metric] ?? MEASURES.rerun;
  const when = dates(data);
  const monthOf = (day) => when.date(day).toISOString().slice(0, 7);
  const [from, to] = [monthOf(state.from), monthOf(state.to)];
  const order = data.projects.map((p, index) => ({ ...p, index }))
    .filter((p) => !state.project || p.repository === state.project)
    .sort((a, b) => a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
  // Only complete months, as in Power BI: a month with fewer weeks would look cheaper and less reliable.
  const all = months(data).filter((m) => m.status === "Complete" && m.key >= from && m.key <= to);
  const own = (p) => all.filter((m) => m.project === p.index);
  const listed = order.filter((p) => own(p).length);
  // The charts start in the month in which every project has data, as in Power BI. The table also lists earlier months.
  const start = monthOf(Math.max(...data.projects.map((p) => p.first)));
  const startLabel = when.date(Math.max(...data.projects.map((p) => p.first))).toLocaleString("en-US", { month: "long", year: "numeric", timeZone: "UTC" });
  const shown = (p) => own(p).filter((m) => m.key >= start);
  const charted = listed.filter((p) => shown(p).length);
  const axis = [...new Set(all.filter((m) => m.key >= start && charted.some((p) => p.index === m.project)).map((m) => m.key))].sort();
  let count = 0;
  const notes = listed.flatMap((p) => (data.notes ?? [])
    .filter((n) => n.project === p.index && n.month >= from && n.month <= to)
    .map((n) => ({ ...n, name: p.name, repository: p.repository, number: ++count })));
  // The scale of the cost fits the months with enough runs, so that a month with few runs cannot squeeze the rest.
  const inChart = all.filter((m) => m.key >= start && charted.some((p) => p.index === m.project));
  const values = inChart.filter((m) => measure.count(m) >= ENOUGH).map(measure.value).filter((v) => v !== null);
  const top = measure === MEASURES.cost ? niceTop(Math.max(0, ...values)) : 1;
  const costTop = niceTop(Math.max(0, ...inChart.map(MONTH_COST.value).filter((v) => v !== null)));
  const series = charted.map((p) => ({ p, rows: shown(p) }));
  const charts = notes.filter((n) => n.month >= start);
  const entriesOf = (key) => series.flatMap(({ p, rows }) => rows.filter((m) => m.key === key).map((m) => ({ p, m })));
  trendTips = new Map(axis.flatMap((key) => {
    const entries = entriesOf(key);
    const label = entries[0]?.m.label ?? key;
    return [[`trend|${key}`, trendTip(label, entries, measure)], [`cost|${key}`, costTip(label, entries)]];
  }));
  const few = (count, text) => (count < ENOUGH ? `<span class="few">${text}<span class="sr"> (under 25 runs)</span></span>` : text);
  const rows = listed.flatMap((p) => own(p).map((m) => ({
    project: p.repository,
    cells: [escape(p.name), m.label, weeksText(m), number(m.failed),
      m.rerunRate === null ? dash : few(m.failed, percent(m.rerunRate)),
      m.recovery === null ? dash : few(m.rerun, percent(m.recovery)),
      m.rerun >= ENOUGH ? interval(m.green, m.rerun, p.fewerRuns) : dash, cents(m.usd),
      m.costPerGreenRun === null ? dash : few(m.green, cents(m.costPerGreenRun))],
  })));
  const source = (link) => (link.includes("/pull/") ? "Pull request" : link.includes("/commit/") ? "Commit" : "Workflow history");
  const list = notes.map((n) => `<li value="${n.number}"><strong>${escape(n.name)}, ${when.label(n.day)}.</strong> ${escape(n.note)} <a href="${escape(n.link)}">${source(n.link)}<span class="sr"> for ${escape(n.name)}</span> ↗</a></li>`).join("");
  const buttons = Object.entries(MEASURES).map(([id, m]) =>
    `<button type="button" data-metric="${id}" data-key="metric:${id}" aria-pressed="${m === measure}">${m.label}</button>`).join("");
  return `
<section id="trend" aria-labelledby="trend-title">
<h2 id="trend-title">Over time</h2>
<p>How the results of each project change from month to month. A week runs from Monday to Sunday and belongs to the month of its Thursday. A month appears when the data covers all its weeks.</p>
<div class="switch" role="group" aria-label="Measure">${buttons}</div>
<div class="panel">${charted.length ? `${trendLegend(charted, focus)}
<div class="trend-charts">
<figure class="trend-figure"><h3 class="table-title" id="trend-chart-title">${measure.title}, by month</h3>${trendChart("trend", series, axis, measure, top, charts, focus)}</figure>
<figure class="trend-figure"><h3 class="table-title" id="cost-chart-title">${MONTH_COST.title}</h3>${trendChart("cost", series, axis, MONTH_COST, costTop, charts, focus)}
<p class="note">A dot at $0: counted, but no GitHub price.</p></figure>
</div>` : `<p class="empty">The charts start in ${startLabel}, when every project has data. The table below lists the earlier months.</p>`}</div>
${list ? `<div class="panel"><h3>What changed in the projects’ CI</h3><ol class="trend-notes">${list}</ol></div>` : ""}
<div class="panel">${table("Results by month", ["Project", "Month", "Weeks", "Failed runs", "Rerun rate", "Recovery", "95% interval", "Cost", "Per green run"], rows, { numeric: [3, 4, 5, 6, 7, 8], focus, rows: 10 })}</div>
<p class="note">The charts start in ${startLabel}, when every project has data, and the table also lists the complete months before it. A share or an average needs 25 runs behind it: the rerun rate 25 failed runs, recovery 25 rerun failures, and the cost per green run 25 runs that turned green. The 95% interval is that of the recovery, and it is wider in projects where runs of the same week often fail together. A month with fewer is a small dot in the chart and gray in the table, and above the scale it shows as a triangle at the top. The charts count the cost of every month, not only of the cost month, at <a href="https://docs.github.com/en/billing/reference/actions-runner-pricing">GitHub list prices</a>. The date filter picks months, and the project filter picks the lines.</p>
</section>`;
}

// The top job of each project, or the top ten when one project is selected or highlighted, as in Power BI.
function repeated(projects, focus) {
  const single = focus ? projects.filter((p) => p.repository === focus) : projects.length === 1 ? projects : null;
  const rows = single
    ? single.flatMap((p) => p.repeatedJobs.slice(0, 10).map((job) => ({ project: p, job })))
    : projects.filter((p) => p.repeatedJobs.length).map((p) => ({ project: p, job: p.repeatedJobs[0] }))
      .sort((a, b) => b.job.share - a.job.share || a.project.name.localeCompare(b.project.name));
  const hint = single ? "" : " Select a project for its top ten.";
  return table("Jobs that start again most often", ["Project", "Job", '<span class="small two-lines">Partial reruns<br>with the job</span>', "Share"],
    rows.map(({ project, job }) => ({
      project: project.repository,
      cells: [escape(project.name), `<code>${escape(job.name)}</code>`, number(job.count), percent(job.share, 0)],
    })), { numeric: [2, 3], focus: single ? "" : focus, compact: true,
      note: `<p class="note">Share of partial reruns that started the job again. Covers all reruns, but projects with fewer than 100 partial reruns and jobs under a minute are left out.${hint}</p>` });
}

// The causes of random failures, in the order of report_failure_causes. "No log" comes last and is left out of the
// shares, as in Power BI, because GitHub had deleted the log before it was read.
const CAUSES = ["Test", "Download or other server", "Lost machine", "Time limit", "Unknown"];
// The names of the causes in the address, so a link keeps the cause that is shown alone.
const CAUSE_KEYS = ["test", "download", "lost-machine", "time-limit", "unknown"];
// A share is written in its part of the bar only when the part is wide enough for the text.
const CAUSE_LABEL = 0.08;

// One bar for each project with its causes side by side, so each bar ends at 100%. The causes and the tests cover
// the last four weeks of each project, so the date filter does not change them, but the project filter does.
// A cause selected in the legend is shown alone, still on the scale of 100%, so its shares can be compared.
function causes(data, state, focus) {
  const only = CAUSE_KEYS.indexOf(state.cause);
  const items = data.projects.filter((p) => !state.project || p.repository === state.project).map((p) => {
    const index = data.projects.indexOf(p);
    const counts = CAUSES.map((_, cause) => (data.causes ?? []).find(([project, c]) => project === index && c === cause)?.[2] ?? 0);
    return { p, counts, total: counts.reduce((a, b) => a + b, 0) };
  }).filter((item) => item.total > 0).sort((a, b) => a.p.name.localeCompare(b.p.name));
  const key = "why-jobs-failed-at-random";
  const legend = `<ul class="legend cause-legend">${CAUSES.map((label, i) =>
    `<li><button type="button" class="pick${only >= 0 && only !== i ? " off" : ""}" data-cause="${CAUSE_KEYS[i]}" data-key="cause:${CAUSE_KEYS[i]}" ` +
    `aria-pressed="${only === i}"><span class="key c${i}" aria-hidden="true"></span>${label}</button></li>`).join("")}</ul>` +
    `<p class="note cause-hint">${only >= 0 ? `Only ${CAUSES[only].toLowerCase()} is shown. Select it again to show every cause.` : "Select a cause to show it alone."}</p>`;
  const name = (label) => {
    const [, short, owner] = /^(.*) \((.*)\)$/.exec(label) ?? [null, label, ""];
    return escape(short) + (owner ? `<span class="owner"> (${escape(owner)})</span>` : "");
  };
  const rows = items.map(({ p, counts, total }) => {
    const parts = counts.map((count, i) => {
      if (only >= 0 ? i !== only : !count) return "";
      const share = count / total;
      // One failure in a few hundred would round to 0%, which reads as none.
      const shown = count && share < 0.005 ? "<1%" : percent(share, 0);
      const text = `${CAUSES[i]}: ${shown} (${number(count)})`;
      const inside = share >= CAUSE_LABEL;
      const segment = !count ? "" : `<span class="segment c${i}" style="flex-grow:${count}" title="${escape(text)}">` +
        `${inside ? `<span aria-hidden="true">${escape(shown)}</span>` : ""}</span>`;
      // Shown alone, the rest of the bar stays empty and holds the share when the part is too narrow for it.
      const rest = only < 0 ? "" : `<span class="rest" style="flex-grow:${total - count}">` +
        `${inside ? "" : `<span aria-hidden="true">${escape(shown)}</span>`}</span>`;
      return `<span class="sr">${escape(text)}. </span>${segment}${rest}`;
    }).join("");
    const mark = !focus ? "" : p.repository === focus ? " on" : " dim";
    return `<li><button type="button" class="row${mark}" data-project="${escape(p.repository)}" data-key="${key}:${escape(p.repository)}" ` +
      `aria-pressed="${p.repository === focus}"><span class="label">${name(p.name)}</span><span class="stack">${parts}</span></button></li>`;
  });
  const body = items.length ? `<ul class="bars">${rows.join("")}</ul>` : `<p class="empty">No project has logs of random failures in its last four weeks.</p>`;
  return `<figure class="chart"><figcaption><h3>Why jobs failed at random in the last four weeks</h3></figcaption>${body}${legend}</figure>`;
}

// The test that failed at random most often in each project, or the top ten of one project, as in Power BI.
function failingTests(data, state, focus, when) {
  const chosen = state.project || focus;
  const rows = (data.failingTests ?? []).map(([project, test, failed, pulls, last]) => ({ p: data.projects[project], test, failed, pulls, last }))
    .filter(({ p }) => !state.project || p.repository === state.project);
  const shown = chosen
    ? rows.filter(({ p }) => p.repository === chosen)
    : rows.filter((row, i) => !i || rows[i - 1].p !== row.p).sort((a, b) => b.failed - a.failed || a.p.name.localeCompare(b.p.name));
  const hint = chosen ? "" : " Select a project for its top ten.";
  return table("Tests that failed at random most often in the last four weeks", ["Project", "Test", "Failed runs", "Pull requests", "Last failed"],
    shown.map(({ p, test, failed, pulls, last }) => ({ project: p.repository,
      cells: [escape(p.name), `<code class="wrap">${escape(test)}</code>`, number(failed), number(pulls), when.label(last)] })),
    { numeric: [2, 3], focus: state.project ? "" : focus,
      empty: "No test failed at random in 5 runs of 3 pull requests in the last four weeks.",
      note: `<p class="note">Runs in which the test failed and the job later passed on the same commit. A test is listed after 5 runs of 3 pull requests, and the recommendations name it only if it also failed in the last week of the data. Next.js names the file of the test.${hint}</p>` });
}

function random(data, state, projects, focus, when) {
  const order = projects.filter((p) => p.randomShare !== null).sort(by("randomShare"));
  const noLogs = data.projects.filter((p, index) => (!state.project || p.repository === state.project) &&
    (data.causes ?? []).some(([project]) => project === index) && (data.causes ?? []).every(([project, c]) => project !== index || c >= CAUSES.length));
  const noLogsText = noLogs.length ? ` ${noLogs.map((p) => p.name).join(" and ")} ${noLogs.length > 1 ? "have" : "has"} no logs left, so ${noLogs.length > 1 ? "they have" : "it has"} no causes.` : "";
  return `
<section id="random" aria-labelledby="random-title">
<h2 id="random-title">Random failures</h2>
<p>A job failed at random if it later passed in a rerun of the same commit. Jobs with a median time under a minute are left out.</p>
<div class="grid">
<div class="panel">${bars("Job failures that passed on the same commit", order.map((p) => ({ project: p.repository, label: p.name, values: [p.randomShare], texts: [percent(p.randomShare, 0)] })), ["Passed on the same commit"], { top: 1, focus })}</div>
<div class="panel">${causes(data, state, focus)}</div>
</div>
<div class="panel">${table("Random failures by project", ["Project", "Job failures that ran again", "Passed on the same commit", "Share"], order.map((p) => ({ project: p.repository, cells: [escape(p.name), number(p.failuresRunAgain), number(p.passedLater), percent(p.randomShare, 0)] })), { numeric: [1, 2, 3], focus })}</div>
<div class="panel">${table("Job with the most random failures in each project", ["Project", "Job", "Failed and ran again", "Then passed"], order.map((p) => ({ project: p.repository, cells: [escape(p.name), `<code>${escape(p.topJob.name)}</code>`, number(p.topJob.failed), number(p.topJob.passed)] })), { numeric: [2, 3], focus })}</div>
<div class="panel">${failingTests(data, state, focus, when)}</div>
<p class="note">The causes and the tests come from the logs of the last four weeks of each project, so the date filter does not change them. A share of the causes counts only the failures whose log could still be read.${escape(noLogsText)}</p>
</section>`;
}

// The projects of Microsoft, Meta, and Google open the columns of cards.
const FIRST_CARDS = ["microsoft/vscode", "pytorch/pytorch", "angular/angular"];
const CARD_GAP = 16;

// The number of columns of cards: three on a wide screen, as at 100% zoom on a laptop, two at 110% or on a tablet.
export const cardColumns = (wide, medium) => (wide ? 3 : medium ? 2 : 1);
const CARD_QUERIES = ["(min-width: 1200px)", "(min-width: 700px)"];

// Put the cards in columns of about the same height. The projects of Microsoft, Meta, and Google open the columns.
// The other cards are shared between the columns so that the tallest column is as short as possible, and then so that
// the columns end at about the same height. In each column the more important card comes first. Each card is
// { repository, name, height, importance }, and a lower importance is more important.
export function arrangeCards(cards, n) {
  const rank = (card) => FIRST_CARDS.indexOf(card.repository);
  const first = cards.filter((card) => rank(card) >= 0).sort((a, b) => rank(a) - rank(b));
  const rest = cards.filter((card) => rank(card) < 0)
    .sort((a, b) => b.height - a.height || a.name.toLowerCase().localeCompare(b.name.toLowerCase()));
  const columns = Array.from({ length: n }, () => []);
  const height = (column) => column.reduce((total, card) => total + card.height + CARD_GAP, 0);
  const shortest = (list) => list.reduce((best, column) => (height(column) < height(best) ? column : best));
  first.forEach((card, i) => (i < n ? columns[i] : shortest(columns)).push(card));
  const base = columns.map(height);
  // Try every way to share the other cards between the columns, up to ten cards over three columns.
  let best = null;
  if (n > 1 && n ** rest.length <= 60000) {
    for (let code = 0; code < n ** rest.length; code++) {
      const sums = [...base];
      for (let i = 0, c = code; i < rest.length; i++, c = Math.floor(c / n)) sums[c % n] += rest[i].height + CARD_GAP;
      const score = [Math.max(...sums), Math.max(...sums) - Math.min(...sums)];
      if (!best || score[0] < best.score[0] || (score[0] === best.score[0] && score[1] < best.score[1])) best = { code, score };
    }
    for (let i = 0, c = best.code; i < rest.length; i++, c = Math.floor(c / n)) columns[c % n].push(rest[i]);
  } else {
    for (const card of rest) shortest(columns).push(card);
  }
  const order = (card) => (rank(card) >= 0 ? rank(card) - FIRST_CARDS.length : card.importance);
  for (const column of columns) column.sort((a, b) => order(a) - order(b));
  return columns;
}

// The order of importance of the other projects: a job to fix first, then more recommendations, then more failed runs.
function importance(data) {
  const failed = data.projects.map(() => 0);
  for (const i of data.failed.project) failed[i]++;
  const facts = data.projects.map((p, i) => {
    const items = data.recommendations.filter((r) => r.repository === p.repository);
    return { repository: p.repository, fix: items.some((r) => r.recommendation.startsWith("Fix")), count: items.length, failed: failed[i] };
  });
  facts.sort((a, b) => b.fix - a.fix || b.count - a.count || b.failed - a.failed || a.repository.localeCompare(b.repository));
  return new Map(facts.map((f, i) => [f.repository, i]));
}

// Without a browser the height of a card is a guess from its text. The page measures the cards and arranges them again.
function guessHeight(items) {
  const lines = (text, perLine) => Math.max(1, Math.ceil(text.length / perLine));
  return 88 + items.reduce((total, r) => total + 14 + 21 * lines(`${r.recommendation}.`, 34) + 20 * lines(r.reason, 40), 0);
}

// The filters do not change the recommendations, so this page has none and always shows every project.
function advice(data) {
  const rank = importance(data);
  const cards = data.projects.map((p) => {
    const items = data.recommendations.filter((r) => r.repository === p.repository);
    const list = items.length
      ? `<ol class="advice">${items.map((r) => `<li><strong>${escape(r.recommendation)}.</strong> <span>${escape(r.reason)}</span></li>`).join("")}</ol>`
      : "<p>No rule gives a recommendation for this project.</p>";
    const html = `<article class="card" data-repository="${escape(p.repository)}" data-importance="${rank.get(p.repository)}"><h3>${escape(p.name)}</h3>${list}<p class="links"><a href="${data.numbers}${p.slug}.md">See numbers<span class="sr"> for ${escape(p.name)}</span> ↗</a></p></article>`;
    return { repository: p.repository, name: p.name, height: guessHeight(items), importance: rank.get(p.repository), html };
  });
  const columns = arrangeCards(cards, cardColumns(true, true));
  return `
<section id="recommendations" aria-labelledby="advice-title">
<h2 id="advice-title">What should each project do?</h2>
<p>The same rules apply to every project, and each card lists its recommendations in the order to do them. Each needs at least 25 cases, except for a test to fix or a job to start with.</p>
<div class="cards" style="--columns: ${columns.length}">${columns.map((column) => `<div class="card-column">${column.map((card) => card.html).join("")}</div>`).join("")}</div>
<p class="note">Costs are estimates at GitHub list prices from December 3, 2026, over all weeks of the data. The causes and the tests of random failures cover the last four weeks, unless a card gives other dates.</p>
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
        f.recovered[i] ? "Turned green" : "Still failed", f.seconds_to_green[i] !== null ? duration(f.seconds_to_green[i] / 60) : dash],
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
  const when = dates(data);
  const focus = projects.some((p) => p.repository === state.focus) ? state.focus : "";
  if (!projects.length) return `<p class="empty big">No failed runs match the filters. <button type="button" class="more" data-clear data-key="clear">Clear filters</button></p>`;
  return results(projects, focus) + costs(data, projects, focus) + overTime(data, state, focus) + random(data, state, projects, focus, when) + advice(data) +
    evidence(data, { ...state, focus }, projects, when);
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

// The projects whose data ends before the cost month, so they have no costs.
function withoutCosts(data) {
  const names = data.projects.filter((p) => !p.hasCostMonth).map((p) => p.name);
  if (!names.length) return "";
  return ` ${names.join(" and ")} ${names.length > 1 ? "have" : "has"} no data for that month.`;
}

// When the projects do not all start on the same day, name the ones that start apart from most of them.
function starts(data, when) {
  const groups = new Map();
  for (const p of data.projects) groups.set(p.first, [...(groups.get(p.first) ?? []), p.name]);
  if (groups.size < 2) return "";
  const [usual, ...apart] = [...groups].sort((a, b) => b[1].length - a[1].length || a[0] - b[0]);
  const list = (names) => (names.length > 1 ? `${names.slice(0, -1).join(", ")} and ${names.at(-1)} start` : `${names[0]} starts`);
  return `${apart.map(([day, names]) => `${list(names)} on ${when.label(day)}`).join(", ")}, the other projects on ${when.label(usual[0])}.`;
}

export function render(data, state = initialState(data)) {
  const when = dates(data);
  return `
<section class="hero" aria-labelledby="title">
<h1 id="title">Do CI reruns help?</h1>
<p class="lead">How often does a rerun turn a failed pull request run green, and what does it cost? I measured it in ten open-source projects, including VS Code (Microsoft), PyTorch (Meta), and Angular (Google).</p>
<p class="subtitle">Runs from ${when.label(0)} to ${when.label(data.days - 1)}, ${when.date(data.days - 1).getUTCFullYear()}, updated every week · ${escape([starts(data, when), ...data.projects.map((p) => p.sample)].filter(Boolean).join(" "))}</p>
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
  if (query.get("measure") in MEASURES) state.metric = query.get("measure");
  if (CAUSE_KEYS.includes(query.get("cause"))) state.cause = query.get("cause");
  return state;
}

function writeState(data, state) {
  const query = new URLSearchParams();
  if (state.project) query.set("project", state.project);
  if (state.focus) query.set("focus", state.focus);
  if (state.from !== 0) query.set("from", state.from);
  if (state.to !== data.days - 1) query.set("to", state.to);
  if (state.metric !== "rerun") query.set("measure", state.metric);
  if (state.cause) query.set("cause", state.cause);
  const search = query.toString();
  history.replaceState(null, "", `${location.pathname}${search ? `?${search}` : ""}${location.hash}`);
}

// One page at a time, like the pages of the Power BI report. The address keeps the page, so Back and links work.
// Without JavaScript they all stay on one long page.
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

// Arrange the cards by their real heights, in as many columns as the screen has room for. Cards in different columns
// have the same width, so their heights do not depend on the column they are in.
function balanceCards(report) {
  const box = report.querySelector(".cards");
  if (!box?.offsetWidth) return;
  const n = cardColumns(...CARD_QUERIES.map((query) => matchMedia(query).matches));
  const place = (columns) => {
    const now = [...box.children].map((column) => [...column.children]);
    if (now.length === columns.length && now.every((list, i) => list.length === columns[i].length && list.every((card, j) => card === columns[i][j]))) return;
    box.style.setProperty("--columns", columns.length);
    box.replaceChildren(...columns.map((list) => {
      const column = document.createElement("div");
      column.className = "card-column";
      column.append(...list);
      return column;
    }));
  };
  const nodes = [...box.querySelectorAll(".card")];
  if (box.children.length !== n) place(Array.from({ length: n }, (_, i) => nodes.filter((_, j) => j % n === i)));
  const cards = nodes.map((node) => ({ node, repository: node.dataset.repository, name: node.querySelector("h3").textContent,
    height: node.offsetHeight, importance: Number(node.dataset.importance) }));
  place(arrangeCards(cards, n).map((column) => column.map((card) => card.node)));
}

async function start() {
  pages();
  const data = unpack(await (await fetch(`data.json?v=${document.documentElement.dataset.version}`)).json());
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
    balanceCards(report);
    if (key) report.querySelector(`[data-key="${CSS.escape(key)}"]`)?.focus();
  };
  // The report changes size when another page opens or the window changes, so the cards may need other columns.
  new ResizeObserver(() => balanceCards(report)).observe(report);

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
  // Clearing the filters keeps the measure of the trend.
  const clear = () => {
    state = { ...initialState(data), metric: state.metric };
    update();
  };
  control("filter-clear").addEventListener("click", clear);
  report.addEventListener("click", (event) => {
    const target = event.target.closest("[data-project], [data-more], [data-clear], [data-metric], [data-cause]");
    if (!target) return;
    if (target.hasAttribute("data-clear")) return clear();
    if (target.hasAttribute("data-metric")) state = { ...state, metric: target.dataset.metric };
    else if (target.hasAttribute("data-cause")) state = { ...state, cause: state.cause === target.dataset.cause ? "" : target.dataset.cause };
    else if (target.hasAttribute("data-more")) state = { ...state, show: state.show + PAGE };
    else state = { ...state, focus: state.focus === target.dataset.project ? "" : target.dataset.project, show: PAGE };
    update();
  });
  report.addEventListener("pointerover", (event) => {
    const hit = event.target.closest(".t-hit");
    const box = event.target.closest(".trend-box");
    if (!box) return;
    const tip = box.querySelector(".trend-tip");
    const cross = box.querySelector(".t-cross");
    if (!hit) {
      tip.hidden = true;
      cross.setAttribute("visibility", "hidden");
      return;
    }
    tip.innerHTML = trendTips.get(hit.dataset.tip) ?? "";
    tip.hidden = false;
    cross.setAttribute("x1", hit.dataset.x);
    cross.setAttribute("x2", hit.dataset.x);
    cross.setAttribute("visibility", "visible");
    // The tooltip sits beside the month, on the side with more room.
    const area = box.getBoundingClientRect();
    const at = hit.getBoundingClientRect();
    const middle = at.left + at.width / 2 - area.left;
    const room = area.width - middle;
    tip.style.left = `${room > tip.offsetWidth + 16 ? middle + 12 : Math.max(0, middle - tip.offsetWidth - 12)}px`;
  });
  report.addEventListener("pointerout", (event) => {
    const box = event.target.closest(".trend-box");
    if (!box || box.contains(event.relatedTarget)) return;
    box.querySelector(".trend-tip").hidden = true;
    box.querySelector(".t-cross").setAttribute("visibility", "hidden");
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
