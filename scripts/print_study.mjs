// Prints the write-up to PDF in Chromium, from the same page that GitHub Pages serves, so the PDF and the page show
// the same text and numbers. The Pages workflow runs it before it publishes the site, and the PDF is not kept in git,
// because a PDF changes with every print and cannot be compared line by line.
//
//   node scripts/print_study.mjs          prints site/study.html to site/study.pdf
//   node scripts/print_study.mjs --draft  prints the draft in data/local/site-draft, with the sections that wait for data
import { existsSync } from "node:fs";
import { join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium } from "@playwright/test";

const draft = process.argv.includes("--draft");
const folder = resolve(draft ? "data/local/site-draft" : "site");
// Each page with its PDF and the rights line in the footer of every page, in the language of the page.
const pages = [["study.html", "study.pdf", "All rights reserved."],
  [join("pl", "study.html"), join("pl", "study.pdf"), "Wszelkie prawa zastrzeżone."]]
  .filter(([page]) => existsSync(join(folder, page)));
if (!pages.length) {
  console.log(`No write-up in ${folder}, so there is nothing to print`);
  process.exit(0);
}

const browser = await chromium.launch();
try {
  const page = await browser.newPage();
  await page.emulateMedia({ media: "print", colorScheme: "light" });
  for (const [html, pdf, rights] of pages) {
    await page.goto(pathToFileURL(join(folder, html)).href, { waitUntil: "load" });
    if (!draft && await page.locator("[data-pending]").count()) throw new Error(`${html} has a section that waits for data`);
    await page.pdf({
      path: join(folder, pdf),
      preferCSSPageSize: true,
      printBackground: true,
      tagged: true,
      outline: true,
      displayHeaderFooter: true,
      headerTemplate: "<span></span>",
      footerTemplate: '<div style="width:100%;font:8px sans-serif;color:#555;text-align:center">'
        + `© 2026 Danylo Rohoza (DanR-ghub). ${rights} · `
        + '<span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    });
    console.log(`Printed ${html} to ${pdf}`);
  }
} finally {
  await browser.close();
}
