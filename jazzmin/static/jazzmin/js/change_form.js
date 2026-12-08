(function($) {
    'use strict';

    function FixSelectorHeight() {
        $('.selector .selector-chosen').each(function () {
            let selector_chosen = $(this);
            let selector_available = selector_chosen.siblings('.selector-available');

            let selector_chosen_select = selector_chosen.find('select').first();
            let selector_available_select = selector_available.find('select').first();
            let selector_available_filter = selector_available.find('p.selector-filter').first();

            selector_chosen_select.height(selector_available_select.height() + selector_available_filter.outerHeight());
            selector_chosen_select.css('border-top', selector_chosen_select.css('border-bottom'));
        });
    }

    // Browsers percent-encode the hash, so decode it to match unicode tab ids, then escape it for use in selectors
    function currentHash() {
        try {
            const id = decodeURIComponent(document.location.hash.slice(1));
            return id ? '#' + CSS.escape(id) : '';
        } catch (e) {
            return '';
        }
    }

    function handleTabs($tabs) {
        const errors = $('.change-form .errorlist li');
        const hash = currentHash();

        // If we have errors, open that tab first
        if (errors.length) {
            const tabId = errors.eq(0).closest('.tab-pane').attr('id');
            $('a[href="#' + tabId + '"]').tab('show');
        } else if (hash) {
            // If we have a tab hash, open that
            $('a[href="' + hash + '"]', $tabs).tab('show');
        }

        // Change hash for page-reload
        $('a', $tabs).on('shown.bs.tab', function (e) {

            FixSelectorHeight();
            // call resize in change view after tab switch
            window.dispatchEvent(new Event('resize'));

            e.preventDefault();
            if (history.pushState) {
                history.pushState(null, null, e.target.hash);
            } else {
                location.hash = e.target.hash;
            }
        });
    }

    function handleCollapsible($collapsible) {
        const errors = $('.errorlist li', $collapsible);
        const hash = currentHash();

        // If we have errors, open that tab first
        if (errors.length) {
            $('.accordion-collapse', $collapsible).collapse('hide');
            errors.eq(0).closest('.accordion-collapse').collapse('show');

        } else if (hash) {
            // If we have a tab hash, open that
            $('.accordion-collapse', $collapsible).collapse('hide');
            $(hash, $collapsible).collapse('show');
        }

        // Change hash for page-reload
        $collapsible.on('shown.bs.collapse', function (e) {

            FixSelectorHeight();
            // call resize in change view after tab switch
            window.dispatchEvent(new Event('resize'));

            if (history.pushState) {
                history.pushState(null, null, '#' + e.target.id);
            } else {
                location.hash = '#' + e.target.id;
            }
        });
    }

    // Django's dual list, autocomplete and the inline template row keep their own widgets
    const noTomSelect = '.selectfilter, .selectfilterstacked, .admin-autocomplete, [data-autocomplete-light-function], .empty-form select';

    function applyTomSelect(root) {
        root.querySelectorAll('select[multiple]').forEach(function (select) {
            if (select.tomselect || select.matches(noTomSelect)) return;
            select.classList.add('form-select');
            new TomSelect(select, { plugins: ['remove_button'], render: window.jazzminTomSelectRender });
        });
    }

    const flatpickrTokens = { '%d': 'd', '%m': 'm', '%Y': 'Y', '%y': 'y', '%H': 'H', '%M': 'i', '%S': 'S' };

    // Django's input format in flatpickr tokens, or null if it has anything that doesn't map exactly
    function flatpickrFormat(format) {
        const parts = format.split(/(%.)/);
        const unmapped = parts.some((part, i) => i % 2 ? !(part in flatpickrTokens) : /[a-zA-Z\\]/.test(part));
        return unmapped ? null : parts.map((part, i) => i % 2 ? flatpickrTokens[part] : part).join('');
    }

    // Date and time pickers use Django's input formats and the translations its own calendar already loads
    function applyFlatpickr(root) {
        if (typeof CalendarNamespace === 'undefined') return;
        const locale = {
            firstDayOfWeek: parseInt(get_format('FIRST_DAY_OF_WEEK'), 10),
            months: { longhand: CalendarNamespace.monthsOfYear, shorthand: CalendarNamespace.monthsOfYearAbbrev },
            weekdays: { longhand: CalendarNamespace.daysOfWeek, shorthand: CalendarNamespace.daysOfWeekAbbrev },
        };
        const dateFormat = flatpickrFormat(get_format('DATE_INPUT_FORMATS')[0]);
        const timeFormat = flatpickrFormat(get_format('TIME_INPUT_FORMATS')[0]);
        const pickers = [
            ['input.vDateField', dateFormat && { dateFormat: dateFormat }],
            ['input.vTimeField', timeFormat && {
                dateFormat: timeFormat, enableTime: true, noCalendar: true, time_24hr: true, enableSeconds: timeFormat.includes('S'),
            }],
        ];
        pickers.forEach(function ([selector, options]) {
            if (!options) return;
            root.querySelectorAll(selector).forEach(function (input) {
                if (input._flatpickr || input.closest('.empty-form')) return;
                flatpickr(input, { ...options, allowInput: true, monthSelectorType: 'static', locale: locale });
            });
        });
    }

    // Keep Django's Today/Now shortcuts, drop its calendar and clock where flatpickr took over
    function dropDjangoPickers() {
        document.querySelectorAll('.flatpickr-input + .datetimeshortcuts > :is([id^=calendarlink], [id^=clocklink])').forEach(function (button) {
            button.previousSibling.remove();
            button.remove();
        });
    }

    $(document).ready(function () {
        const $tabs = $('#content-main form #jazzy-tabs');
        const $collapsible = $('#content-main form #jazzy-collapsible');

        // Give raw_id_fields a search icon; apps that bring their own (django-filer) are left alone
        $('.related-lookup:empty').append('<i class="fa fa-search"></i>');

        // Style the inline fieldset button
        $('.inline-related fieldset.module .add-row a, div.add-row>a').addClass('btn btn-sm btn-outline-secondary');

        // Ensure we preserve the tab the user was on using the url hash, even on page reload
        if ($tabs.length) { handleTabs($tabs); }
        else if ($collapsible.length) { handleCollapsible($collapsible); }

        applyTomSelect(document);
        applyFlatpickr(document);

    });

    // Django's add/change popups update the underlying select and announce it with a jQuery-only change event
    django.jQuery(document).on('change', '.related-widget-wrapper select', function () {
        this.tomselect?.sync();
    });

    // Django adds its date shortcuts on load, and re-adds them all when an inline row is added
    window.addEventListener('load', dropDjangoPickers);
    document.addEventListener('formset:added', function (e) {
        applyTomSelect(e.target);
        applyFlatpickr(e.target);
        dropDjangoPickers();
    });

})(jQuery);
