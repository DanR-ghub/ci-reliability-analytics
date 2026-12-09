// Prints the write-up to PDF in Chromium, from the same page that GitHub Pages serves, so the PDF and the page show
// the same text and numbers. It also draws preview.png, the picture a shared link shows, from the first figure of the
// write-up. The Pages workflow runs it before it publishes the site. The PDFs and the picture are not kept in git,
// because they change with every print and cannot be compared line by line.
//
//   node scripts/print_study.mjs          prints site/study.html to site/study.pdf, and so on, and draws site/preview.png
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
  await drawPreview(browser);
} finally {
  await browser.close();
}

// The picture of a shared link: the title of the study and its first figure, the recovery of each project, on a card
// of 1200 by 630 pixels in the dark theme of the site.
async function drawPreview(browser) {
  const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
  await page.emulateMedia({ media: "screen", colorScheme: "dark" });
  await page.goto(pathToFileURL(join(folder, "study.html")).href, { waitUntil: "load" });
  await page.evaluate(() => {
    const figure = document.querySelector("#fig-recovery").cloneNode(true);
    figure.querySelector("figcaption")?.remove();
    figure.querySelector(".figure-data")?.remove();
    const card = document.createElement("div");
    card.className = "preview-card";
    card.innerHTML = '<p class="preview-brand"><span class="mark">CI</span> CI reliability</p>'
      + `<h1>${document.querySelector("#title").textContent}</h1>`
      + "<p class=\"preview-lead\">How often a rerun turned a failed pull request run green, in each project</p>";
    card.append(figure);
    document.documentElement.dataset.theme = "dark";
    document.body.replaceChildren(card);
  });
  await page.addStyleTag({ content: `
    body { margin: 0; background: var(--page); }
    .preview-card { box-sizing: border-box; display: flex; flex-direction: column; width: 1200px; height: 630px;
      padding: 44px 56px; background: var(--page); color: var(--ink); font-family: "Segoe UI", system-ui, sans-serif; }
    .preview-brand { display: flex; align-items: center; gap: 10px; margin: 0; font-size: 22px; font-weight: 600; }
    .preview-brand .mark { display: inline-grid; place-items: center; width: 34px; height: 34px; border-radius: 6px;
      background: #205063; color: #fff; font-size: 14px; }
    .preview-card h1 { margin: 18px 0 4px; font-size: 52px; line-height: 1.1; }
    .preview-lead { margin: 0 0 18px; color: var(--muted); font-size: 22px; }
    .preview-card figure { flex: 1; margin: 0; padding: 18px 24px; border: 1px solid var(--line); border-radius: 10px;
      background: var(--panel); font-size: 16px; }
    .preview-card .legend { display: flex; gap: 20px; margin: 0 0 10px; padding: 0; list-style: none; color: var(--muted); }
    .preview-card .hchart li { grid-template-columns: 13rem 1fr 11rem; }
    .preview-card .hchart .label, .preview-card .hchart .value { font-size: 16px; }
    .preview-card .hchart { gap: 4px; }
    .preview-card .hchart .track { height: 23px; }` });
  await page.screenshot({ path: join(folder, "preview.png") });
  await page.close();
  console.log("Drew preview.png");
}
