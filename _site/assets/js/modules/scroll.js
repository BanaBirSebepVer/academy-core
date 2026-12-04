/**
 * Smooth Scrolling Module
 * Handles smooth scrolling for in-page anchor navigation with offset calculation
 */

function initSmoothScroll() {
  const anchors = document.querySelectorAll('a[href*="#"]:not([href="#"]):not([href="#sidebar"])');
  anchors.forEach(function (anchor) {
    anchor.addEventListener('click', function (e) {
      if (
        location.pathname.replace(/^\//, '') === anchor.pathname.replace(/^\//, '') &&
        location.hostname === anchor.hostname &&
        anchor.hash
      ) {
        const id = decodeURIComponent(anchor.hash.slice(1));
        const target = document.getElementById(id) || document.querySelector(`[name="${CSS.escape(id)}"]`);
        if (target) {
          e.preventDefault();
          const rect = target.getBoundingClientRect();
          const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
          window.scrollTo({
            top: Math.max(0, rect.top + scrollTop - 30),
            behavior: 'smooth'
          });
        }
      }
    });
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initSmoothScroll);
} else {
  initSmoothScroll();
}

export default initSmoothScroll;
