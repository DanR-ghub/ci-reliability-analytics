// The contents of the write-up mark the section that is being read, as the menu of the report marks its page.
// A section counts as read once its heading passes a line near the top of the screen. Without JavaScript the
// contents stay plain links.
const links = [...document.querySelectorAll(".toc a[href^='#']")];
const headings = links.map((link) => document.getElementById(decodeURIComponent(link.hash.slice(1))));
let frame = 0;

function mark() {
  frame = 0;
  const line = Math.min(innerHeight * 0.3, 160);
  let current = 0;
  headings.forEach((heading, i) => {
    if (heading && heading.getBoundingClientRect().top <= line) current = i;
  });
  // A short last section never reaches the line, so the end of the page marks it.
  if (innerHeight + scrollY >= document.documentElement.scrollHeight - 2) current = headings.length - 1;
  links.forEach((link, i) => {
    if (i === current) link.setAttribute("aria-current", "location");
    else link.removeAttribute("aria-current");
  });
}

addEventListener("scroll", () => {
  frame ||= requestAnimationFrame(mark);
}, { passive: true });
addEventListener("resize", mark);
mark();

// The switch to the other language keeps the section being read: both versions use the same anchors.
const switcher = document.querySelector(".lang");
switcher?.addEventListener("click", () => {
  switcher.href = switcher.href.split("#")[0] + location.hash;
});
