// Marks required password fields with a red asterisk
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[required]").forEach((el) => {
        const marker = document.createElement("span")
        marker.className = "text-red required-marker"
        marker.textContent = "* "
        el.before(marker)
    })
})
