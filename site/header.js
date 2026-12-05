// The header: the light or dark theme, and the menu of pages on a phone. It runs on every page.
// The theme is set in <head> before the page is drawn, so a light page does not flash dark first.
const root = document.documentElement;
root.classList.add("js");
try {
  const saved = localStorage.getItem("theme");
  if (saved === "light" || saved === "dark") root.dataset.theme = saved;
} catch {}

document.addEventListener("DOMContentLoaded", () => {
  // The page starts dark, and this browser keeps the choice.
  const theme = document.querySelector(".theme");
  if (theme) {
    const show = () => theme.setAttribute("aria-pressed", String(root.dataset.theme === "dark"));
    theme.hidden = false;
    show();
    theme.addEventListener("click", () => {
      root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
      try {
        localStorage.setItem("theme", root.dataset.theme);
      } catch {}
      show();
    });
  }

  // On a phone the pages open from the button on the right. A choice, Escape, or a tap outside closes the menu.
  const menu = document.querySelector(".menu");
  const pages = document.getElementById("pages");
  if (!menu || !pages) return;
  const open = () => menu.getAttribute("aria-expanded") === "true";
  const set = (value) => {
    menu.setAttribute("aria-expanded", String(value));
    root.classList.toggle("menu-open", value);
  };
  menu.hidden = false;
  menu.addEventListener("click", () => set(!open()));
  pages.addEventListener("click", (event) => {
    if (event.target.closest("a")) set(false);
  });
  document.addEventListener("click", (event) => {
    if (open() && !event.target.closest(".menu, #pages")) set(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && open()) {
      set(false);
      menu.focus();
    }
  });
  matchMedia("(min-width: 901px)").addEventListener("change", (event) => {
    if (event.matches) set(false);
  });
});
