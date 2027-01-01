// Sections and list rows rise into place the first time they scroll into view.
// Only content below the fold is hidden, and only once this script is running,
// so nothing can stay invisible if JavaScript fails.
(() => {
  if (document.documentElement.dataset.motion === 'off' || !('IntersectionObserver' in window)) return;

  const observer = new IntersectionObserver((entries) => {
    entries.filter((entry) => entry.isIntersecting).forEach((entry, index) => {
      entry.target.style.setProperty('--order', index);
      entry.target.classList.add('is-visible');
      observer.unobserve(entry.target);
    });
  }, { rootMargin: '0px 0px -8% 0px' });

  const selector = '.split > h2, .row, .skills li, .more, .facts > div, .subsection, .split .actions';
  document.querySelectorAll(selector).forEach((element) => {
    if (element.getBoundingClientRect().top < innerHeight) return;
    element.classList.add('reveal');
    observer.observe(element);
  });
})();
