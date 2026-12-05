// Light or dark theme. The page starts dark, and this browser keeps the choice.
// It runs in <head> before the page is drawn, so a light page does not flash dark first.
const root = document.documentElement;
try {
  const saved = localStorage.getItem("theme");
  if (saved === "light" || saved === "dark") root.dataset.theme = saved;
} catch {}

document.addEventListener("DOMContentLoaded", () => {
  const button = document.querySelector(".theme");
  if (!button) return;
  const show = () => button.setAttribute("aria-pressed", String(root.dataset.theme === "dark"));
  button.hidden = false;
  show();
  button.addEventListener("click", () => {
    root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
    try {
      localStorage.setItem("theme", root.dataset.theme);
    } catch {}
    show();
  });
});
