import { apiFetch } from "./session.js";
import { initSpeech } from "./speech.js";

/**
 * SkillAdvisor — Full Client Application
 * Wires: Analyzer, Improve/Compare, Roadmap, Quiz, Daily Tracker,
 *        Multilingual Text + Voice Chatbot, Theme, and PDF Export.
 */

(function () {
  "use strict";

  const SPEECH_MAP = {
    en: "en-US",
    te: "te-IN",
    hi: "hi-IN",
    ta: "ta-IN",
    ml: "ml-IN",
    kn: "kn-IN",
  };

  const LANG_NAMES = {
    en: "English",
    te: "Telugu (తెలుగు)",
    hi: "Hindi (हिन्दी)",
    ta: "Tamil (தமிழ்)",
    ml: "Malayalam (മലയാളം)",
    kn: "Kannada (ಕನ್ನಡ)",
  };

  const SAMPLE_RESUME = `Ravi Kumar
ravi.kumar@email.com | +91 9876543210 | github.com/ravikumar | linkedin.com/in/ravikumar

Summary
Final-year Computer Science student passionate about building web applications.

Skills
HTML, CSS, JavaScript, Python, SQL, Git

Projects
- Student Attendance Web App: Built a web portal using Python Flask and MySQL that reduced manual tracking time by 40% for 120+ students.
- Personal Portfolio: Designed a responsive portfolio site using HTML, CSS, and JavaScript.

Education
B.Tech in Computer Science & Engineering, 2026`;

  const storageKey = key => key.replace(/^sa-/, `sa-${document.body.dataset.user}-`);
  const progress = JSON.parse(document.getElementById("saved-progress").textContent);
  if (progress["last-analysis"]) progress.roadmap ??= null;
  let pendingSave = Promise.resolve();
  document.querySelectorAll('a[href="/dashboard"]').forEach(link => {
    link.addEventListener("click", async event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      await pendingSave;
      location.assign(link.href);
    });
  });
  const state = {
    analysis: null,
    resumeMode: "file",
    resumeFile: null,
    roadmap: null,
    roadmapAnalysis: null,
    quizQuestions: [],
    tracker: loadJSON("sa-tracker", []),
  };
  let analysisRequest;
  let noticeTimeout;
  let speech;

  const $ = (id) => document.getElementById(id);

  function loadJSON(key, fallback) {
    const section = key.slice(3);
    if (Object.hasOwn(progress, section)) return progress[section];
    try {
      const raw = localStorage.getItem(storageKey(key));
      return raw ? JSON.parse(raw) : fallback;
    } catch (_e) {
      return fallback;
    }
  }

  function saveJSON(key, value) {
    const section = key.slice(3);
    if (["tracker", "goal", "quiz"].includes(section)) {
      const body = JSON.stringify({key: section, value});
      pendingSave = pendingSave.then(async () => {
        const response = await apiFetch("/api/progress", {
          method: "POST", body, keepalive: new Blob([body]).size < 60000,
          signal: AbortSignal.timeout(10000),
          headers: {"Content-Type": "application/json"}
        });
        if (!response.ok) throw new Error((await response.json()).error);
        if (section === "goal") showNotice("Daily study goal saved.");
      }).catch(() => showNotice("Changes weren’t saved. Check your connection and sign in again.", true));
      return;
    }
    try {
      localStorage.setItem(storageKey(key), JSON.stringify(value));
    } catch (_e) {}
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function showNotice(msg, isError = false) {
    const el = $("notice");
    el.textContent = msg;
    el.classList.toggle("error", isError);
    el.hidden = false;
    clearTimeout(noticeTimeout);
    noticeTimeout = setTimeout(() => { el.hidden = true; }, 4500);
  }

  function getLang() {
    return $("global-language").value || "en";
  }

  function getRole() {
    return $("role-select").value || "Full-Stack Developer";
  }

  /* ------------------------------------------------------------------------
     Theme & Tabs
     ------------------------------------------------------------------------ */
  function initTheme() {
    const root = document.documentElement;
    const toggle = $("theme-toggle");
    const updateLabel = () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      const label = `Switch to ${next} theme`;
      toggle.setAttribute("aria-label", label);
      toggle.title = label;
    };

    toggle.addEventListener("click", () => {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      try { localStorage.setItem("sa-theme", next); } catch (_e) {}
      updateLabel();
    });
    updateLabel();
  }

  function setTabSelected(button, active) {
    button.classList.toggle("active", active);
    button.setAttribute("aria-selected", String(active));
    button.tabIndex = active ? 0 : -1;
    $(button.getAttribute("aria-controls")).hidden = !active;
  }

  function initTabButtons(buttons, select) {
    buttons.forEach((button, index) => {
      button.addEventListener("click", () => select(button));
      button.addEventListener("keydown", (event) => {
        let nextIndex;
        switch (event.key) {
          case "ArrowLeft": nextIndex = (index - 1 + buttons.length) % buttons.length; break;
          case "ArrowRight": nextIndex = (index + 1) % buttons.length; break;
          case "Home": nextIndex = 0; break;
          case "End": nextIndex = buttons.length - 1; break;
          default: return;
        }
        event.preventDefault();
        const next = buttons[nextIndex];
        select(next);
        next.focus();
      });
    });
  }

  function switchTab(tabName) {
    if (tabName !== "chat") speech.stop();
    $("notice").hidden = true;
    document.querySelectorAll(".tab-btn").forEach((btn) => {
      setTabSelected(btn, btn.dataset.tab === tabName);
    });
    history.replaceState(null, "", "#" + tabName);
    window.scrollTo({top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"});
  }

  function initTabs() {
    initTabButtons(document.querySelectorAll(".tab-btn"), (btn) => switchTab(btn.dataset.tab));
    $("open-analyzer-btn").addEventListener("click", () => {
      switchTab("analyzer");
      $("role-select").focus();
    });
  }

  function initLanguageSync() {
    const sel = $("global-language");
    try {
      const saved = localStorage.getItem("sa-lang");
      if (saved && LANG_NAMES[saved]) sel.value = saved;
    } catch (_e) {}
    speech = initSpeech({ locales: SPEECH_MAP, getLang, showNotice, loadJSON, saveJSON });

    const updateLanguage = () => {
      const lang = getLang();
      try { localStorage.setItem("sa-lang", lang); } catch (_e) {}
      $("chat-lang-badge").textContent = `Language: ${LANG_NAMES[lang] || "English"}`;
      const greeting = $("chat-greeting");
      if (greeting.nextElementSibling === null) {
        greeting.lang = lang;
        greeting.textContent = sel.selectedOptions[0].dataset.greeting;
        speech.attach(greeting, lang);
      }
    };

    sel.addEventListener("change", () => {
      updateLanguage();
      if ((state.analysis || analysisRequest) && getResumeInput()) {
        runAnalyze();
      }
    });
    updateLanguage();
  }

  /* ------------------------------------------------------------------------
     1. Resume Analyzer
     ------------------------------------------------------------------------ */
  function setResumeFeedback(message = "") {
    const feedback = $("resume-feedback");
    feedback.hidden = !message;
    feedback.textContent = message;
  }

  function switchResumeMode(mode) {
    setTabSelected($("resume-mode-file"), mode === "file");
    setTabSelected($("resume-mode-text"), mode === "text");
    state.resumeMode = mode;
    setResumeFeedback();
  }

  function initResumeInput() {
    const filePanel = $("resume-panel-file");
    const dropzone = filePanel.querySelector(".dropzone");
    const fileInput = $("resume-file");
    const selected = $("file-selected");
    const remove = $("remove-file-btn");
    const textInput = $("resume-text");
    const formats = fileInput.accept.split(",").map((format) => format.trim());

    function setFile(file) {
      state.resumeFile = file;
      dropzone.hidden = Boolean(file);
      selected.hidden = !file;
      $("file-selected-name").textContent = file ? file.name : "";
      setResumeFeedback();
    }

    function acceptFile(file) {
      if (!formats.some((format) => file.name.toLowerCase().endsWith(format))) {
        setResumeFeedback("Choose a PDF, DOCX, TXT, or Markdown file.");
        return;
      }
      if (!file.size) {
        setResumeFeedback("This file is empty. Choose a different resume file.");
        return;
      }
      const fileInputFocused = document.activeElement === fileInput;
      setFile(file);
      if (fileInputFocused) remove.focus();
    }

    function highlightDropzone(highlight) {
      dropzone.classList.toggle("dragover", highlight);
      selected.classList.toggle("dragover", highlight);
    }

    const modeButtons = [$("resume-mode-file"), $("resume-mode-text")];
    initTabButtons(modeButtons, (button) => {
      switchResumeMode(button === modeButtons[0] ? "file" : "text");
    });

    fileInput.addEventListener("change", () => {
      const file = fileInput.files[0];
      if (file) acceptFile(file);
      // Let the same file be chosen again after an unsuccessful selection.
      fileInput.value = "";
    });

    filePanel.addEventListener("dragover", (event) => {
      if (!event.dataTransfer.types.includes("Files")) return;
      event.preventDefault();
      event.dataTransfer.dropEffect = "copy";
      highlightDropzone(true);
    });

    filePanel.addEventListener("dragleave", (event) => {
      if (!filePanel.contains(event.relatedTarget)) highlightDropzone(false);
    });

    filePanel.addEventListener("drop", (event) => {
      const files = event.dataTransfer.files;
      highlightDropzone(false);
      if (!files.length) return;
      event.preventDefault();
      if (files.length === 1) {
        acceptFile(files[0]);
      } else {
        setResumeFeedback("Choose one resume file at a time.");
      }
    });

    remove.addEventListener("click", () => {
      setFile(null);
      fileInput.focus();
    });

    textInput.addEventListener("input", () => setResumeFeedback());
    $("load-sample-btn").addEventListener("click", () => {
      switchResumeMode("text");
      textInput.value = SAMPLE_RESUME;
      textInput.setSelectionRange(0, 0);
      textInput.focus();
      textInput.scrollTop = 0;
    });
  }

  function getResumeInput() {
    if (state.resumeMode === "file") return state.resumeFile;
    const text = $("resume-text").value.trim();
    return text.length >= 20 ? text : null;
  }

  async function runAnalyze(moveToResults = false) {
    const resume = getResumeInput();
    if (!resume) {
      if (state.resumeMode === "file") {
        setResumeFeedback("Choose a resume file to analyze.");
        $("resume-file").focus();
      } else {
        setResumeFeedback("Paste at least 20 characters of resume text.");
        $("resume-text").focus();
      }
      return;
    }

    analysisRequest?.abort();
    const request = new AbortController();
    analysisRequest = request;
    const btn = $("analyze-btn");
    const label = $("analyze-btn-label");
    setResumeFeedback();
    btn.disabled = true;
    btn.dataset.loading = "";
    label.textContent = "Analyzing…";

    try {
      const formData = new FormData();
      formData.append("role", getRole());
      formData.append("language", getLang());
      if (typeof resume === "string") {
        formData.append("resume_text", resume);
      } else {
        formData.append("resume_file", resume);
      }

      const resp = await apiFetch("/api/analyze", {
        method: "POST",
        body: formData,
        signal: request.signal,
      });
      if (request.signal.aborted) return;
      if (resp.status === 413) {
        setResumeFeedback("The resume is too large. Try a smaller file or paste the resume text.");
        return;
      }
      const data = await resp.json();
      if (request.signal.aborted) return;
      if (!resp.ok) {
        setResumeFeedback(data.error || "Analysis failed. Please try again.");
        return;
      }

      if (state.roadmap && (state.roadmap.role !== data.role || state.roadmap.language !== data.language ||
          JSON.stringify(state.analysis?.missing_core) !== JSON.stringify(data.missing_core))) {
        state.roadmap = null;
        $("roadmap-list").replaceChildren();
        $("roadmap-meta").hidden = true;
        $("send-to-tracker-btn").disabled = true;
      }
      state.analysis = data;
      if (state.roadmap) state.roadmapAnalysis = data;
      renderAnalysis(data);
      renderImprovements(data);

      if (moveToResults && !$("panel-analyzer").hidden && matchMedia("(max-width: 760px)").matches) {
        const results = $("analysis-results");
        const behavior = matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth";
        results.focus({ preventScroll: true });
        results.closest(".analysis-card").scrollIntoView({ behavior, block: "start" });
      }
    } catch (_err) {
      if (!request.signal.aborted) {
        setResumeFeedback("Could not analyze the resume. Please try again.");
      }
    } finally {
      if (analysisRequest === request) {
        analysisRequest = undefined;
        btn.disabled = false;
        delete btn.dataset.loading;
        label.textContent = "Analyze resume";
      }
    }
  }

  function renderAnalysis(data) {
    $("analysis-empty").hidden = true;
    $("analysis-results").hidden = false;
    $("export-pdf-btn").hidden = false;

    $("res-ats-score").textContent = data.ats_score;
    $("res-ats-label").textContent =
      data.ats_score >= 80 ? "Strong match" : data.ats_score >= 60 ? "Moderate match" : "Needs improvement";
    $("res-matched-count").textContent = data.matched_skills.length;
    $("res-missing-count").textContent = data.missing_core.length;
    $("res-role-badge").textContent = data.role;
    const { native, name } = data.language_info;
    $("yt-lang-label").textContent = native === name ? name : `${native} (${name})`;

    // Breakdown
    const bdEl = $("breakdown-list");
    bdEl.innerHTML = Object.values(data.score_breakdown)
      .sort((a, b) => b.max - a.max)
      .map((item) => {
        const pct = Math.round((item.score / item.max) * 100);
        return `<div class="breakdown-item">
          <div class="bd-head"><span>${escapeHtml(item.label)}</span><strong>${item.score} / ${item.max}</strong></div>
          <div class="bar"><div class="bar-fill" style="width:${pct}%"></div></div>
        </div>`;
      })
      .join("");

    // Skills
    $("matched-chips").innerHTML = data.matched_skills.length
      ? data.matched_skills.map((s) => `<span class="chip ok">${escapeHtml(s)}</span>`).join("")
      : `<span class="muted">No matching skills detected yet.</span>`;

    $("missing-chips").innerHTML = data.missing_core.length
      ? data.missing_core.map((s) => `<span class="chip miss">${escapeHtml(s)}</span>`).join("")
      : `<span class="chip ok">All core skills covered</span>`;

    // YouTube tutorials
    const ytEl = $("youtube-list");
    if (!data.learning_resources.length) {
      ytEl.innerHTML = `<p class="muted">Great job! No missing core skills found.</p>`;
    } else {
      ytEl.innerHTML = data.learning_resources
        .map((res) => {
          const links = res.videos
            .map(
              (v) =>
                `<a class="yt-link" href="${escapeHtml(v.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(v.type)}</a>`
            )
            .join("");
          return `<div class="yt-item">
            <div>
              <div class="yt-skill">${escapeHtml(res.skill)} <span class="muted">(${escapeHtml(res.priority)})</span></div>
              <div class="muted">${escapeHtml(res.videos[0]?.channel || "YouTube")}</div>
            </div>
            <div class="yt-links">${links}</div>
          </div>`;
        })
        .join("");
    }
  }

  /* ------------------------------------------------------------------------
     2. Improvements & Before/After ATS Comparison
     ------------------------------------------------------------------------ */
  function renderImprovements(data) {
    $("improve-empty").hidden = true;
    $("improve-content").hidden = false;

    const before = data.comparison.before;
    const after = data.comparison.after_projected;
    const gain = after - before;

    $("cmp-before").textContent = before;
    $("cmp-before-bar").style.width = `${before}%`;
    $("cmp-after").textContent = after;
    $("cmp-after-label").textContent = "After (Projected)";
    $("cmp-after-bar").style.width = `${after}%`;
    $("delta-badge").textContent = `+${gain} pts potential`;

    const suggEl = $("suggestions-list");
    suggEl.innerHTML = data.improvements.suggestions
      .map(
        (s) => `<div class="suggestion-item">
          <div class="suggestion-head">
            <span>${escapeHtml(s.title)}</span>
            <span class="badge">${escapeHtml(s.priority)}</span>
          </div>
          <p>${escapeHtml(s.detail)}</p>
        </div>`
      )
      .join("");

    $("improved-summary").textContent = data.improvements.improved_summary;
    $("sample-bullets").innerHTML = data.improvements.sample_bullets
      .map((b) => `<li>${escapeHtml(b)}</li>`)
      .join("");
  }

  async function runCompare() {
    if (!state.analysis) return;
    const afterText = $("after-resume-text").value.trim();
    if (afterText.length < 20) {
      showNotice("Paste your improved resume text to re-score.", true);
      return;
    }
    try {
      const resp = await apiFetch("/api/compare", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role: state.analysis.role,
          language: getLang(),
          before_score: state.analysis.ats_score,
          after_text: afterText,
        }),
      });
      const data = await resp.json();
      if (!resp.ok) {
        showNotice(data.error || "Comparison failed.", true);
        return;
      }
      $("cmp-after-label").textContent = "After (Verified)";
      $("cmp-after").textContent = data.after;
      $("cmp-after-bar").style.width = `${data.after}%`;
      const sign = data.delta >= 0 ? "+" : "";
      $("delta-badge").textContent = `${sign}${data.delta} pts verified`;
    } catch (_e) {
      showNotice("Error comparing resumes.", true);
    }
  }

  /* ------------------------------------------------------------------------
     3. Personalized Learning Roadmap
     ------------------------------------------------------------------------ */
  async function runRoadmap() {
    if (!$("rm-hours").reportValidity() || !$("rm-weeks").reportValidity()) return;
    const analysis = state.analysis;
    const missing = analysis ? analysis.missing_core : [];
    const role = analysis ? analysis.role : getRole();
    try {
      const resp = await apiFetch("/api/roadmap", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          role,
          missing_skills: missing,
          hours_per_day: Number($("rm-hours").value || 2),
          weeks: Number($("rm-weeks").value || 4),
          language: getLang(),
        }),
      });
      const data = await resp.json();
      if (!resp.ok) return showNotice(data.error || "Roadmap unavailable", true);
      if (analysis !== state.analysis) return;
      renderRoadmap(data, analysis);
    } catch (_e) {
      showNotice("Could not generate roadmap.", true);
    }
  }

  function renderRoadmap(data, analysis) {
    $("rm-hours").value = data.hours_per_day;
    $("rm-weeks").value = data.weeks;
    state.roadmap = data;
    state.roadmapAnalysis = analysis;
    $("send-to-tracker-btn").disabled = false;

    const meta = $("roadmap-meta");
    meta.hidden = false;
    meta.textContent = `${data.role} · ${data.weeks} weeks · ${data.hours_per_day} hrs/day · ~${data.total_hours} total hours (${data.language_name})`;

    $("roadmap-list").innerHTML = data.schedule
      .map(
        (wk) => `<div class="card week-card">
          <h3>Week ${wk.week}: ${escapeHtml(wk.focus)}</h3>
          <div class="week-hours">~${wk.hours} study hours</div>
          <ul>${wk.tasks.map((t) => `<li>${escapeHtml(t)}</li>`).join("")}</ul>
        </div>`
      )
      .join("");
  }

  function addTasks(tasks) {
    const existing = new Set(state.tracker.map(task => task.text.trim().toLowerCase()));
    const fresh = tasks.filter(text => {
      const key = text.trim().toLowerCase();
      if (existing.has(key)) return false;
      existing.add(key);
      return true;
    });
    if (state.tracker.length + fresh.length > 500) {
      showNotice("Your tracker holds 500 tasks. Clear completed tasks to make room.", true);
      return 0;
    }
    if (!fresh.length) {
      showNotice("Already in your tracker.");
      return 0;
    }
    let id = Math.max(Date.now(), ...state.tracker.map(task => Math.ceil(task.id)));
    for (const text of fresh) state.tracker.push({ id: ++id, text, done: false });
    return fresh.length;
  }

  function sendRoadmapToTracker() {
    if (!state.roadmap) return;
    const added = addTasks(state.roadmap.schedule.flatMap(wk =>
      wk.tasks.map(task => `Week ${wk.week}: ${task}`)));
    if (!added) return;
    saveJSON("sa-tracker", state.tracker);
    renderTracker();
    switchTab("tracker");
    showNotice(`Added ${added} ${added === 1 ? "task" : "tasks"} to your tracker.`);
    $("tab-tracker").focus();
  }

  /* ------------------------------------------------------------------------
     4. Skill Assessment Quiz
     ------------------------------------------------------------------------ */
  async function startQuiz() {
    const skills = state.analysis
      ? [...state.analysis.missing_core, ...state.analysis.matched_core]
      : [];
    try {
      const resp = await apiFetch("/api/quiz", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ role: getRole(), skills, limit: 6 }),
      });
      const data = await resp.json();
      state.quizQuestions = data.questions || [];
      $("quiz-result").hidden = true;
      $("quiz-title").textContent = `${state.quizQuestions.length} questions`;
      $("start-quiz-label").textContent = "New quiz";

      $("quiz-body").innerHTML =
        state.quizQuestions
          .map(
            (q, idx) => `<div class="quiz-q" data-q="${idx}">
              <div class="quiz-q-title">${idx + 1}. <span class="badge">${escapeHtml(q.skill)}</span> ${escapeHtml(q.question)}</div>
              <div class="quiz-opts">
                ${q.options
                  .map(
                    (opt, oi) =>
                      `<label class="quiz-opt"><input type="radio" name="q-${idx}" value="${oi}" /> <span>${escapeHtml(opt)}</span></label>`
                  )
                  .join("")}
              </div>
              <div class="quiz-exp" id="exp-${idx}" hidden></div>
            </div>`
          )
          .join("") +
        `<button type="button" id="submit-quiz-btn" class="btn btn-primary">Check answers</button>`;

      $("submit-quiz-btn").addEventListener("click", gradeQuiz);
    } catch (_e) {
      showNotice("Unable to load quiz questions.", true);
    }
  }

  function gradeQuiz() {
    let score = 0;
    state.quizQuestions.forEach((q, idx) => {
      const chosen = document.querySelector(`input[name="q-${idx}"]:checked`);
      const exp = $(`exp-${idx}`);
      const isRight = chosen && Number(chosen.value) === q.answer;
      if (isRight) score++;
      exp.hidden = false;
      exp.textContent = `${isRight ? "Correct." : `Incorrect (Answer: ${q.options[q.answer]}).`} ${q.explanation}`;
    });
    const pct = Math.round((score / state.quizQuestions.length) * 100);
    saveJSON("sa-quiz", {score, total: state.quizQuestions.length});
    const res = $("quiz-result");
    res.hidden = false;
    res.textContent = `Score: ${score} / ${state.quizQuestions.length} (${pct}%) — ${pct >= 75 ? "Great mastery!" : "Review the explanations and revisit the YouTube tutorials."}`;
    res.scrollIntoView({ block: "nearest" });
  }

  /* ------------------------------------------------------------------------
     5. Daily Learning Tracker
     ------------------------------------------------------------------------ */
  function renderTracker() {
    const list = $("tracker-list");
    const done = state.tracker.filter((t) => t.done).length;
    const total = state.tracker.length;
    const pct = total ? Math.round((done / total) * 100) : 0;

    $("tracker-progress-text").textContent = `${done} of ${total} · ${pct}% complete`;
    $("tracker-progress-bar").style.width = `${pct}%`;

    if (!total) {
      list.innerHTML = `<p class="muted">No tasks yet. Add a daily goal above or import tasks from your Roadmap.</p>`;
      return;
    }

    list.innerHTML = state.tracker
      .map(
        (t) => `<div class="tracker-item ${t.done ? "done" : ""}">
          <label>
            <input type="checkbox" ${t.done ? "checked" : ""} data-toggle-id="${t.id}" />
            <span>${escapeHtml(t.text)}</span>
          </label>
          <button type="button" class="link-btn" data-del-id="${t.id}">Remove</button>
        </div>`
      )
      .join("");

    list.querySelectorAll("[data-toggle-id]").forEach((cb) => {
      cb.addEventListener("change", () => {
        const item = state.tracker.find((t) => String(t.id) === cb.dataset.toggleId);
        if (item) item.done = cb.checked;
        saveJSON("sa-tracker", state.tracker);
        renderTracker();
      });
    });

    list.querySelectorAll("[data-del-id]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.tracker = state.tracker.filter((t) => String(t.id) !== btn.dataset.delId);
        saveJSON("sa-tracker", state.tracker);
        renderTracker();
      });
    });
  }

  /* ------------------------------------------------------------------------
     6. Multilingual Text & Voice Chatbot
     ------------------------------------------------------------------------ */
  function appendChat(text, sender, lang, request) {
    const box = $("chat-messages");
    const div = document.createElement("div");
    div.className = `chat-msg ${sender}`;
    div.textContent = text;
    if (sender === "bot" && lang) {
      div.lang = lang;
      speech.attach(div, lang, request);
    }
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  async function readReply(response, lang, request, pending) {
    const stream = response.body.pipeThrough(new TextDecoderStream());
    const reader = stream.getReader();
    let buffer = "", reply = "", content, continueSpeech;
    try {
      while (true) {
        const {value, done} = await reader.read();
        if (done) throw new Error("Incomplete response");
        buffer += value;
        const lines = buffer.split("\n");
        buffer = lines.pop();
        for (const line of lines) {
          const event = JSON.parse(line);
          if (event.error) return {error:event.error};
          if (event.done) return {reply, displayed:true};
          if (!content) {
            pending.remove();
            const bubble = document.createElement("div");
            bubble.className = "chat-msg bot";
            bubble.lang = lang;
            content = document.createTextNode(event.text);
            bubble.append(content);
            $("chat-messages").append(bubble);
            continueSpeech = speech.attach(bubble, lang, request);
          } else {
            content.appendData(" " + event.text);
            continueSpeech?.(event.text);
          }
          reply = content.data;
          $("chat-messages").scrollTop = $("chat-messages").scrollHeight;
        }
      }
    } finally { reader.releaseLock(); }
  }

  const turns = [];
  let sending = false;
  async function sendChat(message) {
    const trimmed = message.trim();
    if (!trimmed || sending) return;
    sending = true;
    speech.stop();
    const request = speech.generation;
    appendChat(trimmed, "user");
    $("chat-input").value = "";
    const send = $("chat-form").querySelector('[type="submit"]');
    send.disabled = true;
    $("new-chat").disabled = true;
    document.querySelector(".quick-prompts").hidden = true;
    const pending = document.createElement("div");
    pending.className = "chat-pending muted";
    pending.textContent = "Thinking…";
    $("chat-messages").append(pending);
    $("chat-messages").scrollTop = $("chat-messages").scrollHeight;

    const lang = getLang();
    const context = state.analysis
      ? {
          role: state.analysis.role,
          ats_score: state.analysis.ats_score,
          missing_skills: state.analysis.missing_core,
        }
      : { role: getRole() };

    try {
      const resp = await apiFetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed, language: lang, context, history: turns, stream:true }),
      });
      const data = resp.headers.get("content-type")?.includes("application/x-ndjson")
        ? await readReply(resp, lang, request, pending) : await resp.json();
      if (data.reply) {
        turns.push({question: trimmed.slice(0, 1000), answer: data.reply.slice(0, 1500)});
        if (turns.length > 6) turns.shift();
        if (!data.displayed) appendChat(data.reply, "bot", lang, request);
      } else appendChat(data.error || "Please try again.", "bot");
    } catch (_e) {
      appendChat("Network error reaching the advisor. Please try again.", "bot");
    } finally {
      pending.remove();
      sending = false;
      send.disabled = false;
      $("new-chat").disabled = false;
      $("new-chat").hidden = false;
    }
  }

  function initVoiceInput() {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const micBtn = $("voice-mic-btn");
    if (!SpeechRec) {
      micBtn.title = "Voice input not supported in this browser (use Chrome/Edge/Safari)";
      micBtn.addEventListener("click", () => {
        showNotice("Voice input is not supported in this browser. Try Chrome or Safari.", true);
      });
      return;
    }

    const recognition = new SpeechRec();
    recognition.interimResults = false;
    let listening = false;

    recognition.onstart = () => {
      listening = true;
      micBtn.classList.add("listening");
    };
    recognition.onend = () => {
      listening = false;
      micBtn.classList.remove("listening");
    };
    recognition.onerror = () => {
      listening = false;
      micBtn.classList.remove("listening");
      showNotice("Could not capture audio. Check microphone permissions.", true);
    };
    recognition.onresult = (event) => {
      const transcript = event.results[0][0].transcript;
      $("chat-input").value = transcript;
      sendChat(transcript);
    };

    micBtn.addEventListener("click", () => {
      if (listening) {
        recognition.stop();
        return;
      }
      speech.stop();
      recognition.lang = SPEECH_MAP[getLang()] || "en-US";
      recognition.start();
    });
  }

  /* ------------------------------------------------------------------------
     PDF Report Export
     ------------------------------------------------------------------------ */
  async function exportPdf() {
    if (!state.analysis) {
      showNotice("Analyze a resume first before exporting a PDF report.", true);
      return;
    }
    try {
      const roadmap = state.roadmapAnalysis === state.analysis ? state.roadmap : null;
      const resp = await apiFetch("/api/report/pdf", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ analysis: state.analysis, roadmap }),
      });
      if (!resp.ok) throw new Error("PDF generation failed");
      const blob = await resp.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `skilladvisor-report.pdf`;
      a.click();
      URL.revokeObjectURL(url);
      showNotice("Career Report PDF downloaded.");
    } catch (_e) {
      showNotice("Could not generate PDF report.", true);
    }
  }

  /* ------------------------------------------------------------------------
     Boot
     ------------------------------------------------------------------------ */
  document.addEventListener("DOMContentLoaded", () => {
    initTheme();
    initTabs();
    initResumeInput();
    initLanguageSync();
    // Viva questions start in English. Playback follows the current selector.
    $("evidence-rows").addEventListener("toggle", ({ target }) => {
      const question = target.querySelector(".viva-question");
      if (!question) return;
      if (target.open && !question.querySelector("button")) speech.attach(question, "en");
      if (!target.open && question.querySelector(".playing")) speech.stop();
    }, true);
    $("evidence-form").addEventListener("submit", () => speech.stop());
    $("evidence-form").addEventListener("input", () => speech.stop());
    function openLinkedTab() {
      const tab = location.hash.slice(1);
      if (tab === "report" || tab === "tutorials") {
        switchTab("analyzer");
        const report = tab === "report";
        if (!state.analysis) {
          showNotice(report ? "Analyze a resume to unlock the PDF report." : "Analyze a resume to see recommended tutorials.");
          return;
        }
        const target = $(report ? "export-pdf-btn" : "youtube-list");
        target.scrollIntoView({ block: "center" });
        if (report) target.focus({ preventScroll: true });
      } else if (document.getElementById("tab-" + tab)) switchTab(tab);
    }
    window.addEventListener("hashchange", openLinkedTab);
    initVoiceInput();
    renderTracker();

    // Restore last analysis if available
    const last = loadJSON("sa-last-analysis", null);
    if (last && last.ats_score !== undefined) {
      const roleSelect = $("role-select");
      if (Array.from(roleSelect.options).some((option) => option.value === last.role)) {
        roleSelect.value = last.role;
      }
      state.analysis = last;
      renderAnalysis(last);
      renderImprovements(last);
    }

    const goal = $("daily-goal-hours");
    goal.value = loadJSON("sa-goal", 2);
    goal.addEventListener("change", () => {
      if (!goal.reportValidity()) return;
      saveJSON("sa-goal", goal.valueAsNumber);
      if (!state.roadmap) $("rm-hours").value = Math.min(goal.valueAsNumber, 8);
    });
    $("rm-hours").value = Math.min(goal.valueAsNumber, 8);
    const plan = loadJSON("sa-roadmap", null);
    if (plan?.schedule && (!state.analysis || plan.role === state.analysis.role)) renderRoadmap(plan, state.analysis);
    openLinkedTab();
    $("analyze-btn").addEventListener("click", () => runAnalyze(true));
    function bindAction(id, action) {
      const button = $(id);
      button.addEventListener("click", async () => {
        button.disabled = true;
        button.setAttribute("aria-busy", "true");
        try {
          await action();
        } finally {
          button.removeAttribute("aria-busy");
          button.disabled = false;
        }
      });
    }
    bindAction("compare-btn", runCompare);
    bindAction("generate-roadmap-btn", runRoadmap);
    $("send-to-tracker-btn").addEventListener("click", sendRoadmapToTracker);
    bindAction("start-quiz-btn", startQuiz);
    bindAction("export-pdf-btn", exportPdf);

    $("copy-rewrite-btn").addEventListener("click", async () => {
      const summary = $("improved-summary").textContent;
      const bullets = Array.from($("sample-bullets").querySelectorAll("li"))
        .map((li) => `- ${li.textContent}`)
        .join("\n");
      try {
        await navigator.clipboard.writeText(`${summary}\n\n${bullets}`);
        showNotice("Improved summary and bullets copied to clipboard.");
      } catch (_e) {
        showNotice("Could not copy the rewrite.", true);
      }
    });

    $("tracker-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const val = $("tracker-input").value.trim();
      if (!val) return;
      if (!addTasks([val])) return;
      $("tracker-input").value = "";
      saveJSON("sa-tracker", state.tracker);
      renderTracker();
    });

    $("clear-done-btn").addEventListener("click", () => {
      state.tracker = state.tracker.filter((t) => !t.done);
      saveJSON("sa-tracker", state.tracker);
      renderTracker();
    });

    $("new-chat").addEventListener("click", () => {
      speech.stop();
      turns.length = 0;
      $("chat-messages").replaceChildren($("chat-greeting"));
      $("new-chat").hidden = true;
      document.querySelector(".quick-prompts").hidden = false;
      $("chat-input").value = "";
      const greeting = $("chat-greeting");
      greeting.lang = getLang();
      greeting.textContent = $("global-language").selectedOptions[0].dataset.greeting;
      speech.attach(greeting, getLang());
      $("chat-input").focus();
    });

    $("chat-form").addEventListener("submit", (e) => {
      e.preventDefault();
      sendChat($("chat-input").value);
    });

    document.querySelectorAll("[data-prompt]").forEach((btn) => {
      btn.addEventListener("click", () => sendChat(btn.dataset.prompt));
    });
  });
})();
