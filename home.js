(() => {
  // Show returning learners where they left off. Progress is saved by the learning path in this browser.
  let saved = [];
  try {
    saved = JSON.parse(localStorage.getItem("robotics-roadmap-progress-v1") || "[]");
  } catch {
    // Without storage the page simply offers Stage 01.
  }
  if (!Array.isArray(saved) || !saved.length) return;
  const stages = [...document.querySelectorAll("[data-stage-id]")];
  const done = stages.filter(stage => saved.includes(stage.dataset.stageId));
  if (!done.length) return;
  done.forEach(stage => {
    stage.dataset.done = "true";
    const note = document.createElement("span");
    note.className = "path-done";
    note.textContent = "Done";
    stage.append(note);
  });
  const next = stages.find(stage => !stage.dataset.done);
  const start = document.querySelector("#start-cta");
  if (next) {
    const link = next.querySelector("a");
    start.href = link.getAttribute("href");
    start.textContent = `Continue: Stage ${link.querySelector(".path-no").textContent}, ${link.querySelector(".path-name").textContent}`;
  } else {
    start.href = "branches.html#guides";
    start.textContent = "Go on to the branch guides";
  }
  const progress = document.querySelector("#home-progress");
  progress.textContent = `${done.length} of ${stages.length} stages complete`;
  progress.hidden = false;
})();
