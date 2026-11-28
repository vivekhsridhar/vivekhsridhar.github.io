(() => {
  document.body.classList.add('js-ready');
  document.querySelectorAll('.video-play').forEach((play) => {
    play.addEventListener('click', () => {
      const wrapper = play.closest('[data-video-url]');
      const frame = document.createElement('iframe');
      const url = new URL(wrapper.dataset.videoUrl);
      url.searchParams.set('autoplay', '1');
      frame.src = url.href;
      frame.title = wrapper.dataset.videoTitle;
      frame.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.allowFullscreen = true;
      wrapper.replaceChildren(frame);
    });
  });
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(({ target, isIntersecting }) => {
        if (isIntersecting) target.play().catch(() => {});
        else target.pause();
      });
    }, { threshold: 0.5 });
    document.querySelectorAll('[data-preview-video]').forEach((video) => observer.observe(video));
  }
  const button = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.site-navigation');
  if (!button || !nav) return;
  button.hidden = false;
  function setMenu(open) {
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
    document.body.classList.toggle('menu-open', open);
  }
  button.addEventListener('click', () => setMenu(button.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      button.focus();
    }
  });
  document.addEventListener('click', (event) => {
    if (!nav.contains(event.target) && !button.contains(event.target)) setMenu(false);
  });
  window.matchMedia('(min-width: 761px)').addEventListener('change', (event) => {
    if (event.matches) setMenu(false);
  });
})();
