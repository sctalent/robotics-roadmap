(() => {
  const catalog = document.querySelector(".library-catalog");
  const menu = document.querySelector(".collection-menu");
  const domainButtons = [...menu.querySelectorAll("[data-domain]")];
  const compactLibrary = matchMedia("(max-width: 760px)");
  const mobileCategory = document.querySelector("#mobile-category");
  const sourceTitle = document.querySelector("#source-title");
  const search = document.querySelector("#source-query");
  const searchLabel = document.querySelector("#source-query-label");
  const kind = document.querySelector("#source-kind");
  const sourceCount = document.querySelector("#source-count");
  const guide = document.querySelector("#source-guide");
  const list = document.querySelector("#source-list");
  const more = document.querySelector("#more-sources");
  const topicPicker = document.querySelector("#topic-picker");
  const topicList = document.querySelector("#source-topics");
  const caseScope = document.querySelector("#case-source-scope");
  const purpose = document.querySelector("#source-purpose");
  const publisherSelect = document.querySelector("#source-publisher");
  const githubPages = document.querySelector("#source-github-pages");
  const clearSourceFilters = document.querySelector("#clear-source-filters");
  const purposes = [...purpose.options].map(option => option.value).filter(Boolean);
  const subjects = new Map(domainButtons.filter(button => button.dataset.domain).map(button => [
    button.dataset.domain,
    {title: button.firstElementChild.textContent, topics: button.dataset.domainTopics.split(" ")},
  ]));
  const topicSubjects = new Map([...subjects].flatMap(([key, subject]) => subject.topics.map(topic => [topic, key])));
  const topics = new Map();
  const sources = new Map();
  const cases = new Map([
    ["openpilot", {title: "openpilot", subject: "autonomy"}],
    ["jetsonhacks", {title: "JetsonHacks", subject: "sensing"}],
    ["gemini", {title: "Gemini Robotics", subject: "learning"}],
  ]);
  const embeddedStageTopics = {
    foundation: ["systems", "ros"],
    sensors: ["camera", "range-inertial"],
    electronics: ["electronics", "production"],
    motors: ["hardware-engineering", "mechanical-design"],
    control: ["control"],
    kinematics: ["simulation", "motion"],
    perception: ["jetson", "camera"],
    localization: ["estimation", "navigation"],
    navigation: ["navigation", "motion"],
    manipulation: ["arms"],
    vla: ["vla"],
    production: ["deployment", "assurance"],
    architecture: ["systems", "fleets"],
    tools: ["systems", "simulation"],
  };

  // Each source shows what it is for (coloured mark) and what kind of thing it is (small icon).
  const MARKS = new Map([
    ["Foundations", {key: "foundations", icon: "mk-sprout", meaning: "Start here. Explains the idea from first principles."}],
    ["Advanced methods", {key: "advanced", icon: "mk-stairs", meaning: "Go deeper once the basics work."}],
    ["Build & reproduce", {key: "build", icon: "mk-blocks", meaning: "Follow along to build or reproduce something."}],
    ["Measure & benchmark", {key: "measure", icon: "mk-ruler", meaning: "Data, metrics and tools to test your result."}],
    ["Research papers & labs", {key: "research", icon: "mk-flask", meaning: "Papers and lab pages for original work."}],
    ["News & announcements", {key: "news", icon: "mk-megaphone", meaning: "Follow changes and announcements."}],
    ["Release notes", {key: "release", icon: "mk-tag", meaning: "See what changed in a version."}],
    ["Recent applications", {key: "practice", icon: "mk-pin", meaning: "Real deployments, dated and with evidence."}],
    ["Technical reference", {key: "reference", icon: "mk-lookup", meaning: "Look up exact specifications, interfaces and standards."}],
  ]);
  const OTHER_MARK = {key: "other", icon: "mk-lookup", meaning: ""};
  const KIND_ICONS = {
    "Docs": "mk-doc", "Tutorial": "mk-steps", "Course": "mk-cap", "Book": "mk-book", "Repository": "mk-branch",
    "Dataset": "mk-db", "Engineering article": "mk-pencil", "Engineering hub": "mk-grid",
    "Research collection": "mk-stack", "Research paper": "mk-paper", "News feed": "mk-rss", "Hardware guide": "mk-chip",
  };
  const SVG_NS = "http://www.w3.org/2000/svg";

  function markIcon(id) {
    const svg = document.createElementNS(SVG_NS, "svg");
    const use = document.createElementNS(SVG_NS, "use");
    svg.setAttribute("viewBox", "0 0 24 24");
    svg.setAttribute("aria-hidden", "true");
    svg.setAttribute("focusable", "false");
    svg.classList.add("mk-icon");
    use.setAttribute("href", "#" + id);
    svg.append(use);
    return svg;
  }

  function markChip(className, iconId, label) {
    const chip = document.createElement("span");
    chip.className = className;
    chip.append(markIcon(iconId), label);
    return chip;
  }

  function words(value) {
    return value ? value.split(/\s+/) : [];
  }

  function sourceURL(link) {
    const url = new URL(link.href);
    url.pathname = url.pathname.replace(/\/+$/, "") || "/";
    return url.href;
  }

  function addSource(item, sourceTopics, sourceCases = [], stage = "") {
    const link = item.matches("a") ? item : item.querySelector("a");
    const key = sourceURL(link);
    if (!sources.has(key)) {
      const classification = item.dataset.kind || "Docs";
      const metadata = item.querySelector("small")?.textContent || new URL(key).hostname;
      const suffix = ` · ${classification}`;
      const publisher = metadata.endsWith(suffix) ? metadata.slice(0, -suffix.length) : metadata;
      sources.set(key, {
        link, publisher, kind: classification, purpose: item.dataset.purpose,
        note: item.querySelector(".source-note")?.textContent || "",
        topics: new Set(), cases: new Set(), stages: new Set(),
        sourceType: "", company: "", githubPages: false,
      });
    }
    const source = sources.get(key);
    if (item.dataset.sourceType) source.sourceType = item.dataset.sourceType;
    if (item.dataset.company) source.company = item.dataset.company;
    if (item.hasAttribute("data-github-pages")) source.githubPages = true;
    sourceTopics.forEach(value => source.topics.add(value));
    sourceCases.forEach(value => source.cases.add(value));
    if (stage) source.stages.add(stage);
  }

  catalog.querySelectorAll("[data-topic]").forEach(group => {
    const topic = group.dataset.topic;
    topics.set(topic, {name: group.querySelector("summary").textContent, guide: group.querySelector("p").textContent});
    group.querySelectorAll(".reading li").forEach(item => {
      addSource(item, [topic, ...words(item.dataset.topics)], words(item.dataset.cases));
    });
  });
  const companyOptions = document.querySelector("#company-options");
  let allSources = [];

  function refreshSourceIndex() {
    allSources = [...sources.values()].sort((a, b) => Number(Boolean(b.sourceType)) - Number(Boolean(a.sourceType)));
    const companyNames = [...new Set(allSources.map(source => source.company).filter(Boolean))]
      .sort((a, b) => a.localeCompare(b));
    const selectedPublisher = publisherSelect.value;
    companyOptions.replaceChildren(...companyNames.map(company => new Option(company, `company:${company}`)));
    publisherSelect.value = selectedPublisher;
    domainButtons.forEach(button => {
      button.querySelector(".collection-count").textContent =
        allSources.filter(source => inSubject(source, button.dataset.domain)).length;
    });
  }

  const pageSize = 8;
  let subject = "";
  let topic = "";
  let caseStudy = "";
  let expanded = false;

  function inSubject(source, value) {
    return !value || subjects.get(value).topics.some(key => source.topics.has(key));
  }

  function libraryRow(source) {
    const item = document.createElement("li");
    const main = document.createElement("div");
    const meta = document.createElement("small");
    const link = source.link.cloneNode(true);
    link.textContent = link.textContent.replace(/ ↗$/, "");
    const mark = MARKS.get(source.purpose) || OTHER_MARK;
    const tile = document.createElement("span");
    tile.className = "source-mark";
    tile.setAttribute("aria-hidden", "true");
    if (mark.meaning) tile.title = `${source.purpose}: ${mark.meaning}`;
    tile.append(markIcon(mark.icon));
    item.className = `has-mark mark-${mark.key}`;
    const firstTopic = [...source.topics].find(key => !subject || topicSubjects.get(key) === subject);
    const topicName = topics.get(firstTopic)?.name;
    const where = document.createElement("span");
    where.textContent = !topic && !caseStudy && topicName ? `${source.publisher} · ${topicName}` : source.publisher;
    meta.className = "source-meta";
    meta.append(markChip("chip chip-purpose", mark.icon, source.purpose), markChip("chip chip-kind", KIND_ICONS[source.kind] || "mk-doc", source.kind), where);
    main.append(link, meta);
    if (source.note) {
      const note = document.createElement("span");
      note.className = "source-note";
      note.textContent = source.note;
      main.append(note);
    }
    item.append(tile, main);
    return item;
  }

  function resultList(items) {
    const results = document.createElement("ul");
    results.className = "library-list";
    results.append(...items.map(libraryRow));
    return results;
  }

  function displayResults(items) {
    if (!items.length) {
      list.replaceChildren();
      return;
    }
    if (!subject || purpose.value) {
      list.replaceChildren(resultList(items));
      return;
    }
    const groups = new Map();
    items.forEach(item => {
      if (!groups.has(item.purpose)) groups.set(item.purpose, []);
      groups.get(item.purpose).push(item);
    });
    const sections = [];
    for (const value of purposes) {
      const sectionItems = groups.get(value);
      if (!sectionItems) continue;
      const section = document.createElement("section");
      const title = document.createElement("h4");
      section.className = "resource-group";
      const groupMark = MARKS.get(value) || OTHER_MARK;
      title.className = `mark-${groupMark.key}`;
      title.append(markIcon(groupMark.icon), value);
      section.append(title, resultList(sectionItems));
      sections.push(section);
    }
    list.replaceChildren(...sections);
  }

  const legend = document.querySelector("#mark-legend");
  const legendHelp = document.querySelector("#mark-help-list");
  purposes.forEach(value => {
    const mark = MARKS.get(value) || OTHER_MARK;
    const button = document.createElement("button");
    button.type = "button";
    button.className = `mark-chip mark-${mark.key}`;
    button.dataset.purpose = value;
    button.title = mark.meaning;
    button.setAttribute("aria-pressed", "false");
    button.append(markIcon(mark.icon), value);
    button.addEventListener("click", () => {
      purpose.value = purpose.value === value ? "" : value;
      purpose.dispatchEvent(new Event("change"));
    });
    legend.append(button);
    const term = document.createElement("dt");
    const meaning = document.createElement("dd");
    term.className = `mark-${mark.key}`;
    term.append(markIcon(mark.icon), value);
    meaning.textContent = mark.meaning;
    legendHelp.append(term, meaning);
  });

  function updateLibrary() {
    legend.querySelectorAll("button").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.purpose === purpose.value));
    });
    const publisher = publisherSelect.value;
    const terms = search.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
    clearSourceFilters.disabled = !Boolean(topic || search.value || kind.value || purpose.value || publisherSelect.value || githubPages.checked);
    const matches = allSources.filter(source => {
      if (githubPages.checked && !source.githubPages) return false;
      if (publisher === "university" && source.sourceType !== "university") return false;
      if (publisher === "company" && !source.company) return false;
      if (publisher.startsWith("company:") && source.company !== publisher.slice("company:".length)) return false;
      if (purpose.value && source.purpose !== purpose.value) return false;
      if (kind.value && source.kind !== kind.value) return false;
      if (caseStudy && !source.cases.has(caseStudy)) return false;
      if (topic ? !source.topics.has(topic) : !inSubject(source, subject)) return false;
      const descriptions = [
        source.link.textContent, source.publisher, source.company, source.note, source.purpose, source.kind, ...source.stages,
        ...[...source.topics].map(key => topics.get(key)?.name),
        ...[...source.cases].map(key => cases.get(key)?.title),
      ];
      const searchable = descriptions.join(" ").toLowerCase();
      return terms.every(term => searchable.includes(term));
    });
    // Give each learning purpose a place in a branch’s collapsed reading list.
    const highlights = subject && !purpose.value
      ? purposes.map(value => matches.find(source => source.purpose === value)).filter(Boolean)
      : [];
    const shown = expanded || topic || caseStudy ? matches
      : [...new Set([...highlights, ...matches])].slice(0, pageSize);
    const count = matches.length;
    displayResults(shown);
    sourceTitle.textContent = caseStudy ? `${cases.get(caseStudy).title} sources`
      : subjects.get(subject)?.title || "All sources";
    sourceCount.textContent = count === 0 ? "No sources match these filters."
      : shown.length < count ? `Showing ${shown.length} of ${count} sources`
      : `${count} ${count === 1 ? "source" : "sources"}`;
    more.hidden = Boolean(topic || caseStudy) || count <= pageSize;
    more.textContent = expanded ? "Show fewer sources" : "Show all matching sources";
    more.setAttribute("aria-expanded", String(expanded));
  }

  function selectTopic(value) {
    topic = value;
    expanded = false;
    guide.textContent = topics.get(topic)?.guide || "";
    guide.hidden = !guide.textContent;
    topicList.querySelectorAll("[data-filter-topic]").forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.filterTopic === topic));
    });
    updateLibrary();
  }

  function selectSubject(value, activeTopic = "", activeCase = "") {
    subject = value;
    caseStudy = activeCase;
    const selected = subjects.get(subject);
    mobileCategory.textContent = selected?.title || "All branches";
    searchLabel.textContent = selected ? "Search this branch" : "Search sources";
    caseScope.hidden = !caseStudy;
    topicPicker.hidden = !selected || Boolean(caseStudy);
    domainButtons.forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.domain === subject));
    });
    const choices = selected && !caseStudy ? ["", ...selected.topics] : [];
    topicList.replaceChildren(...choices.map(key => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "small-button";
      button.dataset.filterTopic = key;
      button.textContent = topics.get(key)?.name || "All topics";
      button.addEventListener("click", () => selectTopic(key));
      return button;
    }));
    selectTopic(activeTopic);
  }

  domainButtons.forEach(button => {
    const value = button.dataset.domain;
    button.addEventListener("click", () => {
      selectSubject(value);
      if (compactLibrary.matches) {
        menu.open = false;
        menu.querySelector("summary").focus({preventScroll: true});
        menu.scrollIntoView({block: "start"});
      }
    });
  });

  const syncCategoryMenu = () => { menu.open = !compactLibrary.matches; };
  compactLibrary.addEventListener("change", syncCategoryMenu);
  syncCategoryMenu();
  [kind, purpose, publisherSelect, githubPages].forEach(select => select.addEventListener("change", () => {
    expanded = false;
    updateLibrary();
  }));
  search.addEventListener("input", () => {
    expanded = false;
    updateLibrary();
  });
  clearSourceFilters.addEventListener("click", () => {
    search.value = kind.value = purpose.value = publisherSelect.value = "";
    githubPages.checked = false;
    selectTopic("");
    search.focus();
  });
  more.addEventListener("click", () => {
    expanded = !expanded;
    updateLibrary();
    if (!expanded) search.focus();
  });
  document.querySelector("#clear-case").addEventListener("click", () => {
    selectSubject(subject);
    topicList.querySelector("button")?.focus({preventScroll: true});
  });
  catalog.hidden = true;
  document.querySelector(".library-panel").hidden = false;

  const params = new URLSearchParams(location.search);
  const requestedBranch = params.get("branch");
  const requestedTopic = params.get("topic");
  const requestedCase = params.get("case");
  const activeCase = cases.has(requestedCase) ? requestedCase : "";
  const activeTopic = !activeCase && topics.has(requestedTopic) ? requestedTopic : "";
  const activeSubject = cases.get(activeCase)?.subject || topicSubjects.get(activeTopic)
    || (subjects.has(requestedBranch) ? requestedBranch : "");

  githubPages.checked = params.get("collection") === "github-pages";
  refreshSourceIndex();
  selectSubject(activeSubject, activeTopic, activeCase);

  // Index reading lists from the learning pages without duplicating them in the catalog.
  async function getLearningPage(page) {
    const response = await fetch(page);
    if (!response.ok) throw new Error("Learning page unavailable");
    const learningPage = new DOMParser().parseFromString(await response.text(), "text/html");
    if (!learningPage.querySelector(".stage")) throw new Error("Learning stages unavailable");
    return learningPage;
  }

  function indexLearningPage(learningPage) {
    learningPage.querySelectorAll(".stage").forEach(stage => {
      const stageName = stage.querySelector(".stage-heading").textContent;
      stage.querySelectorAll(".reading li").forEach(item => {
        const link = item.querySelector("a");
        const key = sourceURL(link);
        const url = new URL(key);
        let tags = embeddedStageTopics[stage.id] || words(stage.dataset.sourceTopics);
        if (stage.id === "foundation" && url.hostname === "docs.ros.org") tags = ["ros"];
        if (stage.id === "electronics" && (url.hostname.endsWith(".espressif.com") || url.hostname === "arm-software.github.io")) tags = ["production"];
        if (stage.id === "production" && url.hostname === "docs.ros.org") tags = ["ros", "production"];
        if (stage.id === "vla" && item.dataset.kind === "Dataset") tags = ["datasets", "vla"];
        addSource(item, [...(sources.has(key) ? [] : tags), ...words(item.dataset.topics)], [], stageName);
      });
    });
    learningPage.querySelectorAll(".inline-links a").forEach(link => {
      const tags = words(link.dataset.topics);
      addSource(link, tags.length ? tags : ["deployment"]);
    });
  }

  Promise.allSettled(["embedded.html"].map(getLearningPage)).then(results => {
    results.forEach(result => {
      if (result.status === "fulfilled") indexLearningPage(result.value);
    });
    refreshSourceIndex();
    updateLibrary();
    if (results.some(result => result.status === "rejected")) {
      const message = document.querySelector("#learning-source-status");
      message.textContent = "Some additional readings from the learning stages could not be loaded.";
      message.hidden = false;
    }
  });
})();
