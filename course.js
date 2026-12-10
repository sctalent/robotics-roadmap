(() => {
  const overview = document.getElementById("syllabus");
  const lessons = [...document.querySelectorAll(".course-lesson")];
  const storageKey = "robotics-roadmap-course-v1";
  let saved = {};
  try {
    saved = JSON.parse(localStorage.getItem(storageKey)) || {};
  } catch {
    // All course controls also work with in-memory progress.
  }
  const done = new Set((Array.isArray(saved.completed) ? saved.completed : [])
    .filter(id => lessons.some(lesson => lesson.id === id)));
  const answers = new Map(Object.entries(saved.answers || {}));
  let recent = lessons.find(lesson => lesson.id === saved.recent);
  function save() {
    try {
      localStorage.setItem(storageKey, JSON.stringify({recent: recent?.id, completed: [...done], answers: Object.fromEntries(answers)}));
    } catch {
      // Continue the session when the browser restricts storage.
    }
  }

  const resume = document.getElementById("course-resume");
  function updateProgress() {
    document.getElementById("module-count").value = done.size;
    document.getElementById("course-status").textContent = done.size + " of " + lessons.length + " modules complete";
    lessons.forEach(lesson => {
      overview.querySelector('a[href="#' + lesson.id + '"] .module-status').hidden = !done.has(lesson.id);
      lesson.querySelector("[data-module]").checked = done.has(lesson.id);
    });
    const resumeAt = recent && !done.has(recent.id) ? recent : lessons.find(lesson => !done.has(lesson.id));
    if (resumeAt) {
      resume.href = "#" + resumeAt.id;
      const number = String(lessons.indexOf(resumeAt) + 1).padStart(2, "0");
      resume.textContent = recent || done.size ? "Continue with module " + number : "Start module 01";
    } else {
      resume.href = "#" + lessons[lessons.length - 1].id;
      resume.textContent = "Review your capstone";
    }
  }

  for (const lesson of lessons) {
    const checkbox = lesson.querySelector("[data-module]");
    checkbox.parentElement.hidden = false;
    checkbox.addEventListener("change", () => {
      if (checkbox.checked) done.add(lesson.id);
      else done.delete(lesson.id);
      save();
      updateProgress();
    });

    const quiz = lesson.querySelector(".course-quiz");
    const result = quiz.querySelector(".quiz-result");
    quiz.querySelector("button").hidden = false;
    function showAnswer(value) {
      const correct = value === quiz.dataset.answer;
      result.dataset.correct = String(correct);
      result.textContent = correct ? "Correct. " + quiz.dataset.explanation
        : "Try again. Revisit the example, then choose another answer.";
    }
    const previous = answers.get(lesson.id);
    if ([...quiz.elements.choice].some(input => input.value === previous)) {
      quiz.elements.choice.value = previous;
      showAnswer(previous);
    }
    quiz.addEventListener("change", () => {
      result.textContent = "";
      answers.delete(lesson.id);
      save();
    });
    quiz.addEventListener("submit", event => {
      event.preventDefault();
      const value = quiz.elements.choice.value;
      answers.set(lesson.id, value);
      save();
      showAnswer(value);
    });
  }

  function showPage(moveFocus) {
    const active = lessons.find(lesson => "#" + lesson.id === location.hash);
    overview.hidden = Boolean(active);
    lessons.forEach(lesson => { lesson.hidden = lesson !== active; });
    if (active) {
      recent = active;
      save();
    }
    const heading = (active || overview).querySelector("h1");
    document.title = heading.textContent + " | Robotics Field Guide";
    updateProgress();
    if (moveFocus) {
      heading.focus({preventScroll: true});
      window.scrollTo({top: 0, behavior: "instant"});
    }
  }
  document.querySelector(".skip").addEventListener("click", event => {
    event.preventDefault();
    document.getElementById("main").focus();
  });
  document.getElementById("course-progress").hidden = false;
  window.addEventListener("hashchange", () => showPage(true));
  showPage(Boolean(location.hash));
})();
