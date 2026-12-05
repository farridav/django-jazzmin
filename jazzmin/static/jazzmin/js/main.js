// Pages without form media (some third-party admin views) never load Django's jquery.init.js
window.django = window.django || {};
django.jQuery = django.jQuery || jQuery;

(function($) {
    'use strict';

    function setActiveLinks() {
        /*
         Mark the link to the current url, or failing that the last breadcrumb, and open the groups above it. This runs
         before DOMContentLoaded, so AdminLTE's Treeview finds menu-open and sets aria-expanded itself.
         */
        const breadcrumb = $('.breadcrumb a').last().attr('href') || '';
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
            const $themeCSS = $('#jazzmin-theme');
            const url = JSON.parse($('#jazzmin-theme-urls').text())[newTheme];

            if (url) {
                $themeCSS.attr('href', url);
            } else {
                $themeCSS.removeAttr('href');
            }

            $('body').removeClass(function (index, className) {
                return (className.match(/(^|\s)theme-\S+/g) || []).join(' ');
            }).addClass('theme-' + newTheme);

            localStorage.setItem('jazzmin-theme', newTheme);
        });
    }

    $(document).ready(function () {
        // Theme chooser (navbar dropdown)
        initThemeChooser();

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
