const form = document.querySelector("#user-form-element");
const formTitle = document.querySelector("#form-title");
const userIdInput = document.querySelector("#user-id");
const passwordInput = document.querySelector("#password");
const passwordHint = document.querySelector("#password-hint");
const submitButton = document.querySelector("#submit-button");
const cancelButton = document.querySelector("#cancel-button");
const refreshButton = document.querySelector("#refresh-button");
const userRows = document.querySelector("#user-rows");
const userCount = document.querySelector("#user-count");
const statusMessage = document.querySelector("#status-message");

function showMessage(message, isError = false) {
  statusMessage.textContent = message;
  statusMessage.classList.toggle("error", isError);
}

async function request(url, options = {}) {
  const response = await fetch(url, options);
  const result = response.status === 204 ? null : await response.json();
  if (!response.ok) {
    const detail = result?.detail;
    const message = Array.isArray(detail)
      ? detail.map((issue) => issue.msg).join(" ")
      : detail || "The request could not be completed.";
    throw new Error(message);
  }
  return result;
}

function makeCell(value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  return cell;
}

function renderUsers(users) {
  userCount.textContent = String(users.length);
  userRows.replaceChildren();

  if (users.length === 0) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.className = "empty-state";
    cell.colSpan = 4;
    cell.textContent = "No users yet. Add one using the form above.";
    row.append(cell);
    userRows.append(row);
    return;
  }

  for (const user of users) {
    const row = document.createElement("tr");
    row.dataset.userId = String(user.id);
    row.append(
      makeCell(user.firstname),
      makeCell(user.lastname),
      makeCell(user.emailId),
    );

    const actionsCell = document.createElement("td");
    const actions = document.createElement("div");
    actions.className = "row-actions";

    const editButton = document.createElement("button");
    editButton.className = "button button-secondary";
    editButton.type = "button";
    editButton.dataset.action = "edit";
    editButton.textContent = "Edit";

    const deleteButton = document.createElement("button");
    deleteButton.className = "button button-delete";
    deleteButton.type = "button";
    deleteButton.dataset.action = "delete";
    deleteButton.textContent = "Delete";

    actions.append(editButton, deleteButton);
    actionsCell.append(actions);
    row.append(actionsCell);
    userRows.append(row);
  }
}

async function loadUsers() {
  userRows.replaceChildren();
  const loadingRow = document.createElement("tr");
  const loadingCell = document.createElement("td");
  loadingCell.className = "empty-state";
  loadingCell.colSpan = 4;
  loadingCell.textContent = "Loading users...";
  loadingRow.append(loadingCell);
  userRows.append(loadingRow);

  try {
    const users = await request("/api/users");
    renderUsers(users);
  } catch (error) {
    renderUsers([]);
    showMessage(error.message, true);
  }
}

function resetForm() {
  form.reset();
  userIdInput.value = "";
  passwordInput.required = true;
  passwordInput.placeholder = "At least 8 characters";
  passwordHint.textContent = "Passwords are securely hashed and never shown in the user list.";
  formTitle.textContent = "Add a user";
  submitButton.textContent = "Add user";
  cancelButton.hidden = true;
}

function editUser(user) {
  userIdInput.value = String(user.id);
  form.elements.firstname.value = user.firstname;
  form.elements.lastname.value = user.lastname;
  form.elements.emailId.value = user.emailId;
  passwordInput.value = "";
  passwordInput.required = true;
  passwordInput.placeholder = "Enter a new password";
  passwordHint.textContent = "Enter a new password to save this user's changes.";
  formTitle.textContent = "Edit user";
  submitButton.textContent = "Save changes";
  cancelButton.hidden = false;
  showMessage("");
  document.querySelector("#user-form").scrollIntoView({ behavior: "smooth" });
  form.elements.firstname.focus({ preventScroll: true });
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const userId = userIdInput.value;
  const user = {
    firstname: form.elements.firstname.value,
    lastname: form.elements.lastname.value,
    emailId: form.elements.emailId.value,
    password: passwordInput.value,
  };

  try {
    await request(userId ? `/api/users/${userId}` : "/api/users", {
      method: userId ? "PUT" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(user),
    });
    resetForm();
    showMessage(userId ? "User updated successfully." : "User added successfully.");
    await loadUsers();
  } catch (error) {
    showMessage(error.message, true);
  }
});

userRows.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;

  const row = button.closest("tr");
  const userId = row.dataset.userId;

  if (button.dataset.action === "edit") {
    try {
      const user = await request(`/api/users/${userId}`);
      editUser(user);
    } catch (error) {
      showMessage(error.message, true);
    }
    return;
  }

  if (button.dataset.action === "delete") {
    const confirmed = window.confirm("Delete this user? This cannot be undone.");
    if (!confirmed) return;

    try {
      await request(`/api/users/${userId}`, { method: "DELETE" });
      if (userIdInput.value === userId) resetForm();
      showMessage("User deleted successfully.");
      await loadUsers();
    } catch (error) {
      showMessage(error.message, true);
    }
  }
});

cancelButton.addEventListener("click", () => {
  resetForm();
  showMessage("");
});

refreshButton.addEventListener("click", loadUsers);

loadUsers();
