/**
 * SkinAI — Client-side interactions.
 *
 * Handles dark mode toggle, drag-and-drop uploads, image preview,
 * file validation, analyzing overlay, gauge animations, and
 * accordion interactions.
 */

(function () {
    'use strict';

    // ── Dark Mode ────────────────────────────────────────────────────

    const THEME_KEY = 'skinai-theme';

    function initTheme() {
        const saved = localStorage.getItem(THEME_KEY);
        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
        const theme = saved || (prefersDark ? 'dark' : 'light');
        document.documentElement.setAttribute('data-theme', theme);
    }

    function toggleTheme() {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem(THEME_KEY, next);
    }

    // ── Mobile Navigation ────────────────────────────────────────────

    function initMobileNav() {
        const toggle = document.getElementById('mobile-nav-toggle');
        const sidebar = document.getElementById('sidebar');
        const overlay = document.getElementById('sidebar-overlay');

        if (!toggle || !sidebar) return;

        toggle.addEventListener('click', () => {
            sidebar.classList.toggle('open');
            if (overlay) overlay.classList.toggle('active');
        });

        if (overlay) {
            overlay.addEventListener('click', () => {
                sidebar.classList.remove('open');
                overlay.classList.remove('active');
            });
        }
    }

    // ── Drag-and-Drop Upload ─────────────────────────────────────────

    function initUploadZone() {
        const zone = document.getElementById('upload-zone');
        const fileInput = document.getElementById('file-input');
        const previewContainer = document.getElementById('image-preview-container');
        const previewImage = document.getElementById('preview-image');
        const previewName = document.getElementById('preview-name');
        const previewSize = document.getElementById('preview-size');
        const analyzeBtn = document.getElementById('analyze-btn');
        const uploadForm = document.getElementById('upload-form');

        if (!zone || !fileInput) return;

        const ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/bmp', 'image/webp'];
        const MAX_SIZE = 16 * 1024 * 1024; // 16 MB

        // Drag events
        ['dragenter', 'dragover'].forEach(event => {
            zone.addEventListener(event, (e) => {
                e.preventDefault();
                e.stopPropagation();
                zone.classList.add('drag-over');
            });
        });

        ['dragleave', 'drop'].forEach(event => {
            zone.addEventListener(event, (e) => {
                e.preventDefault();
                e.stopPropagation();
                zone.classList.remove('drag-over');
            });
        });

        zone.addEventListener('drop', (e) => {
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFile(files[0]);
            }
        });

        // Click to browse
        zone.addEventListener('click', (e) => {
            if (e.target === fileInput) return;
            fileInput.click();
        });

        fileInput.addEventListener('change', () => {
            if (fileInput.files.length > 0) {
                handleFile(fileInput.files[0]);
            }
        });

        function handleFile(file) {
            // Client-side validation
            if (!ALLOWED_TYPES.includes(file.type)) {
                showFlash('Unsupported file type. Please upload JPG, PNG, BMP, or WebP.', 'error');
                return;
            }

            if (file.size > MAX_SIZE) {
                const sizeMB = (file.size / (1024 * 1024)).toFixed(1);
                showFlash(`File too large (${sizeMB} MB). Maximum: 16 MB.`, 'error');
                return;
            }

            // Update file input
            const dt = new DataTransfer();
            dt.items.add(file);
            fileInput.files = dt.files;

            // Show preview
            showPreview(file);
        }

        function showPreview(file) {
            if (!previewContainer || !previewImage) return;

            const reader = new FileReader();
            reader.onload = (e) => {
                previewImage.src = e.target.result;
                previewContainer.classList.add('visible');
            };
            reader.readAsDataURL(file);

            if (previewName) {
                previewName.textContent = file.name;
            }
            if (previewSize) {
                const size = file.size >= 1024 * 1024
                    ? (file.size / (1024 * 1024)).toFixed(1) + ' MB'
                    : (file.size / 1024).toFixed(1) + ' KB';
                previewSize.textContent = size;
            }
            if (analyzeBtn) {
                analyzeBtn.style.display = 'inline-flex';
            }
        }

        // Form submission — show analyzing overlay
        if (uploadForm) {
            uploadForm.addEventListener('submit', () => {
                showAnalyzingOverlay();
            });
        }
    }

    // ── Analyzing Overlay ────────────────────────────────────────────

    function showAnalyzingOverlay() {
        const overlay = document.getElementById('analyzing-overlay');
        if (overlay) {
            overlay.classList.add('active');
        }
    }

    // ── Flash Messages ───────────────────────────────────────────────

    function showFlash(message, type) {
        const container = document.querySelector('.flash-messages') ||
            document.querySelector('.page-body');

        if (!container) return;

        const icons = {
            error: '✕',
            success: '✓',
            info: 'ℹ',
            warning: '⚠'
        };

        const flash = document.createElement('div');
        flash.className = `flash ${type}`;
        flash.innerHTML = `<span>${icons[type] || 'ℹ'}</span> ${message}`;

        // Insert at top of container
        if (container.classList.contains('flash-messages')) {
            container.appendChild(flash);
        } else {
            container.insertBefore(flash, container.firstChild);
        }

        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            flash.style.opacity = '0';
            flash.style.transform = 'translateY(-8px)';
            setTimeout(() => flash.remove(), 300);
        }, 5000);
    }

    // ── Gauge Chart Animation ────────────────────────────────────────

    function initGauges() {
        const gauges = document.querySelectorAll('.gauge');
        if (gauges.length === 0) return;

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const gauge = entry.target;
                    const value = parseFloat(gauge.dataset.value) || 0;
                    // Animate from 0 to value
                    animateGauge(gauge, value);
                    observer.unobserve(gauge);
                }
            });
        }, { threshold: 0.3 });

        gauges.forEach(gauge => observer.observe(gauge));
    }

    function animateGauge(gauge, targetValue) {
        let current = 0;
        const duration = 1200;
        const startTime = performance.now();
        const percentEl = gauge.querySelector('.gauge-percent');

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            // Ease-out cubic
            const eased = 1 - Math.pow(1 - progress, 3);
            current = targetValue * eased;

            gauge.style.setProperty('--gauge-value', current.toFixed(1));
            if (percentEl) {
                percentEl.textContent = current.toFixed(1) + '%';
            }

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    }

    // ── Probability Bars Animation ───────────────────────────────────

    function initProbBars() {
        const bars = document.querySelectorAll('.prob-bar-fill');
        if (bars.length === 0) return;

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    const bar = entry.target;
                    const width = bar.dataset.width || '0%';
                    setTimeout(() => {
                        bar.style.width = width;
                    }, 100);
                    observer.unobserve(bar);
                }
            });
        }, { threshold: 0.2 });

        bars.forEach(bar => {
            bar.style.width = '0%';
            observer.observe(bar);
        });
    }

    // ── Accordion ────────────────────────────────────────────────────

    function initAccordions() {
        const headers = document.querySelectorAll('.abcde-accordion-header');
        headers.forEach(header => {
            header.addEventListener('click', () => {
                const item = header.parentElement;
                const wasOpen = item.classList.contains('open');

                // Close all siblings
                const accordion = item.parentElement;
                accordion.querySelectorAll('.abcde-accordion-item').forEach(i => {
                    i.classList.remove('open');
                });

                // Toggle clicked
                if (!wasOpen) {
                    item.classList.add('open');
                }
            });
        });
    }

    // ── Disclaimer Dismiss ───────────────────────────────────────────

    function initDisclaimer() {
        const closeBtn = document.querySelector('.disclaimer-close');
        if (!closeBtn) return;

        closeBtn.addEventListener('click', () => {
            const banner = closeBtn.closest('.disclaimer-banner');
            if (banner) {
                banner.style.opacity = '0';
                banner.style.transform = 'translateY(-8px)';
                setTimeout(() => {
                    banner.style.display = 'none';
                }, 300);
            }
        });
    }

    // ── Auto-dismiss flash messages ──────────────────────────────────

    function initFlashDismiss() {
        const flashes = document.querySelectorAll('.flash');
        flashes.forEach(flash => {
            setTimeout(() => {
                flash.style.opacity = '0';
                flash.style.transform = 'translateY(-8px)';
                setTimeout(() => flash.remove(), 300);
            }, 6000);
        });
    }

    // ── Confirm dialogs ──────────────────────────────────────────────

    function initConfirms() {
        const confirmForms = document.querySelectorAll('[data-confirm]');
        confirmForms.forEach(form => {
            form.addEventListener('submit', (e) => {
                const message = form.dataset.confirm || 'Are you sure?';
                if (!confirm(message)) {
                    e.preventDefault();
                }
            });
        });
    }

    // ── Init ─────────────────────────────────────────────────────────

    function init() {
        initTheme();
        initMobileNav();
        initUploadZone();
        initGauges();
        initProbBars();
        initAccordions();
        initDisclaimer();
        initFlashDismiss();
        initConfirms();

        // Bind theme toggle
        const toggleBtn = document.getElementById('theme-toggle');
        if (toggleBtn) {
            toggleBtn.addEventListener('click', toggleTheme);
        }
    }

    // Run on DOM ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', init);
    } else {
        init();
    }
})();
