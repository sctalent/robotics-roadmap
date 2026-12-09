(() => {
  const header = document.querySelector(".site-header");
  const menuButton = document.querySelector("#menu-toggle");
  const nav = document.querySelector("#page-nav");
  const compact = matchMedia("(max-width: 1080px)");

  function setMenu(open) {
    menuButton.setAttribute("aria-expanded", String(open));
    menuButton.textContent = open ? "Close menu" : "Menu";
    nav.hidden = compact.matches && !open;
  }

  function syncMenu() {
    menuButton.hidden = !compact.matches;
    setMenu(false);
  }

  menuButton.addEventListener("click", () => setMenu(menuButton.getAttribute("aria-expanded") !== "true"));
  header.addEventListener("keydown", event => {
    if (event.key === "Escape" && menuButton.getAttribute("aria-expanded") === "true") {
      setMenu(false);
      menuButton.focus();
    }
  });
  compact.addEventListener("change", syncMenu);
  window.addEventListener("pageshow", syncMenu);
  syncMenu();

  if (!document.body.hasAttribute("data-home")) return;

  // Keep the published anchors from the original single-page roadmap working.
  const legacyPages = {
    "learn.html": [
      "roadmap", "roadmap-title", "foundation", "camera", "perception",
      "localization", "navigation", "manipulation", "vla", "production",
    ],
    "sources.html": ["library", "library-title", "research", "research-title"],
    "robots.html": ["see-robots", "see-robots-title", "in-practice", "practice-title", "openpilot", "jetsonhacks", "gemini"],
    "projects.html": ["portfolio", "portfolio-title", "architecture", "architecture-title", "github-pages"],
  };

  function followLegacyLink() {
    const anchor = location.hash.slice(1);
    const page = Object.keys(legacyPages).find(name => legacyPages[name].includes(anchor));
    if (page) location.replace(page + location.search + location.hash);
  }

  window.addEventListener("hashchange", followLegacyLink);
  followLegacyLink();
})();
