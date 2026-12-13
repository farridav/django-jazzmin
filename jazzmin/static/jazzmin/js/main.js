// Pages without form media (some third-party admin views) never load Django's jquery.init.js
window.django = window.django || {};
django.jQuery = django.jQuery || jQuery;

// Tom Select's only text of its own, in the page's language
window.jazzminTomSelectRender = {
    no_results: function () {
        const message = document.createElement('div');
        message.className = 'no-results';
        message.textContent = document.body.dataset.noResults;
        return message;
    },
};

(function($) {
    'use strict';

    function setActiveLinks() {
        /*
         Mark the link to the current url, or failing that the last breadcrumb, and open the groups above it. This runs
         before DOMContentLoaded, so AdminLTE's Treeview finds menu-open and sets aria-expanded itself. The first
         breadcrumb is always Home, so pages with no menu entry of their own (e.g the app index) don't mark the dashboard.
         */
        const breadcrumb = $('.breadcrumb a').slice(1).last().attr('href') || '';
        let $link = $('a[href="' + CSS.escape(window.location.pathname) + '"]');
        if (!$link.length) {
            $link = $('a[href="' + CSS.escape(breadcrumb) + '"]');
        }

        $link.addClass('active');
        $link.filter('.nav-link').attr('aria-current', 'page');
        $link.filter('.nav-link').parents('li.nav-item:has(> .nav-treeview)').addClass('menu-open');
    }

    setActiveLinks();

    function initThemeChooser() {
        const $themeSelect = $('#jazzmin-theme-select');

        if (!$themeSelect.length) {
            return;
        }

        // Restore saved theme from localStorage
        const savedTheme = localStorage.getItem('jazzmin-theme');
        if (savedTheme && $themeSelect.length) {
            $themeSelect.val(savedTheme);
        }

        // Theme switching — #jazzmin-theme link is always present in the DOM
        $themeSelect.on('change', function () {
            const newTheme = $(this).val();
            window.jazzminSetTheme(newTheme);

            localStorage.setItem('jazzmin-theme', newTheme);
        });
    }

    // Change forms are laid out on the server, so the chosen layout goes in a cookie and the page reloads
    function initChangeformChooser() {
        const select = document.getElementById('jazzmin-changeform-select');
        if (!select) {
            return;
        }
        const saved = document.cookie.match(/(?:^|; )jazzmin_changeform_format=([^;]*)/);
        select.value = saved ? saved[1] : '';
        select.addEventListener('change', function () {
            document.cookie = 'jazzmin_changeform_format=' + select.value + '; path=/; SameSite=Lax' + (select.value ? '' : '; max-age=0');
            location.reload();
        });
    }

    function initToasts() {
        document.querySelectorAll('#jazzy-toasts .toast').forEach(function (el) {
            const toast = bootstrap.Toast.getOrCreateInstance(el);
            let startX = null;

            // Already visible; this starts the timer that hides it
            toast.show();

            // Swipe sideways to dismiss, which Bootstrap's toasts don't do
            el.addEventListener('pointerdown', function (e) {
                if (e.pointerType === 'touch' && e.isPrimary) {
                    startX = e.clientX;
                }
            });
            el.addEventListener('pointermove', function (e) {
                if (startX !== null && e.isPrimary) {
                    el.style.translate = (e.clientX - startX) + 'px';
                }
            });
            el.addEventListener('pointerup', function (e) {
                if (startX === null || !e.isPrimary) {
                    return;
                }
                if (Math.abs(e.clientX - startX) > 80) {
                    toast.hide();
                }
                startX = null;
                el.style.translate = '';
            });
            // The browser took the touch over, to scroll or zoom
            el.addEventListener('pointercancel', function () {
                startX = null;
                el.style.translate = '';
            });
        });
    }

    $(document).ready(function () {
        initToasts();

        // Theme chooser (navbar dropdown)
        initThemeChooser();
        initChangeformChooser();

        // Add minimal changelist styling to templates that we have been unable to override (e.g MPTT)
        // Needs to be here and not in change_list.js because this is the only JS we are guaranteed to run
        // (as its included in base.html)
        const $changeListTable = $('#changelist .results table');
        if ($changeListTable.length && !$changeListTable.hasClass('table table-striped')) {
            $changeListTable.addClass('table table-striped');
        };
    });

    // Django's filter_horizontal/filter_vertical asks checkValidity() whether anything is selected, which fires
    // "invalid"; stop it before AdminLTE's form validation shows that probe as an error
    document.addEventListener('invalid', function (e) {
        if (e.target.closest('.selector')) {
            e.stopImmediatePropagation();
        }
    }, true);

})(jQuery);
