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
    "foundation", "sensors", "electronics", "motors", "control", "kinematics", "perception", "localization", "navigation", "manipulation", "vla", "production", "camera",
  ];
  const legacyPages = {
    "learn.html": ["roadmap", "roadmap-title"],
    "embedded.html": embeddedStages,
    "sources.html": ["library", "library-title"],
    "branches.html": ["research", "research-title"],
    "robots.html": ["see-robots", "see-robots-title", "in-practice", "practice-title", "openpilot", "jetsonhacks", "gemini"],
    "projects.html": ["portfolio", "portfolio-title", "architecture", "architecture-title", "github-pages"],
  };
  const isHome = document.body.hasAttribute("data-home");
  const isLearningPage = location.pathname.endsWith("/learn.html");

  function followLegacyLink() {
    const anchor = location.hash.slice(1);
    const requestedTrack = new URLSearchParams(location.search).get("track");
    const hasOldTrack = ["jetson", "navigation", "vla", "systems"].includes(requestedTrack);
    if (isLearningPage && (embeddedStages.includes(anchor) || hasOldTrack)) {
      location.replace("embedded.html" + location.search + location.hash);
    } else if (isLearningPage && ["specializations", "specializations-title"].includes(anchor)) {
      location.replace("specializations.html" + location.search + location.hash);
    } else if (isLearningPage && ["hardware-lab", "hardware-title"].includes(anchor)) {
      location.replace("projects.html" + location.search + location.hash);
    } else if (location.pathname.endsWith("/sources.html") && ["research", "research-title"].includes(anchor)) {
      location.replace("branches.html" + location.search + location.hash);
    } else if (isLearningPage && ["choose-route", "routes-title"].includes(anchor)) {
      document.getElementById("choose-route").open = true;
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
