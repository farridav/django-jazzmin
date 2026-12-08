// Opens screenshot links in an overlay on the page, rather than navigating away. Arrow keys step through the page's
// screenshots, Esc or a click closes it. Modifier and middle clicks still open the image in a new tab.
"use strict";
{
    const selector = 'a[href$=".png"], a[href$=".jpg"]';
    const dialog = document.createElement("dialog");
    dialog.className = "lightbox";
    const img = document.createElement("img");
    dialog.append(img);
    document.body.append(dialog);
    let links = [];
    let index = 0;

    function show(i) {
        index = (i + links.length) % links.length;
        img.src = links[index].href;
        img.alt = links[index].querySelector("img")?.alt || links[index].textContent;
    }

    document.addEventListener("click", (event) => {
        const link = event.target.closest(selector);
        if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        links = [...document.querySelectorAll(selector)];
        show(links.indexOf(link));
        dialog.showModal();
    });
    dialog.addEventListener("click", () => dialog.close());
    dialog.addEventListener("keydown", (event) => {
        if (event.key === "ArrowRight") show(index + 1);
        if (event.key === "ArrowLeft") show(index - 1);
    });
}
