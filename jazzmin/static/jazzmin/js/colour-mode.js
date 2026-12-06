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
            // ponytail: carries over the choice saved by jazzmin before 4.0; drop in 5.0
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

    // A primary colour of your own: the "primary" UI tweak as #rrggbb, in data-jazzmin-brand. AdminLTE's
    // data-lte-primary="brand" asks for these variables. A constructed stylesheet is CSSOM, which a strict CSP allows
    // where a style attribute isn't, and its rules give dark parts of the page a lighter shade.
    let brand = null
    window.jazzminBrand = () => {
        const hex = root.dataset.jazzminBrand
        if (!hex) return brand?.replaceSync("")
        if (!brand) {
            brand = new CSSStyleSheet()
            document.adoptedStyleSheets = [...document.adoptedStyleSheets, brand]
        }
        const rgb = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16))
        const mix = (to, amount) => rgb.map((v) => Math.round(v + (to - v) * amount))
        const [r, g, b] = rgb.map((v) => ((v /= 255) <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4))
        const text = 0.2126 * r + 0.7152 * g + 0.0722 * b > 0.179 ? "0, 0, 0" : "255, 255, 255"
        const shades = (link, hover, emphasis, subtle, border) => `
            --bs-link-color: rgb(${link}); --bs-link-color-rgb: ${link};
            --bs-link-hover-color: rgb(${hover}); --bs-link-hover-color-rgb: ${hover};
            --bs-primary-text-emphasis: rgb(${emphasis});
            --bs-primary-bg-subtle: rgb(${subtle}); --bs-primary-border-subtle: rgb(${border});`
        const on = '[data-lte-primary="brand"]'
        brand.replaceSync(`
            ${on}, ${on} [data-bs-theme] {
                --bs-primary: ${hex}; --bs-primary-rgb: ${rgb};
                --lte-primary-color: rgb(${text}); --lte-primary-color-rgb: ${text};
                ${shades(rgb, mix(0, 0.2), mix(0, 0.6), mix(255, 0.8), mix(255, 0.6))}
            }
            ${on}[data-bs-theme="dark"], ${on} [data-bs-theme="dark"] {
                ${shades(mix(255, 0.4), mix(255, 0.6), mix(255, 0.4), mix(0, 0.8), mix(0, 0.6))}
            }`)
    }
    window.jazzminBrand()
})()
