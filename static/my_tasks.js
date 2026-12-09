
const taskRows = [...document.querySelectorAll(".task-row")];
const filterButtons = [...document.querySelectorAll(".filter")];
const emptyFilter = document.getElementById("empty-filter");

filterButtons.forEach(button => {
    button.addEventListener("click", () => {
        const filter = button.dataset.filter;
        filterButtons.forEach(item => {
            const active = item === button;
            item.classList.toggle("active", active);
            item.setAttribute("aria-pressed", String(active));
        });
        taskRows.forEach(row => {
            row.hidden = filter !== "all" && row.dataset.status !== filter;
        });
        emptyFilter.hidden = filter === "all" || taskRows.some(row => !row.hidden);
    });
});

const toast = document.getElementById("toast-message");
if (toast) {
    window.setTimeout(() => {
        toast.hidden = true;
    }, 3000);
}
