// A page that fails the test on any JavaScript error, console error, or file of the site that does not load.
import AxeBuilder from "@axe-core/playwright";
import { test as base, expect } from "@playwright/test";

export const test = base.extend({
  page: async ({ page, baseURL }, use) => {
    const problems = [];
    page.on("pageerror", (error) => problems.push(`JavaScript error: ${error.message}`));
    page.on("console", (message) => {
      if (message.type() === "error") problems.push(`Console error: ${message.text()}`);
    });
    page.on("requestfailed", (request) => problems.push(`Not loaded: ${request.url()}`));
    page.on("response", (response) => {
      if (response.url().startsWith(baseURL) && response.status() >= 400) {
        problems.push(`HTTP ${response.status()}: ${response.url()}`);
      }
    });
    await use(page);
    expect(problems, "The page reported problems").toEqual([]);
  },
});

export { expect };

// WCAG 2.2 A and AA, the level that most accessibility laws ask for.
export async function accessibilityProblems(page, include) {
  let builder = new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]);
  if (include) builder = builder.include(include);
  const { violations } = await builder.analyze();
  return violations.map((rule) => ({
    rule: rule.id,
    impact: rule.impact,
    help: rule.help,
    where: rule.nodes.slice(0, 3).map((node) => node.target.join(" ")),
  }));
}
