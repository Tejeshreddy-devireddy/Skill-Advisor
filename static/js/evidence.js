import { apiFetch } from "./session.js";
const form = document.getElementById("evidence-form");

if (form) {
  const role = form.elements.namedItem("role");
  const resume = form.elements.namedItem("resume_text");
  const job = form.elements.namedItem("job_text");
  const example = document.getElementById("evidence-example");
  const submit = document.getElementById("evidence-submit");
  const submitLabel = document.getElementById("evidence-submit-label");
  const error = document.getElementById("evidence-error");
  const empty = document.getElementById("evidence-empty");
  const emptyTitle = document.getElementById("evidence-empty-title");
  const emptyMessage = document.getElementById("evidence-empty-message");
  const results = document.getElementById("evidence-results");
  const rows = document.getElementById("evidence-rows");
  const status = document.getElementById("evidence-status");

  const labels = {
    demonstrated: "Demonstrated",
    listed: "Listed",
    missing: "Missing",
  };

  const badgeClasses = {
    demonstrated: "badge-success",
    listed: "evidence-badge-listed",
    missing: "evidence-badge-missing",
  };

  function practiceQuestion(skill) {
    switch (skill.status) {
      case "demonstrated":
        return `Looking at the evidence above, how did you use ${skill.name}, what did you own, and what changed as a result?`;
      case "listed":
        return `You list ${skill.name} in your resume. What is one specific task where you used it, and what was the outcome?`;
      default:
        return `What small project would you build to practice ${skill.name} for this role, and how would you check your work?`;
    }
  }

  function skillRow(skill) {
    const details = document.createElement("details");
    details.className = "evidence-row";
    const summary = document.createElement("summary");
    const name = document.createElement("strong");
    name.textContent = skill.name;
    const badge = document.createElement("span");
    badge.classList.add("badge", badgeClasses[skill.status]);
    badge.textContent = labels[skill.status];
    summary.append(name, badge);

    const body = document.createElement("div");
    body.className = "evidence-row-body";
    const evidence = document.createElement(skill.evidence ? "blockquote" : "p");
    evidence.textContent = skill.evidence || "No matching resume text found.";
    const practice = document.createElement("div");
    const label = document.createElement("strong");
    label.textContent = "Viva practice";
    const question = document.createElement("p");
    question.className = "viva-question";
    question.textContent = practiceQuestion(skill);
    practice.append(label, question);
    body.append(evidence, practice);
    details.append(summary, body);
    return details;
  }

  function showEmpty(title, message) {
    results.hidden = true;
    emptyTitle.textContent = title;
    emptyMessage.textContent = message;
    empty.hidden = false;
  }

  function showResults(data) {
    if (data.skills.length === 0) {
      const message = "Try a fuller job description or choose a role that better matches the posting.";
      showEmpty("No role skills found in this posting", message);
      status.textContent = `No role skills found. ${message}`;
      return;
    }

    document.getElementById("evidence-coverage").textContent = `${data.coverage}%`;
    document.getElementById("evidence-demonstrated").textContent = `${data.demonstrated} / ${data.skills.length}`;
    rows.replaceChildren(...data.skills.map(skillRow));
    empty.hidden = true;
    results.hidden = false;
    status.textContent = `Skill coverage ${data.coverage} percent. ${data.demonstrated} of ${data.skills.length} skills demonstrated.`;
  }

  function markEdited() {
    error.hidden = true;
    status.textContent = "";
    showEmpty("Ready to compare", "Check both documents to see which skills have evidence.");
  }

  form.addEventListener("input", markEdited);

  example.addEventListener("click", () => {
    role.value = "Data Analyst";
    resume.value = [
      "Junior Data Analyst | Campus operations project",
      "Built SQL queries to track weekly enrollment for three departments.",
      "Created Power BI dashboards that reduced weekly reporting time by two hours.",
      "Skills: Excel, Python",
    ].join("\n");
    job.value = "We are hiring a Data Analyst to build Power BI dashboards and write SQL queries. You will use Excel, Python, and Statistics to explain business trends.";
    form.requestSubmit();
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (submit.disabled) return;

    error.hidden = true;
    status.textContent = "";
    const payload = {
      role: role.value,
      resume_text: resume.value.trim(),
      job_text: job.value.trim(),
    };
    if (!payload.resume_text || !payload.job_text) {
      error.textContent = "Enter both your resume and the job description.";
      error.hidden = false;
      (payload.resume_text ? job : resume).focus();
      return;
    }

    const controls = [role, resume, job, example, submit];
    controls.forEach((control) => { control.disabled = true; });
    submitLabel.textContent = "Checking evidence…";
    showEmpty("Checking evidence", "Comparing your resume with the skills in the posting.");

    try {
      const response = await apiFetch("/api/evidence", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "The comparison could not be completed.");
      showResults(data);
      if (matchMedia("(max-width: 760px)").matches && !form.closest(".panel").hidden) {
        results.closest(".evidence-report").scrollIntoView({ block: "start" });
      }
    } catch (cause) {
      showEmpty("Comparison unavailable", "Check your documents and try again.");
      error.textContent = cause instanceof SyntaxError
        ? "The comparison could not be completed."
        : cause.message;
      error.hidden = false;
    } finally {
      controls.forEach((control) => { control.disabled = false; });
      submitLabel.textContent = "Check skill evidence";
    }
  });
}
