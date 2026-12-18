const API = "/api";
let current = null;
const $ = (id) => document.getElementById(id);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) =>
  ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);
const fecha = (iso) => new Date(iso).toLocaleString("es-ES");
async function api(path, options = {}) {
  const res = await fetch(API + path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(`${res.status}: ${JSON.stringify(body.detail ?? res.statusText)}`);
  }
  return res.status === 204 ? null : res.json();
}
function msg(text, error = false) {
  $("msg").textContent = text;
  $("msg").className = error ? "error" : "ok";
}
async function loadList() {
  const items = await api("/incidents");
  $("list").innerHTML = items.map((i) => `
    <tr>
      <td>${i.id}</td><td>${esc(i.title)}</td>
      <td>${esc(i.priority)}</td><td>${esc(i.status)}</td>
      <td><button data-id="${i.id}">Ver</button></td>
    </tr>`).join("");
}
async function loadDetail(id) {
  const i = await api(`/incidents/${id}`);
  current = i.id;
  $("detail").hidden = false;
  $("d-title").textContent = `#${i.id} · ${i.title}`;
  $("d-desc").textContent = i.description || "(sin descripción)";
  $("d-prio").textContent = i.priority;
  $("d-dates").textContent = `creada ${fecha(i.created_at)} · actualizada ${fecha(i.updated_at)}`;
  $("d-status").value = i.status;
  const comments = await api(`/incidents/${id}/comments`);
  $("d-comments").innerHTML = comments.map((c) =>
    `<li><b>${esc(c.user_name)}</b> (${fecha(c.created_at)}): ${esc(c.comment)}</li>`
  ).join("") || "<li>Sin comentarios</li>";
}
const safe = (fn) => (e) => fn(e).catch((err) => msg(err.message, true));
$("list").addEventListener("click", safe(async (e) => {
  if (e.target.dataset.id) await loadDetail(e.target.dataset.id);
}));
$("form-new").addEventListener("submit", safe(async (e) => {
  e.preventDefault();
  const data = Object.fromEntries(new FormData(e.target));
  const i = await api("/incidents", { method: "POST", body: JSON.stringify(data) });
  e.target.reset();
  msg(`Incidencia #${i.id} creada`);
  await loadList();
  await loadDetail(i.id);
}));
$("d-save").addEventListener("click", safe(async () => {
  const body = JSON.stringify({ status: $("d-status").value });
  await api(`/incidents/${current}`, { method: "PUT", body });
  msg(`Estado de la incidencia #${current} actualizado`);
  await loadList();
  await loadDetail(current);
}));
$("d-delete").addEventListener("click", safe(async () => {
  if (!confirm(`¿Eliminar la incidencia #${current}?`)) return;
  await api(`/incidents/${current}`, { method: "DELETE" });
  $("detail").hidden = true;
 msg(`Incidencia #${current} eliminada`);
  await loadList();
}));
$("form-comment").addEventListener("submit", safe(async (e) => {
  e.preventDefault();
  const body = JSON.stringify({
    user_id: Number($("users").value),
    comment: $("new-comment").value,
  });
  await api(`/incidents/${current}/comments`, { method: "POST", body });
  $("new-comment").value = "";
  await loadDetail(current);
}));
safe(async () => {
  const users = await api("/users");
  $("users").innerHTML = users.map((u) =>
    `<option value="${u.id}">${esc(u.name)}</option>`).join("");
  await loadList();
})();
