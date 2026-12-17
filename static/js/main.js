/**
 * WatsonMart – Main JavaScript
 * Features: theme toggle, page loader, back-to-top, autocomplete,
 *           wishlist AJAX, add-to-cart AJAX, flash auto-dismiss
 */

(function () {
  'use strict';

  // ── Page Loader ─────────────────────────────────────────────
  window.addEventListener('load', () => {
    const loader = document.getElementById('page-loader');
    if (loader) {
      setTimeout(() => loader.classList.add('hidden'), 200);
    }
  });

  // ── Lazy-load image fade-in ──────────────────────────────────
  // Adds 'loaded' class once a lazy image finishes loading so the
  // CSS opacity transition kicks in smoothly.
  function initLazyImages() {
    const lazyImgs = document.querySelectorAll('img[loading="lazy"]');
    lazyImgs.forEach(img => {
      if (img.complete) {
        img.classList.add('loaded');
      } else {
        img.addEventListener('load',  () => img.classList.add('loaded'));
        img.addEventListener('error', () => img.classList.add('loaded'));
      }
    });
  }
  // Run on DOM-ready and after any dynamic content updates
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initLazyImages);
  } else {
    initLazyImages();
  }

  // ── Dark / Light Theme Toggle ────────────────────────────────
  const htmlEl    = document.documentElement;
  const toggleBtn = document.getElementById('themeToggle');
  const themeIcon = document.getElementById('themeIcon');
  const STORAGE_KEY = 'watsonmart-theme';

  function applyTheme(theme) {
    htmlEl.setAttribute('data-bs-theme', theme);
    if (themeIcon) {
      themeIcon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
    }
    localStorage.setItem(STORAGE_KEY, theme);
  }

  // Load saved theme
  const savedTheme = localStorage.getItem(STORAGE_KEY)
    || (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light');
  applyTheme(savedTheme);

  if (toggleBtn) {
    toggleBtn.addEventListener('click', () => {
      applyTheme(htmlEl.getAttribute('data-bs-theme') === 'dark' ? 'light' : 'dark');
    });
  }

  // ── Back-to-Top ──────────────────────────────────────────────
  const backToTop = document.getElementById('backToTop');
  if (backToTop) {
    window.addEventListener('scroll', () => {
      backToTop.classList.toggle('visible', window.scrollY > 400);
    }, { passive: true });
    backToTop.addEventListener('click', () => {
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  }

  // ── Auto-dismiss Flash Messages ──────────────────────────────
  document.querySelectorAll('.flash-alert').forEach(alert => {
    setTimeout(() => {
      bootstrap.Alert.getOrCreateInstance(alert)?.close();
    }, 5000);
  });

  // ── Search Autocomplete ──────────────────────────────────────
  const searchInput   = document.getElementById('searchInput');
  const acDropdown    = document.getElementById('autocompleteDropdown');
  let   acController  = null;

  if (searchInput && acDropdown) {
    let debounceTimer;

    searchInput.addEventListener('input', () => {
      clearTimeout(debounceTimer);
      const q = searchInput.value.trim();
      if (q.length < 2) { hideAutocomplete(); return; }

      debounceTimer = setTimeout(() => fetchAutocomplete(q), 250);
    });

    searchInput.addEventListener('blur', () => {
      setTimeout(hideAutocomplete, 200);
    });

    function fetchAutocomplete(q) {
      if (acController) acController.abort();
      acController = new AbortController();

      fetch(`/api/search/autocomplete?q=${encodeURIComponent(q)}`, { signal: acController.signal })
        .then(r => r.json())
        .then(items => {
          if (!items.length) { hideAutocomplete(); return; }
          acDropdown.innerHTML = items.map(item => `
            <a href="/product/${item.slug}" class="autocomplete-item">
              <img src="/static/${item.image}" onerror="this.src='https://placehold.co/40x40/f8f9fa/6c757d?text=p'"
                   width="40" height="40" style="object-fit:cover;border-radius:6px;">
              <div>
                <div class="fw-semibold">${escapeHtml(item.name)}</div>
                <div class="text-muted" style="font-size:.75rem;">$${item.price.toFixed(2)}</div>
              </div>
            </a>
          `).join('');
          acDropdown.classList.add('show');
        })
        .catch(() => {});
    }

    function hideAutocomplete() {
      acDropdown.classList.remove('show');
      acDropdown.innerHTML = '';
    }
  }

  // ── Wishlist AJAX Toggle ─────────────────────────────────────
  document.addEventListener('click', async (e) => {
    const btn = e.target.closest('.wishlist-btn[data-url]');
    if (!btn) return;
    e.preventDefault();

    const url = btn.dataset.url;
    const fd  = new FormData();
    // Get CSRF token from any meta or hidden input in the page
    const csrfToken = document.querySelector('[name=csrf_token]')?.value || '';
    fd.append('csrf_token', csrfToken);

    try {
      const res  = await fetch(url, { method: 'POST', body: fd });
      const data = await res.json();
      const icon = btn.querySelector('i');
      if (!icon) return;

      if (data.status === 'added') {
        icon.className = 'bi bi-heart-fill text-danger';
        btn.title = 'Remove from wishlist';
      } else {
        icon.className = 'bi bi-heart';
        btn.title = 'Add to wishlist';
      }
      showToast(data.message, data.status === 'added' ? 'success' : 'info');
    } catch (err) {
      console.error(err);
    }
  });

  // ── Add-to-Cart AJAX ─────────────────────────────────────────
  document.querySelectorAll('.add-to-cart-form').forEach(form => {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const btn = form.querySelector('[type=submit]');
      btn.disabled = true;
      btn.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>';

      try {
        const res  = await fetch(form.action, { method: 'POST', body: new FormData(form) });
        const data = await res.json();
        if (data.success) {
          showToast(data.message, 'success');
          // Update all cart badges
          document.querySelectorAll('.cart-badge').forEach(b => {
            b.textContent = data.cart_count;
            b.style.display = data.cart_count > 0 ? '' : 'none';
          });
        } else {
          showToast(data.message || 'Error adding to cart', 'danger');
        }
      } catch (err) {
        showToast('Network error. Please try again.', 'danger');
      } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-bag-plus me-1"></i>Add to Cart';
      }
    });
  });

  // ── Toast Notification ───────────────────────────────────────
  function showToast(message, type = 'info') {
    const container = document.querySelector('.flash-container')
      || (() => {
        const el = document.createElement('div');
        el.className = 'flash-container';
        document.body.appendChild(el);
        return el;
      })();

    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show flash-alert`;
    alertDiv.setAttribute('role', 'alert');
    const icons = { success: 'check-circle', danger: 'exclamation-circle', warning: 'exclamation-triangle', info: 'info-circle' };
    alertDiv.innerHTML = `
      <i class="bi bi-${icons[type] || 'info-circle'}-fill me-2"></i>${escapeHtml(message)}
      <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    container.appendChild(alertDiv);
    setTimeout(() => bootstrap.Alert.getOrCreateInstance(alertDiv)?.close(), 4000);
  }

  // ── Grid / List View Toggle ──────────────────────────────────
  document.querySelectorAll('.view-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.view-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const grid = document.getElementById('productsGrid');
      if (!grid) return;
      if (btn.dataset.view === 'list') {
        grid.classList.remove('row-cols-sm-2', 'row-cols-md-3', 'row-cols-lg-4');
        grid.classList.add('row-cols-1');
        grid.querySelectorAll('.product-card').forEach(card => card.classList.remove('h-100'));
      } else {
        grid.classList.add('row-cols-sm-2', 'row-cols-md-3', 'row-cols-lg-4');
        grid.classList.remove('row-cols-1');
        grid.querySelectorAll('.product-card').forEach(card => card.classList.add('h-100'));
      }
    });
  });

  // ── Navbar Scroll Effect ─────────────────────────────────────
  const navbar = document.getElementById('mainNavbar');
  if (navbar) {
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 30);
    }, { passive: true });
  }

  // ── Lazy Image Loading ───────────────────────────────────────
  if ('IntersectionObserver' in window) {
    const imgObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          const img = entry.target;
          if (img.dataset.src) {
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
          }
          imgObserver.unobserve(img);
        }
      });
    }, { rootMargin: '200px' });

    document.querySelectorAll('img[data-src]').forEach(img => imgObserver.observe(img));
  }

  // ── Address card click for checkout ─────────────────────────
  document.querySelectorAll('.address-select-card').forEach(card => {
    card.addEventListener('click', () => {
      document.querySelectorAll('.address-select-card').forEach(c => c.classList.remove('border-primary'));
      card.classList.add('border-primary');
    });
  });

  // ── Payment option highlighting ──────────────────────────────
  document.querySelectorAll('.payment-option input[type=radio]').forEach(radio => {
    radio.addEventListener('change', () => {
      document.querySelectorAll('.payment-option').forEach(opt => {
        opt.classList.remove('border-primary', 'bg-primary-soft');
      });
      radio.closest('.payment-option').classList.add('border-primary', 'bg-primary-soft');
    });
  });

  // ── Utility: Escape HTML ─────────────────────────────────────
  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

})();
