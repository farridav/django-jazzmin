(function($) {
    'use strict';

    $.fn.search_filters = function () {
        $(this).change(function () {
            const $field = $(this);
            const $option = $field.find('option:selected');
            const select_name = $option.data('name');
            if (select_name) {
                $field.attr('name', select_name);
            } else {
                $field.removeAttr('name');
            }
        });
        $(this).trigger('change');
    };

    const filterInputLength = JSON.parse(document.getElementById('jazzmin-filter-input-length')?.textContent || '{}');

    // MPTT filters indent each option with an inline padding style; copy it across as a property, which CSP allows
    function renderOption(data) {
        const option = document.createElement('div');
        option.textContent = data.text;
        option.style.paddingLeft = data.$option?.style.paddingLeft || '';
        return option;
    }

    function searchFilters() {
        const $filters = $('select.search-filter, select.search-filter-mptt');
        $filters.search_filters();
        $filters.each(function () {
            new TomSelect(this, {
                allowEmptyOption: true,
                // Filters marked as long (filter_input_length) render Tom Select's default 50 matches; the rest list everything
                maxOptions: this.dataset.name in filterInputLength ? 50 : null,
                // Keep the search box (inside the dropdown) open even when nothing matches yet
                shouldOpen: true,
                plugins: ['dropdown_input'],
                render: { ...window.jazzminTomSelectRender, option: renderOption },
            });
        });
    }

    $(document).ready(function () {
        // Give raw_id_fields a search icon; apps that bring their own (django-filer) are left alone
        $('.related-lookup:empty').append('<i class="fa fa-search"></i>')

        searchFilters();
        // Third-party filters render open <details>; start them closed, styled like our filter selects
        $('#changelist-filters > details').removeAttr('open').children('summary').addClass('form-select');
    });

})(jQuery);
