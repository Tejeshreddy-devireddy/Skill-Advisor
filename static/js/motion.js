// Reveal only offscreen elements. No content depends on an animation completing.
(() => {
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  if (!Element.prototype.animate) return;
  const easing = "cubic-bezier(.2,.8,.24,1)";
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      let index = 0;
      for (const entry of entries) {
        if (!entry.isIntersecting) continue;
        const node = entry.target;
        observer.unobserve(node);
        if (reduced.matches || node.matches(":focus-within")) continue;
        node.animate([
          {opacity: .25, translate: "0 16px"},
          {opacity: 1, translate: "0 0"}
        ], {duration: 420, delay: Math.min(index++, 3) * 45, easing, fill:"backwards"});
      }
    });
    const sections = ".landing-feature, .landing-steps li, .landing-section-heading, .landing-questions details, .landing-end, .dashboard-tool, .dashboard-learning, .panel .card";
    document.querySelectorAll(sections).forEach(node => {
      if (node.getBoundingClientRect().top >= innerHeight) observer.observe(node);
    });
  }

  const presses = new WeakMap();
  document.addEventListener("click", event => {
    if (reduced.matches) return;
    const target = event.target.closest("button, summary, .landing-feature, .dashboard-tool, .dashboard-stat, .dashboard-button, .btn, .btn-icon");
    if (!target) return;
    presses.get(target)?.cancel();
    presses.set(target, target.animate([
      {scale:"1"}, {scale:".967", offset:.24}, {scale:"1.012", offset:.68}, {scale:"1"}
    ], {duration: 280, easing:"ease-out"}));
  }, true);
})();
