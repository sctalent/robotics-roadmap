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

  // Keep the published anchors and track URLs from earlier versions working.
  const embeddedStages = [
    "foundation", "sensors", "electronics", "motors", "control", "kinematics", "perception", "localization", "navigation", "manipulation", "vla", "production", "architecture", "tools", "camera", "math",
  ];
  const legacyPages = {
    "embedded.html": [...embeddedStages, "roadmap", "roadmap-title"],
    "sources.html": ["library", "library-title"],
    "branches.html": ["research", "research-title"],
    "robots.html": ["see-robots", "see-robots-title", "in-practice", "practice-title", "openpilot", "jetsonhacks", "gemini"],
    "projects.html": ["portfolio", "portfolio-title", "architecture", "architecture-title", "github-pages"],
  };
  const isHome = document.body.hasAttribute("data-home");

  function followLegacyLink() {
    const anchor = location.hash.slice(1);
    if (location.pathname.endsWith("/sources.html") && ["research", "research-title"].includes(anchor)) {
      location.replace("branches.html" + location.search + location.hash);
    } else if (isHome) {
      const page = Object.keys(legacyPages).find(name => legacyPages[name].includes(anchor));
      if (page) location.replace(page + location.search + location.hash);
    }
  }

  window.addEventListener("hashchange", followLegacyLink);

  // A link to a branch guide opens it.
  function openGuide() {
    if (location.hash.startsWith("#learn-")) {
      const guide = document.getElementById(location.hash.slice(1));
      if (guide) guide.open = true;
    }
  }
  window.addEventListener("hashchange", openGuide);
  openGuide();
  followLegacyLink();
})();
