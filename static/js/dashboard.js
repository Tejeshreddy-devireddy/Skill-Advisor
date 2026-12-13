(() => {
  "use strict";

  const dashboard = document.querySelector(".dashboard");
  if (!dashboard) return;

  const byId = (id) => document.getElementById(`dashboard-${id}`);
  const storagePrefix = `sa-${dashboard.dataset.user}-`;

  const progress = JSON.parse(document.getElementById("saved-progress").textContent);
  if (progress["last-analysis"]) progress.roadmap ??= null;
  function read(key) {
    if (Object.hasOwn(progress, key)) return progress[key];
    try {
      return JSON.parse(localStorage.getItem(storagePrefix + key));
    } catch {
      return null;
    }
  }

  function setStat(key, value, note) {
    byId(key).textContent = value;
    byId(`${key}-note`).textContent = note;
  }

  function render() {
    const hours = read("goal") || 2;
    byId("goal").textContent = hours + (hours === 1 ? " hour" : " hours") + " of study per day";
    const analysis = read("last-analysis");
    if (Number.isFinite(analysis?.ats_score)) {
      setStat("ats", `${analysis.ats_score}%`, analysis.role || "Latest resume analysis");
      byId("primary").querySelector("span").textContent = "View resume analysis";

      if (Array.isArray(analysis.matched_skills)) {
        const missing = analysis.missing_core;
        const note = Array.isArray(missing)
          ? `${missing.length} core ${missing.length === 1 ? "skill" : "skills"} to work on`
          : "Latest resume analysis";
        byId("intro").textContent = analysis.role + " · " + (missing?.length
          ? "Focus on " + missing[0] + " in your next study session."
          : "All core skills matched. Practice applying them in a quiz.");
        if (!missing?.length) {
          byId("next").href = "workspace.html#quiz";
          byId("next").textContent = "Practice skills";
        }
        setStat("skills", analysis.matched_skills.length, note);
      }
    }

    const quiz = read("quiz");
    if (Number.isFinite(quiz?.score) && Number.isFinite(quiz.total) && quiz.total > 0) {
      const percentage = Math.round(quiz.score / quiz.total * 100);
      setStat("quiz", `${percentage}%`, `${quiz.score} of ${quiz.total} correct`);
    }

    const storedTasks = read("tracker");
    const tasks = Array.isArray(storedTasks)
      ? storedTasks.filter((task) => typeof task?.text === "string")
      : [];
    if (!tasks.length) return;

    const completed = tasks.filter((task) => task.done).length;
    const percentage = Math.round(completed / tasks.length * 100);
    if (completed < tasks.length) {
      byId("next").href = "workspace.html#tracker";
      byId("next").textContent = "Continue learning →";
    }
    const title = tasks.length === 1 ? "task" : "tasks";
    setStat("tasks", `${completed}/${tasks.length}`, `${title[0].toUpperCase() + title.slice(1)} completed`);
    byId("progress-summary").textContent = `${completed} of ${tasks.length} ${title} complete`;
    const progressValue = byId("progress-value");
    progressValue.textContent = `${percentage}%`;
    progressValue.parentElement.style.setProperty("--progress", `${percentage}%`);

    const list = byId("task-list");
    list.replaceChildren(...tasks.sort((a, b) => Number(a.done) - Number(b.done)).slice(0, 3).map((task) => {
      const item = document.createElement("li");
      item.dataset.done = String(Boolean(task.done));
      const status = document.createElement("span");
      status.className = "visually-hidden";
      status.textContent = task.done ? "Complete: " : "Pending: ";
      item.append(status, task.text);
      return item;
    }));
    list.hidden = false;
    byId("learning-empty").hidden = true;
  }

  const filters = dashboard.querySelectorAll("[data-filter]");
  filters.forEach(button => button.addEventListener("click", () => {
    filters.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
    dashboard.querySelectorAll("[data-group]").forEach(card => {
      card.hidden = button.dataset.filter !== "all" && button.dataset.filter !== card.dataset.group;
    });
  }));
  window.addEventListener("pageshow", event => {
    if (event.persisted) location.reload();
  });
  render();
})();
