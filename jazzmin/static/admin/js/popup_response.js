"use strict";
{
    // In jazzmin's related modal the popup is an iframe: take the opener and close() that related-modal.js gave it.
    // The rest is Django's own popup_response.js.
    const frame = window.frameElement;
    if (!window.opener && frame && frame.jazzminOpener) {
        window.opener = frame.jazzminOpener;
        window.close = frame.jazzminClose;
    }

    const initData = JSON.parse(
        document.getElementById("django-admin-popup-response-constants").dataset
            .popupResponse,
    );
    switch (initData.action) {
        case "change":
            opener.dismissChangeRelatedObjectPopup(
                window,
                initData.value,
                initData.obj,
                initData.new_value,
            );
            break;
        case "delete":
            opener.dismissDeleteRelatedObjectPopup(window, initData.value);
            break;
        default:
            opener.dismissAddRelatedObjectPopup(
                window,
                initData.value,
                initData.obj,
                initData.optgroup,
            );
            break;
    }
}
