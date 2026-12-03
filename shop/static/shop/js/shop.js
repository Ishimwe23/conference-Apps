/* Atelier — interaction layer: cursor, reveal, parallax, bag tray, curtain wipe. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;

  /* ---------------------------------------------------------------------
     Custom cursor — a hollow circle that fills on interactive elements
     --------------------------------------------------------------------- */
  if (finePointer && !reduceMotion) {
    var cursor = document.querySelector('.cursor');
    if (cursor) {
      document.body.classList.add('has-cursor');
      var cx = window.innerWidth / 2;
      var cy = window.innerHeight / 2;
      var tx = cx;
      var ty = cy;

      document.addEventListener('pointermove', function (event) {
        tx = event.clientX;
        ty = event.clientY;
      });

      var interactive = 'a, button, input, label, .card__link, [data-bag-open]';
      document.addEventListener('pointerover', function (event) {
        if (event.target.closest && event.target.closest(interactive)) {
          cursor.classList.add('is-hover');
        }
      });
      document.addEventListener('pointerout', function (event) {
        if (event.target.closest && event.target.closest(interactive)) {
          cursor.classList.remove('is-hover');
        }
      });

      (function follow() {
        cx += (tx - cx) * 0.22;
        cy += (ty - cy) * 0.22;
        cursor.style.transform =
          'translate3d(' + cx + 'px,' + cy + 'px,0) translate(-50%,-50%)';
        requestAnimationFrame(follow);
      })();
    }
  }

  /* ---------------------------------------------------------------------
     Scroll-triggered reveal
     --------------------------------------------------------------------- */
  var revealTargets = document.querySelectorAll('.reveal, .card');
  if ('IntersectionObserver' in window && !reduceMotion) {
    var observer = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            entry.target.classList.add('is-visible');
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -8% 0px' }
    );
    revealTargets.forEach(function (target) {
      observer.observe(target);
    });
  } else {
    revealTargets.forEach(function (target) {
      target.classList.add('is-visible');
    });
  }

  /* ---------------------------------------------------------------------
     Parallax on background type (factor 0.1)
     --------------------------------------------------------------------- */
  var parallaxItems = Array.prototype.slice.call(document.querySelectorAll('[data-parallax]'));
  if (parallaxItems.length && !reduceMotion) {
    var ticking = false;
    var updateParallax = function () {
      var viewport = window.innerHeight;
      parallaxItems.forEach(function (item) {
        var rect = item.getBoundingClientRect();
        var distance = rect.top + rect.height / 2 - viewport / 2;
        var factor = parseFloat(item.getAttribute('data-parallax')) || 0.1;
        item.style.transform = 'translate3d(0,' + (-distance * factor) + 'px,0)';
      });
      ticking = false;
    };
    var requestParallax = function () {
      if (!ticking) {
        ticking = true;
        requestAnimationFrame(updateParallax);
      }
    };
    window.addEventListener('scroll', requestParallax, { passive: true });
    window.addEventListener('resize', requestParallax);
    updateParallax();
  }

  /* ---------------------------------------------------------------------
     Bag tray
     --------------------------------------------------------------------- */
  var bag = document.querySelector('[data-bag]');
  var lastFocus = null;

  function focusables(root) {
    return Array.prototype.filter.call(
      root.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]), [tabindex]:not([tabindex="-1"])'),
      function (el) { return el.offsetParent !== null; }
    );
  }

  function openBag() {
    if (!bag) return;
    lastFocus = document.activeElement;
    bag.setAttribute('data-open', 'true');
    bag.setAttribute('aria-hidden', 'false');
    document.body.classList.add('bag-open');
    var panel = bag.querySelector('.bag__panel');
    if (panel) panel.focus({ preventScroll: true });
  }

  function closeBag() {
    if (!bag || bag.getAttribute('data-open') !== 'true') return;
    bag.setAttribute('data-open', 'false');
    bag.setAttribute('aria-hidden', 'true');
    document.body.classList.remove('bag-open');
    if (lastFocus && typeof lastFocus.focus === 'function') {
      lastFocus.focus({ preventScroll: true });
    }
  }

  document.addEventListener('click', function (event) {
    if (event.target.closest('[data-bag-open]')) {
      event.preventDefault();
      openBag();
      return;
    }
    if (event.target.closest('[data-bag-close]')) {
      event.preventDefault();
      closeBag();
    }
  });

  document.addEventListener('keydown', function (event) {
    if (!bag || bag.getAttribute('data-open') !== 'true') return;
    if (event.key === 'Escape') {
      closeBag();
      return;
    }
    if (event.key === 'Tab') {
      var items = focusables(bag.querySelector('.bag__panel'));
      if (!items.length) return;
      var first = items[0];
      var last = items[items.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    }
  });

  /* ---------------------------------------------------------------------
     Quantity stepper
     --------------------------------------------------------------------- */
  document.querySelectorAll('[data-qty-step]').forEach(function (button) {
    button.addEventListener('click', function () {
      var input = document.getElementById('qty');
      if (!input) return;
      var min = parseInt(input.getAttribute('min'), 10) || 1;
      var max = parseInt(input.getAttribute('max'), 10) || 20;
      var next = (parseInt(input.value, 10) || min) + parseInt(button.getAttribute('data-qty-step'), 10);
      input.value = Math.min(max, Math.max(min, next));
    });
  });

  /* ---------------------------------------------------------------------
     Curtain wipe between pages
     --------------------------------------------------------------------- */
  var curtain = document.querySelector('.curtain');
  var navigating = false;

  if (curtain) {
    document.addEventListener('click', function (event) {
      if (navigating || event.defaultPrevented) return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;

      var link = event.target.closest('a');
      if (!link) return;
      if (link.target && link.target !== '_self') return;
      if (link.hasAttribute('download') || link.dataset.noCurtain !== undefined) return;
      if (link.closest('[data-bag]')) return;

      var href = link.getAttribute('href');
      if (!href || href.charAt(0) === '#') return;

      var url;
      try {
        url = new URL(link.href, window.location.href);
      } catch (error) {
        return;
      }
      if (url.origin !== window.location.origin) return;
      if (url.pathname === window.location.pathname && url.hash) return;

      event.preventDefault();
      navigating = true;
      if (reduceMotion) {
        window.location.assign(url.href);
        return;
      }
      curtain.classList.add('is-wiping');
      window.setTimeout(function () {
        window.location.assign(url.href);
      }, 430);
    });

    window.addEventListener('pageshow', function () {
      navigating = false;
      curtain.classList.remove('is-wiping');
    });
  }
})();
