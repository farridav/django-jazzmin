// AdminLTE's pre-paint colour mode snippet (see its color-mode docs), loaded in <head> so the stored
// mode applies before first paint. AdminLTE's bundled ColorMode module takes over once the page loads.
(() => {
    "use strict"
    const root = document.documentElement
    if (root.getAttribute("data-lte-color-mode") === "off") return
    let stored = null
    try {
        // ponytail: carries over the choice saved by jazzmin before 3.1; drop in 4.0
        const legacy = localStorage.getItem("jazzmin-theme-mode")
        if (legacy) {
            localStorage.setItem("lte-theme", legacy)
            localStorage.removeItem("jazzmin-theme-mode")
        }
        stored = localStorage.getItem("lte-theme")
    } catch {}
    const authored = root.getAttribute("data-bs-theme")
    let resolved = "light"
    if (stored === "dark" || stored === "light") resolved = stored
    else if (authored === "dark" || authored === "light") resolved = authored
    else if (matchMedia("(prefers-color-scheme: dark)").matches) resolved = "dark"
    root.setAttribute("data-bs-theme", resolved)
    root.style.colorScheme = resolved
    if (resolved !== authored) root.setAttribute("data-lte-theme-resolved", "")
})()
