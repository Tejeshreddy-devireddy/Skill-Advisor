(() => {
  const host = "https://skill-advisor-2cz5.onrender.com";
  const modal = document.getElementById("connect");
  const retry = document.getElementById("retry-connect");
  const status = document.getElementById("connect-status");
  const routes = new Set(["login", "signup", "dashboard", "workspace"]);
  let destination, warming, readyUntil = 0;

  // A decoded asset confirms the server returned app content, even across origins.
  function probe() {
    return new Promise(resolve => {
      const image = new Image();
      const timer = setTimeout(() => finish(false), 15000);
      function finish(ok) {
        clearTimeout(timer);
        image.onload = image.onerror = null;
        resolve(ok);
      }
      image.onload = () => finish(true);
      image.onerror = () => finish(false);
      image.src = host + "/static/images/logo-mark.svg?start=" + Date.now();
    });
  }

  async function connect() {
    const deadline = Date.now() + 90000;
    do {
      if (await probe()) {
        readyUntil = Date.now() + 60000;
        return true;
      }
      await new Promise(resolve => setTimeout(resolve, 3500));
    } while (destination && Date.now() < deadline);
    return false;
  }

  function warm() {
    if (readyUntil > Date.now()) return Promise.resolve(true);
    return warming ??= connect().finally(() => { warming = null; });
  }

  async function open(route) {
    destination = route;
    retry.hidden = true;
    status.textContent = "Starting the app. After a quiet period, this can take about a minute.";
    document.getElementById("tool-dialog")?.close();
    if (Date.now() >= readyUntil && !modal.open) modal.showModal();
    const ready = await warm();
    if (destination !== route) return;
    if (ready) {
      destination = null;
      location.assign(host + "/" + route);
    } else {
      status.textContent = "We couldn’t reach SkillAdvisor. Check your connection and try again.";
      retry.hidden = false;
    }
  }

  function cancel() {
    destination = null;
    modal.close();
  }
  modal.addEventListener("cancel", cancel);
  document.getElementById("cancel-connect").onclick = cancel;
  retry.onclick = () => open(destination);
  window.addEventListener("pageshow", event => {
    if (event.persisted) { cancel(); readyUntil = 0; }
  });
  document.addEventListener("click", event => {
    const link = event.target.closest("a[href]");
    if (!link || link.hasAttribute("data-title") || event.defaultPrevented ||
        event.button || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const url = new URL(link.href);
    const route = url.pathname.split("/").pop().replace(/\.html$/, "");
    if (!routes.has(route) || url.origin !== location.origin ||
        link.getAttribute("href").startsWith("#")) return;
    event.preventDefault();
    open(route + url.hash);
  });
  const initial = location.pathname.split("/").pop().replace(/\.html$/, "");
  if (routes.has(initial)) {
    const route = initial + location.hash;
    history.replaceState(null, "", "./");
    open(route);
  } else warm();
})();
