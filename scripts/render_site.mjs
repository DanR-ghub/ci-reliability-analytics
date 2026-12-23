// Run the browser report in Node.js.
// node scripts/render_site.mjs site/data.json          prints the first view of index.html
// node scripts/render_site.mjs site/data.json numbers  prints the numbers of each project as JSON, to check them
// node scripts/render_site.mjs site/data.json months   prints the numbers of each project and month as JSON
import { readFileSync } from "node:fs";
import { bounds, compute, initialState, months, render, unpack } from "../site/app.js";

const data = unpack(JSON.parse(readFileSync(process.argv[2], "utf-8")));
const state = initialState(data);
if (process.argv[3] === "numbers") {
  const rows = compute(data, state).map((p) => ({
    repository: p.repository, workflow_runs: p.workflowRuns, failed_runs: p.failed, rerun_runs: p.rerun,
    recovered_runs: p.green, recovery_interval: bounds(p.green, p.rerun, p.fewerRuns), minutes_to_green: p.minutesToGreen,
    recovery_after_person: p.afterPerson, recovery_after_bot: p.afterBot,
    first_rerun_success: p.firstSuccess, second_rerun_success: p.secondSuccess,
    reruns: p.reruns, cost_usd: p.cost, cost_per_green_run: p.costPerGreenRun,
    priced_hours: p.pricedHours, own_machine_hours: p.ownHours,
    job_failures_run_again: p.failuresRunAgain, random_failures: p.passedLater,
    repeated_jobs: p.repeatedJobs.slice(0, 10).map((job) => [job.name, job.count, p.partialReruns]),
  }));
  process.stdout.write(`${JSON.stringify(rows)}\n`);
} else if (process.argv[3] === "months") {
  const rows = months(data).map((m) => ({
    repository: data.projects[m.project].repository, month: m.key, weeks: m.weeks, weeks_in_month: m.weeksInMonth,
    status: m.status, workflow_runs: m.runs, failed_runs: m.failed, rerun_runs: m.rerun, recovered_runs: m.green,
    rerun_rate: m.rerunRate, recovery: m.recovery, cost_usd: m.usd, cost_per_green_run: m.costPerGreenRun,
    own_hours: m.ownHours,
  }));
  process.stdout.write(`${JSON.stringify(rows)}\n`);
} else {
  process.stdout.write(`${render(data, state).trim()}\n`);
}
