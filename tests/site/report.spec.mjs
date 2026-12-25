import { readFileSync } from "node:fs";

import { accessibilityProblems, expect, test } from "./fixtures.mjs";

const PAGES = ["results", "cost", "trend", "random", "recommendations", "runs"];
const PROJECTS = JSON.parse(readFileSync(new URL("../../site/data.json", import.meta.url), "utf-8")).projects;

// The report is ready when data.json has loaded and the filters are on. The Recommendations page does not show them.
async function open(page, address) {
  await page.goto(address);
  await expect(page.locator("#filters:not([hidden])")).toBeAttached();
  await expect(page.locator("#report [data-project]").first()).toBeAttached();
}

for (const id of PAGES) {
  test(`page ${id} has no accessibility problems in either theme`, async ({ page }) => {
    await open(page, `index.html#${id}`);
    await expect(page.locator(`.side a[data-page="${id}"]`)).toHaveAttribute("aria-current", "page");
    expect(await accessibilityProblems(page)).toEqual([]);
    await page.locator(".theme").click();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    expect(await accessibilityProblems(page)).toEqual([]);
  });
}

test("the filters and the highlight change the report and the address", async ({ page }) => {
  await open(page, "index.html");
  const report = page.locator("#report");
  const status = page.locator("#filter-status");

  await page.locator("#filter-project").selectOption("microsoft/vscode");
  await expect(page).toHaveURL(/project=microsoft%2Fvscode/);
  // The list of runs shows whether the filter works.
  const projects = await report.locator("#runs tbody th[scope=row]").allTextContents();
  expect(projects.length).toBeGreaterThan(0);
  expect(new Set(projects)).toEqual(new Set(["VS Code (Microsoft)"]));

  await page.locator("#filter-project").selectOption("");
  const months = await page.locator("#filter-to option").count();
  await page.locator("#filter-to").selectOption({ index: months - 2 });
  await expect(page).toHaveURL(/to=\d+/);

  const project = report.locator("[data-project]").first();
  const name = await project.getAttribute("data-project");
  await project.click();
  await expect(status).toContainText("is highlighted");
  await expect(page).toHaveURL(new RegExp(`focus=${encodeURIComponent(name)}`));
  await page.keyboard.press("Escape");
  await expect(status).toHaveText("");

  await page.locator("#filter-clear").click();
  await expect(page).toHaveURL(/index\.html$/);
});

test("the length of every bar matches its value", async ({ page }) => {
  for (const id of ["results", "cost", "random"]) {
    await open(page, `index.html#${id}`);
    const charts = await page.locator(".bars:visible:has(.fill)").evaluateAll((lists) => lists.map((list) => ({
      // The length of a full bar, from each bar long enough to measure. The longest bars must not shrink to make room.
      full: [...list.querySelectorAll(".fill")].filter((fill) => parseFloat(fill.style.width) > 20)
        .map((fill) => fill.getBoundingClientRect().width / parseFloat(fill.style.width) * 100),
      outside: [...list.querySelectorAll(".value")]
        .filter((value) => value.getBoundingClientRect().right > list.getBoundingClientRect().right + 0.5).length,
    })));
    expect(charts.length).toBeGreaterThan(0);
    for (const { full, outside } of charts) {
      expect(Math.max(...full) / Math.min(...full)).toBeLessThan(1.02);
      expect(outside).toBe(0);
    }
  }
});

test("the recommendations show every project and have no filters", async ({ page }) => {
  await open(page, "index.html?project=netty%2Fnetty&focus=netty%2Fnetty#recommendations");
  await expect(page.locator("#filters")).toBeHidden();
  await expect(page.locator("#recommendations .card")).toHaveCount(PROJECTS.length);
  // The other pages keep the filter.
  await page.goto("index.html?project=netty%2Fnetty#runs");
  await expect(page.locator("#filters")).toBeVisible();
  await expect(page.locator("#filter-project")).toHaveValue("netty/netty");
});

