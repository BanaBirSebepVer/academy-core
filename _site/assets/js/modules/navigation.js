/**
 * Navigation Module
 * Handles mobile drawer toggle, overlay dismiss, and submenu accordion behavior
 */

function initNavigation() {
  const sidebar = document.getElementById('sidebar');
  const main = document.getElementById('main');
  const overlay = document.getElementById('overlay');
  const mobileToggles = document.querySelectorAll('a.mobilemenu');

  function closeDrawer() {
    if (sidebar) sidebar.classList.remove('sidebar-open');
    if (main) main.classList.remove('sideIn');
    if (overlay) overlay.classList.remove('active');
  }

  mobileToggles.forEach(function (toggle) {
    toggle.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();
      if (sidebar) sidebar.classList.toggle('sidebar-open');
      if (main) main.classList.toggle('sideIn');
      if (overlay) overlay.classList.toggle('active');
    });
  });

  if (overlay) {
    overlay.addEventListener('click', closeDrawer);
  }

  // Submenu toggle for expandable menu items
  const triggers = document.querySelectorAll('#navigation li.menu-item-has-children > span.submenu-trigger');
  triggers.forEach(function (trigger) {
    trigger.addEventListener('click', function (e) {
      e.preventDefault();
      const parent = trigger.parentElement;
      if (!parent) return;
      const isOpen = parent.classList.toggle('open');
      const subMenu = parent.querySelector(':scope > ul.sub-menu');
      if (subMenu) {
        subMenu.style.display = isOpen ? 'block' : 'none';
      }
    });
  });

  // Ensure active submenu remains expanded on load
  document.querySelectorAll('#navigation li.menu-item-has-children.open > ul.sub-menu').forEach(function (subMenu) {
    subMenu.style.display = 'block';
  });

  // Close mobile drawer when clicking a link on mobile screens
  document.querySelectorAll('#navigation a').forEach(function (link) {
    link.addEventListener('click', function () {
      if (window.innerWidth <= 991 && link.parentElement && !link.parentElement.classList.contains('menu-item-has-children')) {
        closeDrawer();
      }
    });
  });
}

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', initNavigation);
} else {
  initNavigation();
}

export default initNavigation;
