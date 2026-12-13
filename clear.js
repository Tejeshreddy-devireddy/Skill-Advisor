document.getElementById('clear-progress')?.addEventListener('click', () => {
  if (!confirm('Remove your analysis, roadmap, quiz score, tasks and goal from this browser?')) return;
  for (const key of Object.keys(localStorage)) if (key.startsWith('sa-pages-')) localStorage.removeItem(key);
  location.reload();
});
