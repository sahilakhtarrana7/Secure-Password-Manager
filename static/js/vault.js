// ── Show / Hide password toggle ────────────────────────────────
function togglePwd(inputId, btn) {
  const input = document.getElementById(inputId);
  if (input.type === "password") {
    input.type = "text";
    btn.textContent = "🙈";
  } else {
    input.type = "password";
    btn.textContent = "👁";
  }
}

function toggleCardPwd(fieldId, btn) {
  const field = document.getElementById(fieldId);
  if (field.type === "password") {
    field.type = "text";
    btn.textContent = "🙈";
  } else {
    field.type = "password";
    btn.textContent = "👁";
  }
}

// ── Toast notification ─────────────────────────────────────────
function showToast(msg = "✅ Copied to clipboard!") {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  setTimeout(() => t.classList.add("hidden"), 2200);
}

// ── Copy password ──────────────────────────────────────────────
function copyPassword(fieldId) {
  const field = document.getElementById(fieldId);
  navigator.clipboard.writeText(field.value)
    .then(() => showToast("✅ Password copied!"))
    .catch(() => showToast("⚠ Copy failed"));
}

// ── Modal open / close ─────────────────────────────────────────
function openModal() {
  document.getElementById("modal").classList.remove("hidden");
  document.getElementById("siteName").value = "";
  document.getElementById("siteUser").value = "";
  document.getElementById("sitePass").value = "";
  document.getElementById("modalError").classList.add("hidden");
}
function closeModal() {
  document.getElementById("modal").classList.add("hidden");
}

// ── Password Generator ─────────────────────────────────────────
function generatePassword() {
  const upper  = document.getElementById("genUpper").checked;
  const nums   = document.getElementById("genNums").checked;
  const syms   = document.getElementById("genSyms").checked;
  const length = parseInt(document.getElementById("genLen").value);

  let chars = "abcdefghijklmnopqrstuvwxyz";
  if (upper) chars += "ABCDEFGHIJKLMNOPQRSTUVWXYZ";
  if (nums)  chars += "0123456789";
  if (syms)  chars += "!@#$%^&*()_+-=[]{}|;:,.<>?";

  let pwd = "";
  for (let i = 0; i < length; i++) {
    pwd += chars[Math.floor(Math.random() * chars.length)];
  }
  const passField = document.getElementById("sitePass");
  passField.value = pwd;
  passField.type = "text"; // show the generated password
}

// ── Load passwords from API ────────────────────────────────────
async function loadPasswords() {
  const q    = document.getElementById("searchInput").value;
  const list = document.getElementById("passwordList");
  list.innerHTML = '<div class="loading">Loading...</div>';

  const res  = await fetch(`/api/passwords?q=${encodeURIComponent(q)}`);
  const data = await res.json();

  if (data.length === 0) {
    list.innerHTML = `
      <div class="empty-state">
        <div class="empty-icon">🔒</div>
        <p>${q ? "No results found." : "Your vault is empty. Add your first password!"}</p>
      </div>`;
    return;
  }

  list.innerHTML = data.map(item => `
    <div class="pwd-card" id="card-${item.id}">
      <div class="pwd-info">
        <div class="pwd-site">🌐 ${escHtml(item.site)}</div>
        <div class="pwd-user">👤 ${escHtml(item.username)}</div>
        <div class="pwd-pass-row">
          <input type="password"
                 id="pass-${item.id}"
                 class="pwd-pass-field"
                 value="${escHtml(item.password)}"
                 readonly/>
          <button class="btn btn-ghost btn-sm"
                  onclick="toggleCardPwd('pass-${item.id}', this)"
                  title="Show/Hide">👁</button>
          <button class="btn btn-ghost btn-sm"
                  onclick="copyPassword('pass-${item.id}')"
                  title="Copy">📋</button>
        </div>
      </div>
      <div class="pwd-actions">
        <button class="btn btn-danger btn-sm"
                onclick="deletePassword(${item.id})"
                title="Delete">🗑</button>
      </div>
    </div>
  `).join("");
}

// ── Save new password ──────────────────────────────────────────
async function savePassword() {
  const site = document.getElementById("siteName").value.trim();
  const user = document.getElementById("siteUser").value.trim();
  const pass = document.getElementById("sitePass").value;
  const err  = document.getElementById("modalError");

  if (!site || !user || !pass) {
    err.textContent = "All fields are required.";
    err.classList.remove("hidden");
    return;
  }
  err.classList.add("hidden");

  const res = await fetch("/api/passwords", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ site, username: user, password: pass })
  });
  const data = await res.json();
  if (data.success) {
    closeModal();
    loadPasswords();
    showToast("✅ Password saved!");
  } else {
    err.textContent = data.error || "Failed to save.";
    err.classList.remove("hidden");
  }
}

// ── Delete password ────────────────────────────────────────────
async function deletePassword(id) {
  if (!confirm("Delete this password?")) return;
  await fetch(`/api/passwords/${id}`, { method: "DELETE" });
  loadPasswords();
  showToast("🗑 Password deleted.");
}

// ── Helpers ────────────────────────────────────────────────────
function escHtml(str) {
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

// ── Init ───────────────────────────────────────────────────────
loadPasswords();
