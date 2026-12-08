document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("select[data-jazzmin-select]").forEach((select) => {
        if (!select.tomselect) new TomSelect(select, { plugins: select.multiple ? ["remove_button"] : [], render: window.jazzminTomSelectRender })
    })
})
