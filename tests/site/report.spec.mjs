import { readFileSync } from "node:fs";

import { accessibilityProblems, expect, test } from "./fixtures.mjs";

const PAGES = ["results", "cost", "random", "recommendations", "runs"];
const PROJECTS = JSON.parse(readFileSync(new URL("../../site/data.json", import.meta.url), "utf-8")).projects;

// The report is ready when data.json has loaded and the filters are shown.
async function open(page, address) {
  await page.goto(address);
  await expect(page.locator("#filters")).toBeVisible();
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
  // The recommendations use all the data, so the list of runs shows whether the filter works.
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
  await expect(page).toHaveURL(/#random$/);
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

test.describe("without JavaScript", () => {
  test.use({ javaScriptEnabled: false });

  test("the whole report is still one readable page", async ({ page }) => {
    await page.goto("index.html");
    for (const id of PAGES.slice(1)) await expect(page.locator(`#${id}`)).toBeVisible();
  });
});
