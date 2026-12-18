/*
 * Vazifalar doskasi — frontend qismi (Client Side Rendering).
 *
 * Server brauzerga deyarli bo'sh HTML sahifa yuboradi. Ma'lumotlarni esa
 * shu skript REST API'dan fetch() orqali oladi va sahifani brauzerning
 * o'zida chizadi. API manzillari: /api/tasks/, /api/projects/, /api/auth/...
 */
"use strict";

const API = "/api";
const ENDPOINT = API + "/tasks/";
const PAGE_SIZE = 30;

// Maydonlar tavsifi: kartochka va formalar shu ro'yxat asosida chiziladi
const FIELDS = [
  {
    "name": "title",
    "label": "Vazifa",
    "type": "char"
  },
  {
    "name": "description",
    "label": "Izoh",
    "type": "text"
  },
  {
    "name": "priority",
    "label": "Muhimlik",
    "type": "choice",
    "choices": [
      [
        "low",
        "Past"
      ],
      [
        "medium",
        "O'rta"
      ],
      [
        "high",
        "Yuqori"
      ]
    ],
    "default": "medium"
  },
  {
    "name": "status",
    "label": "Holat",
    "type": "choice",
    "choices": [
      [
        "todo",
        "Rejada"
      ],
      [
        "doing",
        "Jarayonda"
      ],
      [
        "done",
        "Bajarildi"
      ]
    ],
    "default": "todo"
  },
  {
    "name": "due_date",
    "label": "Muddat",
    "type": "date"
  }
];
const F = Object.fromEntries(FIELDS.map((f) => [f.name, f]));
const PARENT = {"key": "project", "url": "/api/projects/", "label": "Loyiha", "all": "Barcha loyihalar"};
const COLUMNS = [["todo", "Rejada"], ["doing", "Jarayonda"], ["done", "Bajarildi"]];

const state = {
  user: null,
  parents: [],
  tasks: [],
  filters: {},
  page: 1,
};

// ---------------------------------------------------------------- yordamchilar
const $ = (selector) => document.querySelector(selector);
const esc = (value) =>
  String(value ?? "").replace(/[&<>"']/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[ch]);

function num(value) {
  const [whole, frac] = String(Number(value)).split(".");
  return whole.replace(/\B(?=(\d{3})+(?!\d))/g, " ") + (frac ? "." + frac : "");
}

const day = (value) => (value ? value.split("-").reverse().join(".") : "");

// Maydon qiymatini o'qishga qulay ko'rinishga keltiradi
function show(field, item) {
  const value = item[field.name];
  switch (field.type) {
    case "choice":
      return item[field.name + "_label"];
    case "date":
      return day(value);
    case "int":
    case "dec":
      return (field.prefix || "") + (field.plain ? value : num(value)) + (field.unit ? " " + field.unit : "");
    default:
      return value ?? "";
  }
}

function toast(message, isError = false) {
  const box = $("#toast");
  box.textContent = message;
  box.className = "toast show" + (isError ? " error" : "");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => (box.className = "toast"), 3200);
}

// ---------------------------------------------------------------- autentifikatsiya
// Session autentifikatsiya: login'dan keyin server brauzerga "sessionid"
// cookie beradi. O'zgartiruvchi so'rovlarda CSRF token ham yuborilishi shart.
function csrfToken() {
  const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
  return match ? decodeURIComponent(match[1]) : "";
}

const authHeaders = (method) => (method === "GET" ? {} : { "X-CSRFToken": csrfToken() });

async function login(username, password) {
  await request(API + "/auth/login/", "POST", { username, password });
}

async function logout() {
  await request(API + "/auth/logout/", "POST");
}

// ---------------------------------------------------------------- API so'rovlari
function send(url, method, body) {
  const headers = { Accept: "application/json", ...authHeaders(method) };
  if (body && !(body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
    body = JSON.stringify(body);
  }
  return fetch(url, { method, headers, body, credentials: "same-origin" });
}

async function request(url, method = "GET", body = undefined) {
  let response = await send(url, method, body);
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(errorText(response.status, data));
    error.status = response.status;
    throw error;
  }
  return data;
}

// DRF xatolarini ({"maydon": ["xabar"]}) tushunarli matnga aylantiradi
function errorText(status, data) {
  if (status === 429) return "Juda ko'p so'rov yuborildi (throttling). Biroz kutib, qayta urinib ko'ring.";
  if (data && data.detail) return data.detail;
  if (data && typeof data === "object" && Object.keys(data).length) {
    return Object.entries(data)
      .map(([key, value]) => {
        const label = F[key] ? F[key].label : key === PARENT.key ? PARENT.label : "";
        return (label ? label + ": " : "") + [].concat(value).join(" ");
      })
      .join("\n");
  }
  return `Xatolik yuz berdi (${status}).`;
}

async function loadMe() {
  try {
    state.user = await request(API + "/auth/me/");
  } catch {
    state.user = null;
  }
  renderUser();
}

// ---------------------------------------------------------------- ruxsatlar (faqat interfeys uchun)
// Haqiqiy tekshiruv serverda (permissions.py). Bu yerda faqat tugmalarni yashiramiz.
const canCreate = () => Boolean(state.user);
const canEdit = (item) => Boolean(state.user && item.owner === state.user.username);

// ---------------------------------------------------------------- ro'yxatni yuklash
async function loadParents() {
  state.parents = await request(PARENT.url);
  const select = document.querySelector(`#filters [name="${PARENT.key}"]`);
  select.innerHTML =
    `<option value="">${esc(PARENT.all)}</option>` +
    state.parents.map((p) => `<option value="${p.id}">${esc(p.name)}${p.tasks_count !== undefined ? ` (${p.tasks_count})` : ""}</option>`).join("");
}

async function loadTasks() {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(state.filters)) if (value !== "") params.set(key, value);
  params.set("page", state.page);
  $("#list").classList.add("loading");
  try {
    const data = await request(ENDPOINT + "?" + params);
    state.tasks = data.results;
    renderTasks();
    renderPager(data);
  } catch (error) {
    $("#list").innerHTML = `<p class="empty">${esc(error.message)}</p>`;
  } finally {
    $("#list").classList.remove("loading");
  }
}

