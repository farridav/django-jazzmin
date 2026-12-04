// Applies the saved Bootswatch theme before first paint; runs straight after the #jazzmin-theme-urls data.
(() => {
    const url = JSON.parse(document.getElementById("jazzmin-theme-urls").textContent)[localStorage.getItem("jazzmin-theme")]
    if (url) document.getElementById("jazzmin-theme").setAttribute("href", url)
})()
