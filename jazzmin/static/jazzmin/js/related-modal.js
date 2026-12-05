// Shows Django's related-object popups (add, change, delete and raw id lookups) in Bootstrap modals instead of new
// windows. Every modal lives in the top window. Its iframe gets the window that opened it as its opener, and closing
// the iframe closes the modal, so Django's own RelatedObjectLookups.js and popup_response.js do the rest.
"use strict";
{
    const $ = django.jQuery;

    // Django names a popup after its widget plus a depth index, and finds the widget again from that name
    function popupName(link) {
        const depth = document.getElementsByName("_popup").length ? parseInt(window.name.split("__").pop()) : 0;
        return link.id.replace(/^(change|add|delete|lookup)_/, "") + "__" + (depth + 1);
    }

    function showModal(title, src, name, opener) {
        const modalEl = document.createElement("div");
        modalEl.className = "modal fade related-modal";
        modalEl.tabIndex = -1;
        modalEl.innerHTML = `
            <div class="modal-dialog modal-dialog-centered modal-lg">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title"></h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close"></button>
                    </div>
                    <div class="modal-body"><iframe class="related-iframe"></iframe></div>
                </div>
            </div>`;
        modalEl.querySelector(".modal-title").textContent = title;
        const modal = new bootstrap.Modal(modalEl, {backdrop: false});
        const iframe = modalEl.querySelector("iframe");
        // popup_response.js reads these while the response page is still loading
        iframe.jazzminOpener = opener;
        iframe.jazzminClose = () => modal.hide();
        iframe.addEventListener("load", () => {
            iframe.contentWindow.opener = opener;
            iframe.contentWindow.close = iframe.jazzminClose;
        });
        iframe.name = name;
        iframe.src = src;
        modalEl.addEventListener("hidden.bs.modal", () => modalEl.remove());
        document.body.append(modalEl);
        modal.show();
    }

    window.jazzminShowModal = showModal;

    function openInModal(event, link) {
        event.preventDefault();
        const url = new URL(link.href);
        url.searchParams.set("_popup", 1);
        window.top.jazzminShowModal(link.title, url.href, popupName(link), window);
    }

    $(document).on("django:show-related", ".related-widget-wrapper-link", function (e) { openInModal(e, this); });
    $(document).on("django:lookup-related", ".related-lookup", function (e) { openInModal(e, this); });
    // django-dynamic-raw-id (#61)
    $(document).on("click", "a.dynamic_raw_id-related-lookup", function (e) { openInModal(e, this); });
}
