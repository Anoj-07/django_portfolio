// The theme itself is applied by a small inline script in base.html, before
// first paint. This file handles switching it and guarding form submits.
(() => {
  const root = document.documentElement;
  const toggle = document.getElementById('theme-toggle');

  const describe = () => {
    const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
    toggle.setAttribute('aria-label', `Switch to ${next} theme`);
    toggle.title = `Switch to ${next} theme`;
  };

  toggle.addEventListener('click', () => {
    root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('theme-choice', root.dataset.theme); } catch (e) { /* storage blocked */ }
    describe();
  });
  describe();

  // Prevent double submits, and show that something is happening.
  document.querySelectorAll('form[method="post"]').forEach((form) => {
    const button = form.querySelector('button[type="submit"]');
    const label = button.textContent;
    form.addEventListener('submit', () => {
      button.disabled = true;
      button.textContent = 'Sending…';
    });
    // Restore the button when the visitor comes back with the Back button.
    window.addEventListener('pageshow', () => {
      button.disabled = false;
      button.textContent = label;
    });
  });
})();