function refresh() {
  state.page = 1;
  loadTasks();
}

// ---------------------------------------------------------------- chizish (render)
// Doskadagi kartochka. Egasi uni boshqa ustunga sudrab o'tkaza oladi.
function taskCard(task) {
  return `<article class="ticket" data-open="${task.id}" ${canEdit(task) ? 'draggable="true"' : ""}>
    <div class="ticket-top"><span class="badge b-${task.priority}">${esc(show(F.priority, task))}</span><span class="tag">${esc(task.project_name)}</span></div>
    <h3>${esc(task.title)}</h3>
    
    <p class="meta"><span class="meta-item">Muddat: ${esc(show(F.due_date, task))}</span></p>
    <div class="ticket-foot"><span class="owner">@${esc(task.owner)}</span>${actionButton(task)}</div>
  </article>`;
}

function renderTasks() {
  const box = $("#list");
  const items = state.tasks;
  box.innerHTML = COLUMNS.map(([value, label]) => {
    const cards = items.filter((item) => item.status === value);
    return `<section class="column col-${value}" data-column="${value}">
      <h2>${esc(label)} <span class="count">${cards.length}</span></h2>
      ${cards.map(taskCard).join("") || `<p class="column-empty">Bo'sh</p>`}
    </section>`;
  }).join("");
}

function renderPager(data) {
  const pages = Math.max(1, Math.ceil(data.count / PAGE_SIZE));
  const pager = $("#pager");
  if (pages === 1) return (pager.innerHTML = `<span class="total">Jami: ${data.count} ta</span>`);
  let buttons = "";
  for (let p = 1; p <= pages; p++) {
    buttons += `<button class="page ${p === state.page ? "active" : ""}" data-page="${p}">${p}</button>`;
  }
  pager.innerHTML = `
    <button data-page="${state.page - 1}" ${state.page === 1 ? "disabled" : ""}>←</button>
    ${buttons}
    <button data-page="${state.page + 1}" ${state.page === pages ? "disabled" : ""}>→</button>
    <span class="total">Jami: ${data.count} ta</span>`;
}

// "complete" amali: POST /api/tasks/<id>/complete/
function actionButton(task) {
  if (!canEdit(task) || task.status === "done") return "";
  return `<button class="btn act" data-action="complete" data-id="${task.id}">Bajarildi ✓</button>`;
}

async function runAction(id) {
  if (!state.user) return openLogin();
  try {
    const updated = await request(`${ENDPOINT}${id}/complete/`, "POST");
    state.tasks = state.tasks.map((x) => (x.id === id ? updated : x));
    renderTasks();
    if ($("#modal").open) openDetail(id);
    toast("Holat o'zgartirildi.");
  } catch (error) {
    toast(error.message, true);
  }
}

// Yozuvning to'liq ma'lumoti (modal oynada yoki yon panelda)
function detailHtml(item) {
  const rows = FIELDS.filter((f) => !["title"].includes(f.name) && !["text", "image", "file"].includes(f.type))
    .map((f) => `<dt>${esc(f.label)}</dt><dd>${esc(show(f, item))}</dd>`)
    .join("");
  const texts = FIELDS.filter((f) => f.type === "text" && item[f.name])
    .map((f) => `<h4>${esc(f.label)}</h4><p>${esc(item[f.name]).replace(/\n/g, "<br>")}</p>`)
    .join("");
  const picture = "";
  const file = "";
  const player = "";
  const owner = item.owner ? `<dt>Qo'shgan</dt><dd>${esc(item.owner)}</dd>` : "";
  const manage = canEdit(item)
    ? `<button class="btn ghost" data-edit="${item.id}">✎ Tahrirlash</button>
       <button class="btn danger" data-delete="${item.id}">O'chirish</button>`
    : "";
  return `
    ${picture}
    <h2 class="detail-title">${esc(item.title)}</h2>
    <dl class="facts"><dt>${esc(PARENT.label)}</dt><dd>${esc(item.project_name)}</dd>${rows}${owner}</dl>
    ${player}
    ${texts}
    <div class="detail-actions">${actionButton(item)}${file}${manage}</div>`;
}

// ---------------------------------------------------------------- modal oyna
function openModal(html) {
  $("#modalBody").innerHTML = html;
  const dialog = $("#modal");
  if (!dialog.open) dialog.showModal();
}

function closeModal() {
  $("#modal").close();
}

function openDetail(id) {
  const item = state.tasks.find((x) => x.id === id);
  if (item) openModal(detailHtml(item));
}

function openLogin(mode = "login") {
  const isLogin = mode === "login";
  openModal(`
    <h2>${isLogin ? "Tizimga kirish" : "Ro'yxatdan o'tish"}</h2>
    <form class="form" data-auth="${mode}">
      <label>Login <input name="username" required autocomplete="username"></label>
      <label>Parol <input name="password" type="password" required minlength="${isLogin ? 1 : 8}"
        autocomplete="${isLogin ? "current-password" : "new-password"}"></label>
      <p class="form-error"></p>
      <button class="btn primary">${isLogin ? "Kirish" : "Ro'yxatdan o'tish"}</button>
    </form>
    <p class="hint">Sinov uchun: <b>demo</b> / <b>demo12345</b></p>`);
}

async function submitAuth(form) {
  const username = form.username.value.trim();
  const password = form.password.value;
  try {
    await login(username, password);
    await loadMe();
    closeModal();
    toast(`Xush kelibsiz, ${state.user.username}!`);
    refresh();
  } catch (error) {
    form.querySelector(".form-error").textContent = error.message;
  }
}

// ---------------------------------------------------------------- qo'shish va tahrirlash formasi
function fieldInput(f, item) {
  const value = item ? item[f.name] : f.default ?? "";
  switch (f.type) {
    case "text":
      return `<label class="wide">${esc(f.label)}<textarea name="${f.name}" rows="4">${esc(value)}</textarea></label>`;
    case "choice":
      return `<label>${esc(f.label)}<select name="${f.name}">${f.choices
        .map(([key, label]) => `<option value="${key}" ${key === value ? "selected" : ""}>${esc(label)}</option>`)
        .join("")}</select></label>`;
    default: {
      const type = { int: "number", dec: "number", date: "date", email: "email" }[f.type] || "text";
      const extra = f.type === "dec" ? ` step="${f.step}" min="0"` : f.type === "int" ? ' step="1" min="0"' : "";
      return `<label>${esc(f.label)}<input type="${type}" name="${f.name}" value="${esc(value)}"${extra} ${f.type === "email" ? "" : "required"}></label>`;
    }
  }
}

function openForm(item = null) {
  const parentOptions = state.parents
    .map((p) => `<option value="${p.id}" ${item && item.project === p.id ? "selected" : ""}>${esc(p.name)}</option>`)
    .join("");
  openModal(`
    <h2>${item ? "Tahrirlash" : "Yangi: Vazifa"}</h2>
    <form class="form grid-form" data-form="${item ? item.id : ""}">
      <label>${esc(PARENT.label)}<select name="${PARENT.key}" required>${parentOptions}</select></label>
      ${FIELDS.filter((f) => !f.ro).map((f) => fieldInput(f, item)).join("")}
      <p class="form-error wide"></p>
      <button class="btn primary wide">${item ? "Saqlash" : "Qo'shish"}</button>
    </form>`);
}

// Formadagi qiymatlarni API'ga yuboriladigan ko'rinishga yig'adi
function collectForm(form) {
  const data = { [PARENT.key]: form.elements[PARENT.key].value };
  for (const f of FIELDS.filter((x) => !x.ro)) {
    const input = form.elements[f.name];
    data[f.name] = f.type === "bool" ? input.checked : input.value;
  }
  return data;
}

async function submitForm(form) {
  const id = form.dataset.form;
  try {
    if (id) await request(`${ENDPOINT}${id}/`, "PATCH", collectForm(form));
    else await request(ENDPOINT, "POST", collectForm(form));
    closeModal();
    toast(id ? "O'zgarishlar saqlandi." : "Muvaffaqiyatli qo'shildi.");
    refresh();
  } catch (error) {
    form.querySelector(".form-error").textContent = error.message;
  }
}

async function removeItem(id) {
  if (!confirm("Rostdan ham o'chirmoqchimisiz?")) return;
  try {
    await request(`${ENDPOINT}${id}/`, "DELETE");
    if ($("#modal").open) closeModal();
    toast("O'chirildi.");
    refresh();
  } catch (error) {
    toast(error.message, true);
  }
}

// ---------------------------------------------------------------- foydalanuvchi bloki
function renderUser() {
  const box = $("#userBox");
  if (!state.user) {
    box.innerHTML = `<button class="btn primary" data-login>Kirish</button>`;
    return;
  }
  box.innerHTML = `
    <span class="who" title="${state.user.is_staff ? "Administrator" : "Foydalanuvchi"}">👤 ${esc(state.user.username)}</span>
    ${canCreate() ? `<button class="btn primary" data-new>+ Vazifa</button>` : ""}
    <button class="btn ghost" data-logout>Chiqish</button>`;
}

// ---------------------------------------------------------------- hodisalar
function readFilters() {
  const form = $("#filters");
  state.filters = Object.fromEntries(new FormData(form));
  refresh();
}

let searchTimer;
$("#filters").addEventListener("input", (event) => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(readFilters, event.target.type === "search" ? 350 : 0);
});
$("#filters").addEventListener("submit", (event) => event.preventDefault());

document.addEventListener("submit", (event) => {
  const form = event.target;
  if (form.dataset.auth) {
    event.preventDefault();
    submitAuth(form);
  } else if (form.dataset.form !== undefined) {
    event.preventDefault();
    submitForm(form);
  }
});

document.addEventListener("click", async (event) => {
  const target = event.target.closest("button, a, [data-open], [data-select]");
  if (!target) return;
  const data = target.dataset;
  if (data.login !== undefined) return event.preventDefault(), openLogin("login");
  if (data.logout !== undefined) {
    await logout();
    state.user = null;
    renderUser();
    toast("Tizimdan chiqdingiz.");
    return refresh();
  }
  if (data.close !== undefined) return closeModal();
  if (data.new !== undefined) return openForm();
  if (data.action) return event.stopPropagation(), runAction(Number(data.id));
  if (data.edit) return openForm(state.tasks.find((x) => x.id === Number(data.edit)));
  if (data.delete) return removeItem(Number(data.delete));
  if (data.page) {
    state.page = Number(data.page);
    window.scrollTo({ top: 0, behavior: "smooth" });
    return loadTasks();
  }
  if (data.open) return openDetail(Number(data.open));
});

$("#modal").addEventListener("click", (event) => {
  if (event.target.id === "modal") closeModal(); // fon ustiga bosilganda yopiladi
});

// Kartochkani boshqa ustunga sudrab o'tkazish (drag & drop) — PATCH so'rovi yuboriladi
$("#list").addEventListener("dragstart", (event) => {
  const card = event.target.closest("[data-open]");
  if (card) event.dataTransfer.setData("text/plain", card.dataset.open);
});
$("#list").addEventListener("dragover", (event) => {
  if (event.target.closest(".column")) event.preventDefault();
});
$("#list").addEventListener("drop", async (event) => {
  const column = event.target.closest(".column");
  const id = event.dataTransfer.getData("text/plain");
  if (!column || !id) return;
  event.preventDefault();
  try {
    await request(`${ENDPOINT}${id}/`, "PATCH", { status: column.dataset.column });
    loadTasks();
  } catch (error) {
    toast(error.message, true);
  }
});

// ---------------------------------------------------------------- ishga tushirish
(async function start() {
  await loadMe();
  try {
    await loadParents();
  } catch (error) {
    toast(error.message, true);
  }
  readFilters();
})();
