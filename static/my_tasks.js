
// Task data

const tasks = [
    {
        id: 1,
        title: "Clean the kitchen",
        category: "Cleaning",
        due: "Today",
        offset: 0,
        completed: false
    },
    {
        id: 2,
        title: "Take out the garbage",
        category: "Garbage",
        due: "Yesterday",
        offset: -1,
        completed: false
    },
    {
        id: 3,
        title: "Wipe down the shared bathroom",
        category: "Cleaning",
        due: "Yesterday",
        offset: -1,
        completed: true
    },
    {
        id: 4,
        title: "Put recycling out",
        category: "Garbage",
        due: "Tomorrow",
        offset: 1,
        completed: false
    }
];


let statusFilter = "all";
let categoryFilter = "all";

// Display tasks

function renderTasks() {
    const taskList = document.getElementById("task-list");

    taskList.innerHTML = "";

    const visible = tasks.filter(task =>
        (statusFilter === "all" || (statusFilter === "completed" ? task.completed : !task.completed)) &&
        (categoryFilter === "all" || task.category === categoryFilter));
    if (!visible.length) taskList.innerHTML = '<div class="empty-tasks">No tasks match these filters.</div>';
    visible.forEach(task => {

        const taskRow = document.createElement("div");

        taskRow.className = task.completed
            ? "task-row task-completed"
            : "task-row";

        taskRow.innerHTML = `
            <button class="task-check"
                aria-label="${task.completed ? "Mark as not done" : "Mark as done"} ${task.title}">
                ${task.completed ? "✓" : "○"}
            </button>

            <span class="task-category-icon
                ${task.category === "Garbage" ? "garbage-category" : ""}">
                ${task.category === "Garbage" ? "♲" : "✧"}
            </span>

            <span class="task-main">
                <strong>${task.title}</strong>
                <small>${task.category} · Due ${task.due} ${!task.completed && task.offset < 0 ? '<span class="overdue">Late</span>' : ""}</small>
            </span>

            <span class="task-assignee">
                <span class="tiny-avatar">AM</span>
                You
            </span>

            <button class="task-action
                ${task.completed ? "undo-task" : ""}">
                ${task.completed ? "✓ Done" : "Mark as done"}
            </button>
        `;

        taskRow.querySelector(".task-check")
            .addEventListener("click", () => toggleTask(task.id));

        taskRow.querySelector(".task-action")
            .addEventListener("click", () => toggleTask(task.id));

        taskList.appendChild(taskRow);
    });

    updateProgress();
}


// Complete or reopen a task

function toggleTask(id) {

    const task = tasks.find(task => task.id === id);

    if (!task) return;

    task.completed = !task.completed;

    renderTasks();

    if (task.completed) {
        showToast(`Nice work! ${task.title} is done.`);
    } else {
        showToast(`${task.title} was moved back to your list.`);
    }
}


// Calculate and update progress

function updateProgress() {

    const total = tasks.length;

    const completed = tasks.filter(
        task => task.completed
    ).length;

    const remaining = total - completed;

    const percentage = total > 0
        ? Math.round((completed / total) * 100)
        : 0;

    document.getElementById("progress-text").textContent =
        `${completed} of ${total} tasks done this week`;

    document.getElementById("progress-bar").style.width =
        `${percentage}%`;

    document.getElementById("progress-percent").textContent =
        `${percentage}%`;

    document.getElementById("task-count").textContent =
        `${remaining} remaining`;

    document.getElementById("nav-task-count").textContent =
        remaining;
}


// Display notification

let toastTimer;

function showToast(message) {

    const toast = document.getElementById("toast-message");

    toast.textContent = message;
    toast.hidden = false;

    clearTimeout(toastTimer);

    toastTimer = setTimeout(() => {
        toast.hidden = true;
    }, 3000);
}


document.querySelectorAll(".filter").forEach(button => {
    button.addEventListener("click", () => {
        statusFilter = button.dataset.filter;
        document.querySelectorAll(".filter").forEach(b => {
            b.classList.toggle("active", b === button);
            b.setAttribute("aria-pressed", String(b === button));
        });
        renderTasks();
    });
});
document.getElementById("category-filter").addEventListener("change", event => {
    categoryFilter = event.target.value;
    renderTasks();
});
// Load the page

renderTasks();
