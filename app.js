const API = "http://127.0.0.1:8000";

// Protect page
if (!localStorage.getItem("token")) {
  window.location.href = "login.html";
}

function logout() {
  localStorage.removeItem("token");
  window.location.href = "login.html";
}

async function loadTasks() {
  try {
    const res = await fetch(`${API}/tasks`);
    if (!res.ok) throw new Error("Failed to load tasks");
    
    const tasks = await res.json();
    
    // Update stats first
    updateStats(tasks);
    
    // Then render list
    renderTasks(tasks);
  } catch (err) {
    console.error(err);
    document.getElementById("taskList").innerHTML = 
      `<p class="empty">Cannot connect to server</p>`;
  }
}

function updateStats(tasks) {
  const total = tasks.length;
  const completed = tasks.filter(t => t.status === "Completed").length;
  const pending = total - completed;

  const totalEl = document.getElementById("totalTasks");
  const completedEl = document.getElementById("completedTasks");
  const pendingEl = document.getElementById("pendingTasks");

  if (totalEl) totalEl.textContent = total;
  if (completedEl) completedEl.textContent = completed;
  if (pendingEl) pendingEl.textContent = pending;
}

function renderTasks(tasks) {
  const container = document.getElementById("taskList");

  if (!tasks || tasks.length === 0) {
    container.innerHTML = `<p class="empty">No tasks yet. Add one above!</p>`;
    return;
  }

  container.innerHTML = tasks.map(task => `
    <div class="task-item">
      <div class="task-info">
        <h4>#${task.id} — ${task.title}</h4>
        <div class="meta">Created: ${new Date(task.created_at).toLocaleString()}</div>
      </div>
      <div style="display:flex; align-items:center; gap:1rem;">
        <span class="status-badge ${task.status === 'Completed' ? 'status-completed' : 'status-pending'}">
          ${task.status}
        </span>
        <div class="task-actions">
          ${task.status === "Not Completed" 
            ? `<button class="btn-sm btn-complete" onclick="changeStatus(${task.id}, 'Completed')">Mark Complete</button>`
            : `<button class="btn-sm btn-pending" onclick="changeStatus(${task.id}, 'Not Completed')">Mark Pending</button>`
          }
          <button class="btn-sm btn-delete" onclick="deleteTask(${task.id})">Delete</button>
        </div>
      </div>
    </div>
  `).join("");
}

async function addTask() {
  const select = document.getElementById("taskTitle");
  const title = select.value;

  if (!title) {
    alert("Please select a task title");
    return;
  }

  try {
    const res = await fetch(`${API}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title })
    });

    if (res.ok) {
      select.value = "";
      await loadTasks();   // wait for reload
    } else {
      alert("Failed to add task");
    }
  } catch (err) {
    alert("Server error");
  }
}

async function changeStatus(id, status) {
  try {
    const res = await fetch(`${API}/tasks/${id}/status`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status })
    });

    if (res.ok) {
      await loadTasks();
    }
  } catch (err) {
    alert("Failed to update status");
  }
}

async function deleteTask(id) {
  if (!confirm("Delete this task?")) return;

  try {
    const res = await fetch(`${API}/tasks/${id}`, {
      method: "DELETE"
    });

    if (res.ok) {
      await loadTasks();
    }
  } catch (err) {
    alert("Failed to delete");
  }
}

// Load on start
loadTasks();