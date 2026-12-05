// The theme chooser. Applies the saved Bootswatch theme before first paint (this runs straight after the
// #jazzmin-theme-urls data), and window.jazzminSetTheme switches theme when the visitor picks one.
(() => {
    const chooser = JSON.parse(document.getElementById("jazzmin-theme-urls").textContent)
    const link = document.getElementById("jazzmin-theme")

    window.jazzminSetTheme = (theme) => {
        const url = chooser.urls[theme]
        if (url) link.setAttribute("href", url)
        else link.removeAttribute("href")
        window.jazzminColourMode(chooser.dark.includes(theme), chooser.mode === "auto" ? null : chooser.mode)
    }

    const saved = localStorage.getItem("jazzmin-theme")
    if (saved === "default" || chooser.urls[saved]) window.jazzminSetTheme(saved)
})()
