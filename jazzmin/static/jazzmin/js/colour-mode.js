// AdminLTE's pre-paint colour mode snippet (see its color-mode docs), loaded in <head> so the stored
// mode applies before first paint. AdminLTE's bundled ColorMode module takes over once the page loads.
// Dark Bootswatch themes are always dark: they get data-lte-color-mode="off", which keeps ColorMode out of it.
(() => {
    "use strict"
    const root = document.documentElement

    // authored is default_theme_mode as declared on <html>: "light", "dark", or null for auto
    window.jazzminColourMode = (darkTheme, authored) => {
        if (darkTheme) {
            root.setAttribute("data-lte-color-mode", "off")
            root.setAttribute("data-bs-theme", "dark")
            root.style.colorScheme = "dark"
            return
        }
        root.removeAttribute("data-lte-color-mode")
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
        let resolved = "light"
        if (stored === "dark" || stored === "light") resolved = stored
        else if (authored === "dark" || authored === "light") resolved = authored
        else if (matchMedia("(prefers-color-scheme: dark)").matches) resolved = "dark"
        root.setAttribute("data-bs-theme", resolved)
        root.style.colorScheme = resolved
        if (resolved !== authored) root.setAttribute("data-lte-theme-resolved", "")
    }

    if (root.getAttribute("data-lte-color-mode") !== "off") {
        window.jazzminColourMode(false, root.getAttribute("data-bs-theme"))
    }
})()
