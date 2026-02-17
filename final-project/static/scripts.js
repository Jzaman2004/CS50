document.addEventListener("DOMContentLoaded", () => {
    const statusLabels = document.querySelectorAll("[data-status]");
    statusLabels.forEach((label) => {
        label.textContent = label.dataset.status.toUpperCase();
    });
});
