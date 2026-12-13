const dialog = document.querySelector("#tool-dialog");
const root = document.documentElement;

function resetLoading() {
  root.classList.remove("navigating");
  document.querySelectorAll("button[data-original]").forEach(button => {
    button.innerHTML = button.dataset.original;
    delete button.dataset.original;
    button.disabled = false;
    button.removeAttribute("aria-busy");
  });
}
window.addEventListener("pageshow", resetLoading);
window.addEventListener("load", () => root.classList.add("loaded"));

document.addEventListener("submit", event => {
  if (event.defaultPrevented) return;
  const button = event.submitter || event.target.querySelector("button.btn");
  if (button.disabled) return event.preventDefault();
  button.dataset.original = button.innerHTML;
  button.disabled = true;
  button.setAttribute("aria-busy", "true");
  button.textContent = ({"/login":"Signing in…", "/signup":"Creating account…"})[location.pathname] || "Signing out…";
  root.classList.add("navigating");
});

document.addEventListener("click", event => {
  const link = event.target.closest("a[href]");
  if (!link || event.defaultPrevented || event.button !== 0 || event.metaKey ||
      event.ctrlKey || event.shiftKey || event.altKey || link.target) return;
  if (dialog?.showModal && link.hasAttribute("data-title")) {
    event.preventDefault();
    dialog.querySelector(".heading-icon").replaceChildren(link.querySelector("svg").cloneNode(true));
    dialog.querySelector("h2").textContent = link.dataset.title;
    const value = link.querySelector(".dashboard-stat-value")?.textContent;
    dialog.querySelector("p").textContent = link.dataset.detail ||
      (value === "—" ? "" : value + " · ") + link.querySelector(".dashboard-stat-note").textContent;
    dialog.querySelector("a").href = link.href;
    dialog.showModal();
    return;
  }
  if (link.pathname !== location.pathname) {
    dialog?.close();
    root.classList.add("navigating");
  }
});
if (dialog) {
  function dismiss() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || !dialog.getAnimations) {
      dialog.close();
      return;
    }
    if (dialog.classList.contains("closing")) return;
    dialog.classList.add("closing");
    const exit = dialog.getAnimations().find(a => a.animationName === "close-preview");
    const finish = () => {
      dialog.classList.remove("closing");
      dialog.close();
    };
    if (exit) exit.finished.then(finish, finish);
    else finish();
  }
  dialog.querySelector("button").onclick = dismiss;
  dialog.addEventListener("cancel", event => {
    event.preventDefault();
    dismiss();
  });
  dialog.addEventListener("click", event => {
    if (event.target === dialog) dismiss();
  });
}
