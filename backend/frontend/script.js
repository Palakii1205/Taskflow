const API_URL = "http://127.0.0.1:8000";

const taskForm = document.getElementById("taskForm");
const taskList = document.getElementById("taskList");

const titleInput = document.getElementById("title");
const priorityInput = document.getElementById("priority");
const dueDateInput = document.getElementById("dueDate");
const titleError = document.getElementById("titleError");


function saveTasks(tasks) {
    localStorage.setItem(
        "tasks",
        JSON.stringify(tasks)
    );
}


function getCachedTasks() {

    const data = localStorage.getItem("tasks");

    if (!data) {
        return [];
    }

    return JSON.parse(data);
}


function renderTasks(tasks) {

    taskList.replaceChildren();

    tasks.forEach(task => {

        const taskItem = document.createElement("div");

        taskItem.className = "task-item";

        const title = document.createElement("h3");
        title.textContent = task.title;

        const priority = document.createElement("p");
        priority.textContent =
            "Priority: " + task.priority;

        const dueDate = document.createElement("p");
        dueDate.textContent =
            "Due: " + (task.due_date || "No due date");

        const editButton =
            document.createElement("button");

        editButton.textContent = "Edit";

        editButton.addEventListener(
            "click",
            () => editTask(task)
        );

        const deleteButton =
            document.createElement("button");

        deleteButton.textContent = "Delete";

        deleteButton.addEventListener(
            "click",
            () => deleteTask(task.id)
        );

        taskItem.appendChild(title);
        taskItem.appendChild(priority);
        taskItem.appendChild(dueDate);
        taskItem.appendChild(editButton);
        taskItem.appendChild(deleteButton);

        taskList.appendChild(taskItem);
    });
}

async function loadTasks() {

    const cachedTasks = getCachedTasks();

    renderTasks(cachedTasks);

    try {

        const response = await fetch(
            `${API_URL}/tasks`
        );

        const tasks = await response.json();

        saveTasks(tasks);

        renderTasks(tasks);

    } catch (error) {

        console.error(
            "Could not load tasks:",
            error
        );
    }
}


loadTasks();


taskForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();

        const title =
            titleInput.value.trim();

        if (!title) {

            titleError.textContent =
                "Title is required.";

            return;
        }

        titleError.textContent = "";

        const task = {

            title: title,

            priority:
                priorityInput.value,

            due_date:
                dueDateInput.value || null,

            project_id: 1,

            status: "pending"
        };

        try {

            const response = await fetch(
                `${API_URL}/tasks`,
                {
                    method: "POST",

                    headers: {
                        "Content-Type":
                            "application/json"
                    },

                    body: JSON.stringify(task)
                }
            );

            if (!response.ok) {

                const error =
                    await response.json();

                console.error(error);

                return;
            }

            const createdTask =
                await response.json();

            const tasks =
                getCachedTasks();

            tasks.push(createdTask);

            saveTasks(tasks);

            renderTasks(tasks);

            taskForm.reset();

        } catch (error) {

            console.error(error);
        }
    }
);


async function deleteTask(taskId) {

    try {

        const response = await fetch(
            `${API_URL}/tasks/${taskId}`,
            {
                method: "DELETE"
            }
        );

        if (!response.ok) {
            return;
        }

        let tasks = getCachedTasks();

        tasks = tasks.filter(
            task => task.id !== taskId
        );

        saveTasks(tasks);

        renderTasks(tasks);

    } catch (error) {

        console.error(error);
    }
}


async function editTask(task) {

    const newTitle =
        prompt(
            "Enter new task title:",
            task.title
        );

    if (newTitle === null) {
        return;
    }

    const trimmedTitle =
        newTitle.trim();

    if (!trimmedTitle) {
        return;
    }

    const updatedTask = {

        title: trimmedTitle,

        priority: task.priority,

        due_date: task.due_date,

        status: task.status
    };

    try {

        const response = await fetch(
            `${API_URL}/tasks/${task.id}`,
            {
                method: "PUT",

                headers: {
                    "Content-Type":
                        "application/json"
                },

                body:
                    JSON.stringify(updatedTask)
            }
        );

        if (!response.ok) {
            return;
        }

        const result =
            await response.json();

        let tasks =
            getCachedTasks();

        tasks = tasks.map(
            item =>
                item.id === task.id
                    ? result
                    : item
        );

        saveTasks(tasks);

        renderTasks(tasks);

    } catch (error) {

        console.error(error);
    }
}