test("the list of runs shows more on request and links to GitHub", async ({ page }) => {
  await open(page, "index.html#runs");
  const runs = page.locator("#runs a[href^='https://github.com/'][href*='/actions/runs/']");
  const before = await runs.count();
  expect(before).toBeGreaterThan(0);
  await page.locator("#report [data-more]").first().click();
  await expect.poll(() => runs.count()).toBeGreaterThan(before);
});

test("the pages open from the menu and from the links at the bottom", async ({ page, isMobile }) => {
  await open(page, "index.html");
  if (isMobile) {
    await page.locator(".menu").click();
    await expect(page.locator(".menu")).toHaveAttribute("aria-expanded", "true");
  }
  await page.locator(".side a[data-page='cost']").click();
  await expect(page).toHaveURL(/#cost$/);
  await expect(page.locator("#cost h2").first()).toBeFocused();
  await page.locator("#pager a[rel='next']").click();
  await expect(page).toHaveURL(/#trend$/);
});

test("the trend shows one line per project, the measure that was picked, and the notes", async ({ page }) => {
  await open(page, "index.html#trend");
  const trend = page.locator("#trend");
  // Two charts, the measure and the cost of each complete month, start in the month in which every project has data.
  await expect(trend.locator("svg.trend")).toHaveCount(2);
  await expect(trend.locator(".t-series:not(.p-key)")).toHaveCount(PROJECTS.length * 2);
  await expect(trend.locator("#trend-chart-title")).toHaveText("Share of failed runs that were rerun, by month");
  await expect(trend.locator("#cost-chart-title")).toHaveText("Estimated cost of reruns, by month");
  for (const chart of await trend.locator("svg.trend").all()) {
    await expect(chart.locator("text.t-tick[text-anchor='middle']").first()).toHaveText("Jun ’26");
  }
  // Every month of every project is a row of the table, and every note links to its source.
  const months = await trend.locator("table tbody tr").count();
  expect(months).toBeGreaterThan(PROJECTS.length * 2);
  await expect(trend.locator(".trend-notes a[href^='https://github.com/']")).toHaveCount(await trend.locator(".trend-notes li").count());

  // The table shows about ten rows and scrolls the rest under its header.
  const table = trend.locator(".scroll.limited");
  expect(await table.evaluate((element) => element.scrollHeight > element.clientHeight)).toBe(true);
  await table.evaluate((element) => { element.scrollTop = 300; });
  const offset = await table.evaluate((element) =>
    element.querySelector("thead th").getBoundingClientRect().top - element.getBoundingClientRect().top);
  expect(Math.abs(offset)).toBeLessThan(2);

  // A month shows every project in the tooltip, and the legend highlights one line.
  const [rates, costs] = await trend.locator(".trend-box").all();
  await rates.locator(".t-hit").nth(3).hover({ force: true });
  await expect(rates.locator(".trend-tip")).toBeVisible();
  await expect(rates.locator(".trend-tip li").first()).toBeVisible();
  await costs.locator(".t-hit").nth(3).hover({ force: true });
  await expect(costs.locator(".trend-tip")).toBeVisible();
  await expect(costs.locator(".trend-tip li").first()).toContainText("$");
  await trend.locator(".trend-projects [data-project='moby/moby']").click();
  await expect(trend.locator(".t-series.on")).toHaveCount(2);
  await page.keyboard.press("Escape");

  await trend.locator("[data-metric='cost']").click();
  await expect(page).toHaveURL(/measure=cost/);
  await expect(trend.locator("[data-metric='cost']")).toHaveAttribute("aria-pressed", "true");
  await expect(trend.locator("#trend-chart-title")).toHaveText("Cost of the reruns per failed run that turned green, by month");

  await page.locator("#filter-project").selectOption("netty/netty");
  await expect(trend.locator(".t-series:not(.p-key)")).toHaveCount(2);
  await expect(trend.locator("table tbody th[scope=row]").first()).toHaveText("Netty");
  // Clearing the filters keeps the measure.
  await page.locator("#filter-clear").click();
  await expect(trend.locator(".t-series:not(.p-key)")).toHaveCount(PROJECTS.length * 2);
  await expect(page).toHaveURL(/measure=cost/);
});

// A laptop at 125% scale has about 1250 px beside the tabs of the browser at 100% zoom, and about 1140 px at 110%.
test("the cards and the charts over time fit the width of the screen", async ({ page, isMobile }) => {
  test.skip(isMobile, "A phone has one column.");
  const columns = async () => page.locator("#recommendations .card-column").evaluateAll((list) =>
    list.map((column) => ({
      height: column.getBoundingClientRect().height,
      projects: [...column.querySelectorAll(".card")].map((card) => card.dataset.repository),
      importance: [...column.querySelectorAll(".card")].map((card) => Number(card.dataset.importance)),
    })));
  const sideBySide = async () => {
    const [first, second] = await page.locator(".trend-figure").evaluateAll((list) => list.map((figure) => figure.getBoundingClientRect().top));
    return first === second;
  };

  await page.setViewportSize({ width: 1250, height: 900 });
  await open(page, "index.html#recommendations");
  await expect(page.locator("#recommendations .card-column")).toHaveCount(3);
  const three = await columns();
  // Microsoft, Meta, and Google open the columns, and the columns end at about the same height.
  expect(three.map((column) => column.projects[0])).toEqual(["microsoft/vscode", "pytorch/pytorch", "angular/angular"]);
  const heights = three.map((column) => column.height);
  expect(Math.max(...heights) - Math.min(...heights)).toBeLessThan(120);
  // Under them, the more important card is higher, and the least important one ends a column.
  for (const column of three) expect(column.importance.slice(1)).toEqual([...column.importance.slice(1)].sort((a, b) => a - b));
  const last = Math.max(...three.flatMap((column) => column.importance));
  expect(three.some((column) => column.importance.at(-1) === last)).toBe(true);
  await page.goto("index.html#trend");
  expect(await sideBySide()).toBe(true);
  for (const scroll of await page.locator(".trend-scroll").all()) {
    expect(await scroll.evaluate((element) => element.scrollWidth <= element.clientWidth)).toBe(true);
  }

  await page.setViewportSize({ width: 1140, height: 900 });
  await expect.poll(sideBySide).toBe(false);
  await page.goto("index.html#recommendations");
  await expect(page.locator("#recommendations .card-column")).toHaveCount(2);
  expect((await columns()).map((column) => column.projects[0])).toEqual(["microsoft/vscode", "pytorch/pytorch"]);
});

test("a shared address opens the same page, filter, and highlight", async ({ page }) => {
  await open(page, "index.html?project=python%2Fcpython&focus=python%2Fcpython#cost");
  await expect(page.locator("#filter-project")).toHaveValue("python/cpython");
  await expect(page.locator("#filter-status")).toContainText("CPython is highlighted");
  await expect(page.locator(".side a[data-page='cost']")).toHaveAttribute("aria-current", "page");
});

for (const project of PROJECTS) {
  test(`the page of ${project.name} loads and has no accessibility problems`, async ({ page }) => {
    // The largest page lists thousands of runs, which takes axe a while.
    test.setTimeout(120_000);
    await page.goto(`runs/${project.slug}.html`);
    await expect(page.locator("main")).toBeVisible();
    expect(await accessibilityProblems(page)).toEqual([]);
  });
}

test("the full study has no accessibility problems in either theme and is linked from the report", async ({ page, isMobile }) => {
  await open(page, "index.html#results");
  if (isMobile) await page.locator(".menu").click();
  await page.locator(".study-link").click();
  await expect(page).toHaveURL(/study\.html$/);
  await expect(page.locator("h1")).toHaveText("Do CI reruns help?");
  // Every section of the contents is on the page.
  for (const link of await page.locator("nav.toc a[href^='#']").all()) {
    await expect(page.locator(await link.getAttribute("href"))).toBeAttached();
  }
  expect(await accessibilityProblems(page)).toEqual([]);
  await page.locator(".theme").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  expect(await accessibilityProblems(page)).toEqual([]);
});

test("the language switch opens the same section of the study in Polish and back", async ({ page }) => {
  await page.goto("study.html#over-time");
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
  await page.locator(".lang").click();
  await expect(page).toHaveURL(/pl\/study\.html#over-time$/);
  await expect(page.locator("html")).toHaveAttribute("lang", "pl");
  await expect(page.locator("h1")).toHaveText("Czy ponowne uruchamianie CI pomaga?");
  await page.locator(".lang").click();
  await expect(page).toHaveURL(/\/study\.html#over-time$/);
  await expect(page.locator("html")).toHaveAttribute("lang", "en");
});

test("the language switch stays small and next to the theme switch at every width", async ({ page }) => {
  for (const address of ["study.html", "pl/study.html"]) {
    await page.goto(address);
    for (const width of [360, 412, 480, 600, 640, 641, 768, 900, 901, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      const [language, theme] = await Promise.all([".lang", ".theme"].map((name) => page.locator(name).boundingBox()));
      expect(language.width, `${address} at ${width}`).toBeLessThan(60);
      expect(theme.x - language.x - language.width, `${address} at ${width}`).toBeLessThanOrEqual(16);
      expect(language.x + language.width, `${address} at ${width}`).toBeLessThanOrEqual(theme.x);
    }
  }
});

test("the study fits a narrow phone", async ({ page }) => {
  await page.setViewportSize({ width: 320, height: 700 });
  for (const address of ["study.html", "pl/study.html"]) {
    await page.goto(address);
    // A long name of a test must break instead of making the page wider than the screen.
    expect(await page.evaluate(() => document.documentElement.scrollWidth), address).toBeLessThanOrEqual(320);
  }
});

test("the Polish study has no accessibility problems in either theme and links back to the report", async ({ page, isMobile }) => {
  await page.goto("pl/study.html");
  for (const link of await page.locator("nav.toc a[href^='#']").all()) {
    await expect(page.locator(await link.getAttribute("href"))).toBeAttached();
  }
  expect(await accessibilityProblems(page)).toEqual([]);
  await page.locator(".theme").click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  expect(await accessibilityProblems(page)).toEqual([]);
  if (isMobile) await page.locator(".menu").click();
  // The way back to the report is the last link of the contents, where the report has the link to the study.
  await expect(page.locator("nav.toc a").last()).toHaveClass(/study-link/);
  await page.locator("nav.toc a.study-link").click();
  await expect(page).toHaveURL(/\/index\.html$/);
});

test("the numbers on the axes of the study do not cover each other", async ({ page }) => {
  for (const address of ["study.html", "pl/study.html"]) {
    await page.goto(address);
    const covered = await page.locator(".hchart").evaluateAll((charts) => charts.filter((chart) => {
      const places = [...chart.querySelectorAll(".ticks span")].map((tick) => tick.getBoundingClientRect());
      return places.some((place, i) => i > 0 && place.left < places[i - 1].right);
    }).map((chart) => chart.closest("figure").id));
    expect(covered, address).toEqual([]);
  }
});

test("every table of the study fits on the printed page", async ({ page }) => {
  // The width between the margins of an A4 page in style.css, 180 mm, at 96 pixels an inch.
  await page.setViewportSize({ width: 680, height: 960 });
  await page.emulateMedia({ media: "print" });
  for (const address of ["study.html", "pl/study.html"]) {
    await page.goto(address);
    const cut = await page.locator(".paper figure.table .scroll").evaluateAll((tables) => tables
      .filter((table) => table.scrollWidth > table.clientWidth).map((table) => table.closest("figure").id));
    expect(cut, address).toEqual([]);
  }
});

test.describe("without JavaScript", () => {
  test.use({ javaScriptEnabled: false });

  test("the whole report is still one readable page", async ({ page }) => {
    await page.goto("index.html");
    for (const id of PAGES.slice(1)) await expect(page.locator(`#${id}`)).toBeVisible();
  });
});
