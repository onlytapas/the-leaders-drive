/* Applies the saved light/dark choice before the page paints, so there is no flash of the wrong theme. */
(function () {
  'use strict';
  try {
    if (localStorage.getItem('leaders-drive:theme') === 'light') {
      document.documentElement.setAttribute('data-theme', 'light');
    }
  } catch (e) {
    // Storage can be blocked (private mode, strict settings). Dark is the default, so nothing to do.
  }
})();
