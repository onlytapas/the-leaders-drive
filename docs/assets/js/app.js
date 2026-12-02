/*
 * The Leader's Drive: renders the path, night listening and quote cards from assets/data/path.json,
 * and wires up the theme toggle, step check-boxes, flip cards and scroll reveals.
 *
 * Every value from the data file is escaped before it reaches the DOM. The only markup the data may
 * carry is **bold**, which is converted after escaping.
 */
(function () {
  'use strict';

  var DATA_URL = 'assets/data/path.json';
  var THEME_KEY = 'leaders-drive:theme';
  var STEPS_KEY = 'leaders-drive:done-steps';

  var LINKS = {
    spotify: { href: 'https://open.spotify.com/episode/', label: 'Spotify' },
    youtube: { href: 'https://www.youtube.com/watch?v=', label: 'YouTube · watch' }
  };

  var ICONS = {
    spotify: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5L8 5.5Z"/></svg>',
    youtube: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">' +
      '<rect x="3" y="5.5" width="18" height="13" rx="3"/><path d="M10.5 9.5v5l4-2.5-4-2.5Z" fill="currentColor"/></svg>',
    flip: '<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true">' +
      '<path d="M4 12a8 8 0 0 1 14-5.3M20 12a8 8 0 0 1-14 5.3"/><path d="M18 3v4h-4M6 21v-4h4"/></svg>'
  };

  // ---------- helpers ----------

  function $(id) { return document.getElementById(id); }

  function esc(value) {
    return String(value)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  /** Escapes text, then turns **bold** into <strong>. */
  function rich(text) {
    return esc(text).replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
  }

  /** "m:ss" or "h:mm:ss" to minutes. */
  function minutes(duration) {
    return duration.split(':').reduce(function (total, part) { return total * 60 + Number(part); }, 0) / 60;
  }

  function pad(n) { return n < 10 ? '0' + n : String(n); }

  var storage = {
    read: function (key, fallback) {
      try {
        var raw = localStorage.getItem(key);
        return raw === null ? fallback : JSON.parse(raw);
      } catch (e) {
        return fallback;
      }
    },
    write: function (key, value) {
      try { localStorage.setItem(key, JSON.stringify(value)); } catch (e) { /* storage blocked: keep going */ }
    }
  };

  // ---------- templates ----------

  function itemHTML(item) {
    var link = LINKS[item.type];
    if (!link) return '';
    return '<a class="item ' + (item.type === 'spotify' ? 'sp' : 'yt') + '" href="' + link.href + encodeURIComponent(item.id) +
      '" target="_blank" rel="noopener noreferrer">' +
      '<span class="play">' + ICONS[item.type] + '</span>' +
      '<span><span class="t">' + esc(item.title) + '</span>' +
      '<span class="m">' + esc(item.speaker) + ' · ' + esc(item.show) + ' · ' + esc(item.duration) + ' · ' + link.label + '</span>' +
      '<span class="w">' + esc(item.why) + '</span></span></a>';
  }

  function chapterRowHTML(chapter) {
    return '<tr class="chapter" id="' + esc(chapter.id) + '"><td colspan="4">' +
      '<span class="ch-k">' + esc(chapter.label) + '</span>' +
      '<h3>' + esc(chapter.title) + ': <em>' + esc(chapter.highlight) + '</em></h3>' +
      '<p>' + esc(chapter.summary) + '</p></td></tr>';
  }

  /** Stable key for a step, so ticks stay on the right step when steps are added or reordered. */
  function stepKey(chapter, step) {
    return chapter.id + ':' + step.title.toLowerCase().replace(/[^a-z0-9]+/g, '-');
  }

  function stepRowHTML(step, n, key, done) {
    var total = step.items.reduce(function (sum, item) { return sum + minutes(item.duration); }, 0);
    return '<tr class="week' + (done ? ' done' : '') + '" id="step-' + n + '">' +
      '<td class="wk"><small class="st">Step</small><b>' + pad(n) + '</b>' +
      '<span class="hrs">~' + Math.round(total) + ' min of listening</span>' +
      '<label><input type="checkbox" data-step="' + esc(key) + '"' + (done ? ' checked' : '') + '> Done</label></td>' +
      '<td class="theme-cell"><h4>' + esc(step.title) + '</h4><p>' + esc(step.summary) + '</p></td>' +
      '<td><div class="items">' + step.items.map(itemHTML).join('') + '</div></td>' +
      '<td class="do"><ul>' + step.actions.map(function (a) { return '<li>' + rich(a) + '</li>'; }).join('') + '</ul></td></tr>';
  }

  function quoteHTML(q) {
    return '<button class="flip reveal" type="button" aria-label="Reveal the quote about ' + esc(q.theme) + '">' +
      '<span class="inner">' +
      '<span class="face front"><span class="k">' + esc(q.theme) + '</span>' +
      '<h3>' + esc(q.question) + ' <em>' + esc(q.highlight) + '</em></h3>' +
      '<small>Tap to reveal ' + ICONS.flip + '</small></span>' +
      '<span class="face back"><q>' + esc(q.quote) + '</q><cite>— ' + esc(q.author) + '</cite></span>' +
      '</span></button>';
  }

  // ---------- render ----------

  function render(data) {
    var done = storage.read(STEPS_KEY, {});
    var rows = [];
    var nav = [];
    var n = 0;

    data.chapters.forEach(function (chapter) {
      nav.push('<a href="#' + esc(chapter.id) + '">' + esc(chapter.label) + ': ' + esc(chapter.title) + '</a>');
      rows.push(chapterRowHTML(chapter));
      chapter.steps.forEach(function (step) {
        n += 1;
        var key = stepKey(chapter, step);
        rows.push(stepRowHTML(step, n, key, Boolean(done[key])));
      });
    });

    $('planBody').innerHTML = rows.join('');
    $('chapterNav').innerHTML = nav.join('');
    $('nightList').innerHTML = data.night.map(itemHTML).join('');
    $('flips').innerHTML = data.quotes.map(quoteHTML).join('');

    $('planBody').addEventListener('change', function (e) {
      var key = e.target.getAttribute('data-step');
      if (!key) return;
      done[key] = e.target.checked;
      e.target.closest('tr').classList.toggle('done', e.target.checked);
      storage.write(STEPS_KEY, done);
    });

    document.querySelectorAll('.flip').forEach(function (card) {
      card.addEventListener('click', function () { card.classList.toggle('open'); });
    });
  }

  function showError() {
    $('planBody').innerHTML = '<tr><td class="status" colspan="4">The path could not be loaded. Please refresh the page.</td></tr>';
  }

  // ---------- page behaviour ----------

  function initTheme() {
    var root = document.documentElement;
    $('themeToggle').addEventListener('click', function () {
      var next = root.getAttribute('data-theme') === 'light' ? 'dark' : 'light';
      if (next === 'light') root.setAttribute('data-theme', 'light');
      else root.removeAttribute('data-theme');
      try { localStorage.setItem(THEME_KEY, next); } catch (e) { /* storage blocked: theme still switches */ }
    });
  }

  function initSpotlight() {
    if (!window.matchMedia('(hover: hover)').matches) return;
    document.querySelectorAll('.glass').forEach(function (el) {
      el.addEventListener('pointermove', function (e) {
        var r = el.getBoundingClientRect();
        el.style.setProperty('--mx', (e.clientX - r.left) + 'px');
        el.style.setProperty('--my', (e.clientY - r.top) + 'px');
      });
    });
  }

  function initReveal() {
    var items = Array.prototype.slice.call(document.querySelectorAll('.reveal:not(.in)'));
    var show = function (el) { el.classList.add('in'); };

    // Anything taller than the screen (like the path table on a phone) is shown straight away:
    // it can never be fully in view, so fading it in only risks leaving it hidden.
    items = items.filter(function (el) {
      if (el.offsetHeight > window.innerHeight) {
        show(el);
        return false;
      }
      return true;
    });

    if (!('IntersectionObserver' in window)) {
      items.forEach(show);
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          show(entry.target);
          io.unobserve(entry.target);
        }
      });
    }, {
      // Reveal as soon as any part is on screen. A percentage threshold never fires for sections
      // taller than the screen (the path table on a phone is many screens tall).
      threshold: 0,
      rootMargin: '0px 0px -40px 0px'
    });
    items.forEach(function (el) { io.observe(el); });
  }

  initTheme();

  // 'no-cache' revalidates with the server every time, so content updates show up straight away.
  fetch(DATA_URL, { cache: 'no-cache' })
    .then(function (res) {
      if (!res.ok) throw new Error('HTTP ' + res.status);
      return res.json();
    })
    .then(render)
    .catch(showError)
    .then(function () {
      initSpotlight();
      initReveal();
    });
})();
