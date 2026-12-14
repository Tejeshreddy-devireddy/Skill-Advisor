function leave() {
  document.body.hidden = true;
  location.replace("/login");
}

let expiry;
function resetTimer() {
  clearTimeout(expiry);
  expiry = setTimeout(leave, 30 * 60 * 1000);
}

if (typeof window !== "undefined") {
  resetTimer();
  window.addEventListener("pageshow", event => {
    if (event.persisted) location.reload();
  });
  window.addEventListener("storage", event => {
    if (event.key === "sa-signout") leave();
  });
  document.querySelector('form[action="/logout"]')?.addEventListener("submit", async event => {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      const response = await fetch(form.action, {method:"POST", body:new FormData(form)});
      if (!response.ok) throw new Error();
    } catch {
      form.submit();
      return;
    }
    try { localStorage.setItem("sa-signout", String(Date.now())); } catch {}
    location.replace("/");
  });
}

export async function apiFetch(url, options = {}) {
  const headers = new Headers(options.headers);
  headers.set("X-CSRF-Token", document.querySelector('meta[name="csrf-token"]').content);
  const response = await fetch(url, {...options, headers});
  if (response.status === 401) leave();
  else if (response.status === 403) location.reload();
  else if (response.ok) resetTimer();
  return response;
}
