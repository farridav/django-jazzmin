// Marks required password fields with a red asterisk
document.addEventListener("DOMContentLoaded", () => {
    document.querySelectorAll("[required]").forEach((el) => {
        const marker = document.createElement("span")
        marker.className = "text-red"
        marker.style.marginInlineStart = "-10px"
        marker.textContent = "* "
        el.before(marker)
    })
})
