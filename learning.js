(() => {
  // The math primer is a reference block, not a stage: it is never filtered or counted.
  const stages = [...document.querySelectorAll(".stage:not(.prelude)")];
  const preludes = [...document.querySelectorAll(".stage.prelude")];
  const filters = [...document.querySelectorAll("[data-filter]")];
  const sideLinks = [...document.querySelectorAll(".side-nav a:not(.prelude-link)")];
  const allSideLinks = [...document.querySelectorAll(".side-nav a")];
  const visibleCount = document.querySelector("#visible-count");

  function setTrack(track) {
    if (!filters.length) return;
    filters.forEach(button => button.setAttribute("aria-pressed", String(button.dataset.filter === track)));
    let total = 0;
    stages.forEach((stage, index) => {
      const visible = track === "all" || stage.dataset.tracks.split(" ").includes(track);
      stage.hidden = !visible;
      sideLinks[index].hidden = !visible;
      if (visible) total += 1;
    });
    visibleCount.textContent = `${total} of ${stages.length} stages`;
  }

  // The sensors stage grew from cameras to all sensors; keep old links working.
  const aliases = {"#camera": "#sensors"};

  function revealStage(hash) {
    const stage = [...preludes, ...stages].find(item => "#" + item.id === (aliases[hash] || hash));
    if (!stage) return;
    if (stage.hidden) setTrack("all");
    stage.open = true;
    allSideLinks.forEach(link => {
      if (link.hash === hash) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  }

  if (filters.length) {
    document.querySelector(".filters").hidden = false;
    visibleCount.hidden = false;
  }
  filters.forEach(button => button.addEventListener("click", () => setTrack(button.dataset.filter)));
  document.querySelectorAll('a[href^="#"]').forEach(link => {
    link.addEventListener("click", () => {
      revealStage(link.hash);
    });
  });
  window.addEventListener("hashchange", () => revealStage(location.hash));

  // A link to a section inside a stage opens the stage and scrolls to it.
  function openSection(hash) {
    const target = aliases[hash] ? document.querySelector(aliases[hash])
      : hash.startsWith("#s-") && document.getElementById(hash.slice(1));
    if (!target) return;
    const stage = target.closest(".stage");
    if (stage) revealStage("#" + stage.id);
    requestAnimationFrame(() => target.scrollIntoView());
  }
  document.querySelectorAll('a[href^="#s-"]').forEach(link => {
    link.addEventListener("click", () => openSection(link.hash));
  });
  window.addEventListener("hashchange", () => openSection(location.hash));
  const requestedTrack = new URLSearchParams(location.search).get("track");
  setTrack(filters.some(button => button.dataset.filter === requestedTrack) ? requestedTrack : "all");
  revealStage(location.hash);
  openSection(location.hash);
  if ([...preludes, ...stages].some(stage => "#" + stage.id === location.hash)) {
    requestAnimationFrame(() => document.getElementById(location.hash.slice(1))?.scrollIntoView());
  }

  const storageKey = document.querySelector("main").dataset.progressKey;
  const checkboxes = [...document.querySelectorAll("[data-stage]")];
  let completed = new Set();
  try {
    const saved = JSON.parse(localStorage.getItem(storageKey) || "[]");
    if (Array.isArray(saved)) completed = new Set(saved);
  } catch {
    // The checklist still works for this page if storage is unavailable.
  }

  const progress = document.querySelector("#progress");
  const progressLabel = document.querySelector("#progress-label");
  const mobileProgress = document.querySelector("#mobile-progress");
  function updateProgress() {
    checkboxes.forEach(box => {
      box.checked = completed.has(box.dataset.stage);
      box.closest(".stage").dataset.completed = String(box.checked);
    });
    const count = checkboxes.filter(box => box.checked).length;
    progress.value = count;
    progress.textContent = `${count} of ${stages.length}`;
    progressLabel.textContent = `${count} of ${stages.length} stages complete`;
    mobileProgress.textContent = progressLabel.textContent;
  }

  checkboxes.forEach(box => {
    box.closest("label").hidden = false;
    box.addEventListener("change", () => {
      if (box.checked) completed.add(box.dataset.stage);
      else completed.delete(box.dataset.stage);
      try {
        localStorage.setItem(storageKey, JSON.stringify([...completed]));
      } catch {
        // Keep the in-memory completion state.
      }
      updateProgress();
    });
  });
  document.querySelector(".progress-area").hidden = false;
  mobileProgress.hidden = false;
  updateProgress();

  let printState;
  let closedForPrint = [];
  window.addEventListener("beforeprint", () => {
    printState = stages.map(stage => [stage.hidden, stage.open]);
    closedForPrint = [...document.querySelectorAll(".check:not([open]), .more:not([open]), .stage.prelude:not([open])")];
    closedForPrint.forEach(item => { item.open = true; });
    stages.forEach(stage => {
      stage.hidden = false;
      stage.open = true;
    });
  });
  window.addEventListener("afterprint", () => {
    closedForPrint.forEach(item => { item.open = false; });
    printState?.forEach(([hidden, open], i) => {
      stages[i].hidden = hidden;
      stages[i].open = open;
    });
  });
})();
