const form = document.querySelector("[data-testid='todo-form']"); 
const input = document.querySelector("[data-testid='todo-input']"); 
const list = document.querySelector("[data-testid='todo-list']"); 
const errorMessage = document.querySelector("[data-testid='error-message']"); 
const emptyMessage = document.querySelector("[data-testid='empty-message']"); 

async function requestJson(path, options = {}) { 
  const response = await fetch(path, { 
    headers: { 
      "Content-Type": "application/json", 
      ...(options.headers || {}), 
    }, 
    ...options, 
  }); 
  const data = await response.json(); 
  if (!response.ok) { 
    throw new Error(data.error || "Request failed"); 
  } 
  return data; 
} 

function showError(message) { 
  errorMessage.textContent = message; 
} 

function clearError() { 
  errorMessage.textContent = ""; 
} 

function createTodoElement(todo) { 
  const item = document.createElement("li"); 
  item.className = todo.completed ? "todo completed" : "todo"; 
  item.setAttribute("data-testid", "todo-item"); 
  item.setAttribute("data-todo-id", String(todo.id)); 
  item.setAttribute("data-completed", String(todo.completed)); 

  const title = document.createElement("span"); 
  title.setAttribute("data-testid", "todo-title"); 
  title.textContent = todo.title; 

  const actions = document.createElement("div"); 
  actions.className = "actions"; 

  const completeButton = document.createElement("button"); 
  completeButton.type = "button"; 
  completeButton.setAttribute("data-testid", "complete-todo"); 
  completeButton.textContent = todo.completed ? "Undo" : "Complete"; 
  completeButton.addEventListener("click", async () => { 
    await requestJson(`/api/todos/${todo.id}`, { 
      method: "PATCH", 
      body: JSON.stringify({ completed: !todo.completed }), 
    }); 
    await loadTodos(); 
  }); 

  const deleteButton = document.createElement("button"); 
  deleteButton.type = "button"; 
  deleteButton.setAttribute("data-testid", "delete-todo"); 
  deleteButton.textContent = "Delete"; 
  deleteButton.addEventListener("click", async () => { 
    await requestJson(`/api/todos/${todo.id}`, { 
      method: "DELETE", 
    }); 
    await loadTodos(); 
  }); 

  actions.append(completeButton, deleteButton); 
  item.append(title, actions); 
  return item; 
} 

function renderTodos(todos) { 
  list.innerHTML = ""; 
  emptyMessage.hidden = todos.length > 0; 
  for (const todo of todos) { 
    list.appendChild(createTodoElement(todo)); 
  } 
} 

async function loadTodos() { 
  const data = await requestJson("/api/todos"); 
  renderTodos(data.todos); 
} 

form.addEventListener("submit", async (event) => { 
  event.preventDefault(); 
  clearError(); 
  try { 
    const title = input.value.trim(); 
    await requestJson("/api/todos", { 
      method: "POST", 
      body: JSON.stringify({ title }), 
    }); 
    input.value = ""; 
    await loadTodos(); 
    input.focus(); 
  } catch (error) { 
    showError(error.message); 
  } 
}); 

loadTodos().catch((error) => { 
  showError(error.message); 
}); 
