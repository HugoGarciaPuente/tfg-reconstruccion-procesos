// Mini-ERP for the benchmark processes (ADR-005, ADR-006).
// Static page opened with file:// inside Windows Sandbox: no server, no network.
// The case data comes from datos.js (window.MINIERP_SEED), built by snap2bpmn.bench.cases.
// The app never takes a business decision itself: it shows the data and the user chooses
// the action, so each decision of the process is a visible choice in the session.
"use strict";

const SEED = window.MINIERP_SEED;
const STORE_KEY = "minierp-state";
const view = document.getElementById("view");

// ---------- state ----------

function freshState() {
  const s = JSON.parse(JSON.stringify(SEED));
  s.sent_emails = [];
  s.drafts = {};
  return s;
}

function loadState() {
  try {
    const saved = JSON.parse(localStorage.getItem(STORE_KEY));
    if (saved && saved.case_id === SEED.case_id) return saved;
  } catch (e) { /* corrupted storage: start again */ }
  return freshState();
}

let state = null;
function save() { localStorage.setItem(STORE_KEY, JSON.stringify(state)); }

// ---------- helpers ----------

const esc = (v) => String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function money(n) {
  const [int, dec] = Math.abs(n).toFixed(2).split(".");
  return (n < 0 ? "-" : "") + int.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "," + dec + " €";
}
const amountText = (n) => money(n).replace(" €", "");

function parseAmount(text) {
  const t = text.trim();
  if (!/^(\d{1,3}(\.\d{3})+|\d+)(,\d{1,2})?$/.test(t)) return null;
  return Number(t.replace(/\./g, "").replace(",", "."));
}

const date = (iso) => iso.split("-").reverse().join("/");
const norm = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
const matches = (query, ...fields) => !query || fields.some((f) => norm(f).includes(norm(query)));

const find = (collection, key, value) => state[collection].find((r) => r[key] === value);
const supplier = (id) => find("suppliers", "id", id);
const customer = (id) => find("customers", "id", id);
const article = (code) => find("articles", "code", code);
const total = (lines) => lines.reduce((sum, l) => sum + l.price * l.quantity, 0);

function nextId(collection, prefix, width) {
  const nums = state[collection].map((r) => r.id).filter((id) => id.startsWith(prefix)).map((id) => Number(id.slice(prefix.length)));
  return prefix + String(Math.max(0, ...nums) + 1).padStart(width, "0");
}

// Every action takes effect after a short delay (settings.action_delay_ms), as in a real ERP.
// It was added so that SnapProcess could read the clicked control before the page changes, but with
// 500 ms it does not: SnapProcess still records the element of the next screen at the click point
// (2026-12-07 recordings, see banco/resultados/2026-12-07-minierp-sandbox and ADR-006).
const later = (fn) => setTimeout(fn, state.settings.action_delay_ms ?? 0);

function go(hash, message) {
  if (message) sessionStorage.setItem("minierp-status", message);
  later(() => { location.hash = hash; });
}

// Choices are radio buttons, not drop-down lists: a list is picked with the keyboard or in a pop-up,
// and SnapProcess does not record arrow keys. A click on a named radio button is recorded.
function radios(name, legend, options, selected) {
  return `<fieldset class="choices" id="${name}"><legend>${esc(legend)}</legend>${options.map((o) =>
    `<label class="choice"><input type="radio" name="${name}" value="${esc(o.value)}"${o.value === selected ? " checked" : ""}> ${esc(o.label)}</label>`).join("")}</fieldset>`;
}
const chosen = (name) => document.querySelector(`input[name="${name}"]:checked`)?.value ?? "";

function statusLine() {
  const m = sessionStorage.getItem("minierp-status") || "";
  sessionStorage.removeItem("minierp-status");
  return `<p class="status" role="status">${esc(m)}</p>`;
}

function page(title, html) {
  document.title = `${title} · Mini-ERP`;
  view.innerHTML = `<h1>${esc(title)}</h1>${statusLine()}${html}`;
  for (const a of document.querySelectorAll(".side a")) {
    const href = a.getAttribute("href");
    a.classList.toggle("active", location.hash === href || (href !== "#/" && location.hash.startsWith(href)));
  }
  // Every screen starts at the top. focus() on <main> would scroll it when the page is taller than
  // the window, and the scroll depends on the previous screen: then the trace clicks miss (2026-12-07).
  view.focus({ preventScroll: true });
  window.scrollTo(0, 0);
}

function setError(id, text) {
  const el = document.getElementById(id);
  if (el) el.textContent = text;
  return !text;
}

function searchForm(id, labelText, value) {
  return `<form class="search" id="${id}">
    <div><label for="${id}-q">${esc(labelText)}</label><input id="${id}-q" name="q" value="${esc(value)}" autocomplete="off"></div>
    <button type="submit">Buscar</button></form>`;
}

function onSearch(id, route) {
  document.getElementById(id).addEventListener("submit", (e) => {
    e.preventDefault();
    const q = document.getElementById(`${id}-q`).value.trim();
    go(q ? `${route}?q=${encodeURIComponent(q)}` : route);
  });
}

function table(caption, headers, rows, emptyText) {
  const head = headers.map((h) => `<th scope="col"${h.num ? ' class="num"' : ""}>${esc(h.label ?? h)}</th>`).join("");
  const body = rows.length ? rows.join("") : `<tr><td class="empty" colspan="${headers.length}">${esc(emptyText)}</td></tr>`;
  return `<table aria-label="${esc(caption)}"><thead><tr>${head}</tr></thead><tbody>${body}</tbody></table>`;
}

// Stock is only shown after a query that takes a while (friction: wait)
function stockButton(code, targetId) {
  return `<button type="button" data-stock="${esc(code)}" data-target="${targetId}">Consultar stock</button>`;
}

function wireStockButtons() {
  for (const b of view.querySelectorAll("button[data-stock]")) {
    b.addEventListener("click", () => {
      const out = document.getElementById(b.dataset.target);
      b.disabled = true;
      out.textContent = "Consultando stock…";
      setTimeout(() => {
        out.textContent = `${article(b.dataset.stock).stock} unidades`;
        b.disabled = false;
      }, state.settings.stock_delay_ms);
    });
  }
}

// ---------- home ----------

function home() {
  const pendingApproval = state.supplier_invoices.filter((i) => i.status === "Pendiente de aprobación").length;
  const blocked = state.sales_orders.filter((o) => o.status === "Bloqueado").length;
  page("Inicio", `<div class="tiles">
    <div class="tile"><div>Facturas pendientes de aprobación</div><div class="n">${pendingApproval}</div></div>
    <div class="tile"><div>Pedidos bloqueados</div><div class="n">${blocked}</div></div>
    <div class="tile"><div>Reclamaciones registradas</div><div class="n">${state.claims.length}</div></div>
  </div>`);
}

// ---------- purchases ----------

function purchaseOrders(q) {
  const rows = state.purchase_orders
    .filter((o) => matches(q, o.id, supplier(o.supplier_id).name))
    .map((o) => `<tr><td><a href="#/compras/pedidos/${esc(o.id)}">${esc(o.id)}</a></td><td>${esc(supplier(o.supplier_id).name)}</td>
      <td>${date(o.date)}</td><td>${esc(o.description)}</td><td class="num">${money(o.amount)}</td><td>${esc(o.status)}</td></tr>`);
  page("Pedidos de compra", searchForm("po-search", "Buscar por número o proveedor", q) +
    table("Pedidos de compra", ["Número", "Proveedor", "Fecha", "Descripción", { label: "Importe", num: true }, "Estado"], rows,
      "No se ha encontrado ningún pedido de compra."));
  onSearch("po-search", "#/compras/pedidos");
}

function purchaseOrder(id) {
  const o = find("purchase_orders", "id", id);
  if (!o) return notFound();
  page(`Pedido de compra ${o.id}`, `<div class="panel"><dl class="fields">
    <dt>Proveedor</dt><dd>${esc(supplier(o.supplier_id).name)}</dd>
    <dt>Fecha</dt><dd>${date(o.date)}</dd>
    <dt>Descripción</dt><dd>${esc(o.description)}</dd>
    <dt>Importe</dt><dd>${money(o.amount)}</dd>
    <dt>Estado</dt><dd>${esc(o.status)}</dd></dl></div>
    <div class="actions">
      ${o.status === "Recibido" ? `<button class="primary" id="register-invoice">Registrar factura de este pedido</button>` : ""}
      <button id="back">Volver al listado</button></div>`);
  document.getElementById("back").onclick = () => go("#/compras/pedidos");
  const r = document.getElementById("register-invoice");
  if (r) r.onclick = () => go(`#/compras/facturas/nueva?pedido=${encodeURIComponent(o.id)}`);
}

function invoices() {
  const rows = state.supplier_invoices.map((i) => `<tr><td><a href="#/compras/facturas/${esc(i.id)}">${esc(i.number)}</a></td>
    <td>${esc(supplier(i.supplier_id).name)}</td><td>${esc(i.purchase_order_id)}</td><td>${date(i.date)}</td>
    <td class="num">${money(i.amount)}</td><td>${esc(i.status)}</td></tr>`);
  page("Facturas de proveedor", `<div class="actions" style="margin:0 0 16px"><button class="primary" id="new-invoice">Nueva factura</button></div>` +
    table("Facturas de proveedor", ["Factura", "Proveedor", "Pedido", "Fecha", { label: "Importe", num: true }, "Estado"], rows, "No hay facturas."));
  document.getElementById("new-invoice").onclick = () => go("#/compras/facturas/nueva");
}

const INVOICE_ACTIONS = [
  ["register", "Registrar", "Registrada"],
  ["approval", "Enviar a aprobación", "Pendiente de aprobación"],
  ["incident", "Registrar incidencia", "Incidencia"],
  ["reject", "Rechazar", "Rechazada"],
];

function newInvoice(params) {
  const order = params.pedido ? find("purchase_orders", "id", params.pedido) : null;
  const supplierField = order
    ? `<label for="inv-supplier">Proveedor</label><input id="inv-supplier" value="${esc(supplier(order.supplier_id).name)}" readonly>`
    : radios("inv-supplier", "Proveedor", state.suppliers.map((s) => ({ value: s.id, label: s.name })));
  page("Nueva factura de proveedor", `<form class="panel" id="inv-form" novalidate>
    ${supplierField}<div class="error" id="err-supplier"></div>
    <label for="inv-order">Pedido de compra</label><input id="inv-order" value="${esc(order ? order.id : "")}" ${order ? "readonly" : ""} autocomplete="off">
    <label for="inv-number">Número de factura</label><input id="inv-number" autocomplete="off"><div class="error" id="err-number"></div>
    <label for="inv-date">Fecha de factura</label><input id="inv-date" class="short" value="${date(state.work_date)}" autocomplete="off">
    <label for="inv-amount">Importe (€)</label><input id="inv-amount" class="short" autocomplete="off"><div class="error" id="err-amount"></div>
    <div class="actions">${INVOICE_ACTIONS.map(([k, label], i) => `<button type="button" ${i === 0 ? 'class="primary"' : ""} data-action="${k}">${label}</button>`).join("")}</div>
  </form>`);
  for (const b of view.querySelectorAll("button[data-action]")) {
    b.onclick = () => {
      const supplierId = order ? order.supplier_id : chosen("inv-supplier");
      const number = document.getElementById("inv-number").value.trim();
      const amount = parseAmount(document.getElementById("inv-amount").value);
      const ok = [
        setError("err-supplier", supplierId ? "" : "Selecciona el proveedor."),
        setError("err-number", number ? "" : "Escribe el número de factura."),
        setError("err-amount", amount !== null ? "" : "Importe no válido. Usa coma decimal, por ejemplo 250,00."),
      ].every(Boolean);
      if (!ok) return;
      const [, , status] = INVOICE_ACTIONS.find(([k]) => k === b.dataset.action);
      const poId = document.getElementById("inv-order").value.trim();
      const invoice = { id: nextId("supplier_invoices", "FP-", 4), number, supplier_id: supplierId, purchase_order_id: poId,
        date: document.getElementById("inv-date").value.trim().split("/").reverse().join("-"), amount, status };
      state.supplier_invoices.push(invoice);
      const po = find("purchase_orders", "id", poId);
      if (po && (status === "Registrada" || status === "Pendiente de aprobación")) po.status = "Facturado";
      save();
      go(`#/compras/facturas/${invoice.id}`, `Factura ${number} guardada con el estado «${status}».`);
    };
  }
}

function invoice(id) {
  const i = find("supplier_invoices", "id", id);
  if (!i) return notFound();
  page(`Factura ${i.number}`, `<div class="panel"><dl class="fields">
    <dt>Proveedor</dt><dd>${esc(supplier(i.supplier_id).name)}</dd>
    <dt>Pedido de compra</dt><dd>${esc(i.purchase_order_id)}</dd>
    <dt>Fecha de factura</dt><dd>${esc(date(i.date))}</dd>
    <dt>Importe</dt><dd>${money(i.amount)}</dd>
    <dt>Estado</dt><dd>${esc(i.status)}</dd></dl></div>
    <div class="actions"><button class="primary" id="reply">Responder al proveedor</button><button id="back">Volver a facturas</button></div>`);
  document.getElementById("reply").onclick = () => go(`#/correo/responder/invoice/${i.id}`);
  document.getElementById("back").onclick = () => go("#/compras/facturas");
}

// ---------- sales ----------

function customers(q) {
  const rows = state.customers.filter((c) => matches(q, c.name, c.nif, c.id))
    .map((c) => `<tr><td>${esc(c.id)}</td><td><a href="#/ventas/clientes/${esc(c.id)}">${esc(c.name)}</a></td><td>${esc(c.nif)}</td><td>${esc(c.email)}</td></tr>`);
  page("Clientes", `<div class="inline">${searchForm("cu-search", "Buscar por nombre o NIF", q)}
    <div class="actions" style="margin:0 0 16px"><button id="new-customer">Nuevo cliente</button></div></div>` +
    table("Clientes", ["Código", "Nombre", "NIF", "Correo electrónico"], rows, "No se ha encontrado ningún cliente."));
  onSearch("cu-search", "#/ventas/clientes");
  document.getElementById("new-customer").onclick = () => go("#/ventas/clientes/nuevo");
}

function customerPage(id) {
  const c = customer(id);
  if (!c) return notFound();
  const rows = state.sales_orders.filter((o) => o.customer_id === id)
    .map((o) => `<tr><td><a href="#/ventas/pedidos/${esc(o.id)}">${esc(o.id)}</a></td><td>${date(o.date)}</td><td class="num">${money(total(o.lines))}</td><td>${esc(o.status)}</td></tr>`);
  page(c.name, `<div class="panel"><dl class="fields">
    <dt>Código</dt><dd>${esc(c.id)}</dd><dt>NIF</dt><dd>${esc(c.nif)}</dd>
    <dt>Correo electrónico</dt><dd>${esc(c.email)}</dd>
    <dt>Límite de crédito</dt><dd>${money(c.credit_limit)}</dd>
    <dt>Riesgo pendiente</dt><dd>${money(c.outstanding)}</dd></dl></div>
    <div class="actions" style="margin:0 0 8px"><button class="primary" id="new-order">Nuevo pedido</button><button id="back">Volver a clientes</button></div>
    <h2>Pedidos del cliente</h2>` +
    table("Pedidos del cliente", ["Pedido", "Fecha", { label: "Importe", num: true }, "Estado"], rows, "El cliente no tiene pedidos."));
  document.getElementById("new-order").onclick = () => go(`#/ventas/pedidos/nuevo/${c.id}`);
  document.getElementById("back").onclick = () => go("#/ventas/clientes");
}

function newCustomer() {
  page("Nuevo cliente", `<form class="panel" id="cu-form" novalidate>
    <label for="cu-name">Nombre</label><input id="cu-name" autocomplete="off"><div class="error" id="err-name"></div>
    <label for="cu-nif">NIF</label><input id="cu-nif" class="short" autocomplete="off"><div class="error" id="err-nif"></div>
    <label for="cu-user">Correo electrónico</label>
    <div class="email-parts"><input id="cu-user" aria-label="Correo electrónico: usuario" autocomplete="off"><span>@</span>
      <input id="cu-domain" aria-label="Correo electrónico: dominio" autocomplete="off"></div><div class="error" id="err-email"></div>
    <label for="cu-limit">Límite de crédito (€)</label><input id="cu-limit" class="short" value="1.500,00" autocomplete="off"><div class="error" id="err-limit"></div>
    <div class="actions"><button class="primary" type="button" id="save">Guardar cliente</button><button type="button" id="cancel">Cancelar</button></div>
  </form>`);
  document.getElementById("cancel").onclick = () => go("#/ventas/clientes");
  document.getElementById("save").onclick = () => {
    const v = (id) => document.getElementById(id).value.trim();
    const limit = parseAmount(v("cu-limit"));
    const ok = [
      setError("err-name", v("cu-name") ? "" : "Escribe el nombre."),
      setError("err-nif", /^[A-Z]\d{8}$/i.test(v("cu-nif")) ? "" : "NIF no válido: una letra y ocho cifras."),
      setError("err-email", v("cu-user") && v("cu-domain").includes(".") ? "" : "Correo no válido."),
      setError("err-limit", limit !== null ? "" : "Importe no válido. Usa coma decimal, por ejemplo 1.500,00."),
    ].every(Boolean);
    if (!ok) return;
    const c = { id: nextId("customers", "C", 2), name: v("cu-name"), nif: v("cu-nif").toUpperCase(),
      email: `${v("cu-user")}@${v("cu-domain")}`, credit_limit: limit, outstanding: 0 };
    state.customers.push(c);
    save();
    go(`#/ventas/clientes/${c.id}`, `Cliente ${c.name} dado de alta.`);
  };
}

function salesOrders(q) {
  const rows = state.sales_orders.filter((o) => matches(q, o.id, customer(o.customer_id).name))
    .map((o) => `<tr><td><a href="#/ventas/pedidos/${esc(o.id)}">${esc(o.id)}</a></td><td>${esc(customer(o.customer_id).name)}</td>
      <td>${date(o.date)}</td><td class="num">${money(total(o.lines))}</td><td>${esc(o.status)}</td></tr>`);
  page("Pedidos de cliente", searchForm("so-search", "Buscar por número o cliente", q) +
    table("Pedidos de cliente", ["Pedido", "Cliente", "Fecha", { label: "Importe", num: true }, "Estado"], rows, "No se ha encontrado ningún pedido."));
  onSearch("so-search", "#/ventas/pedidos");
}

const ORDER_ACTIONS = [
  ["confirm", "Confirmar pedido", "Confirmado"],
  ["partial", "Confirmar entrega parcial", "Entrega parcial"],
  ["block", "Bloquear hasta pago anticipado", "Bloqueado"],
];

function newOrder(customerId) {
  const c = customer(customerId);
  if (!c) return notFound();
  const lines = (state.drafts[customerId] ||= []);
  const rows = lines.map((l, i) => `<tr><td>${esc(l.code)}</td><td>${esc(article(l.code).name)}</td><td class="num">${money(l.price)}</td>
    <td class="num">${l.quantity}</td><td class="num">${money(l.price * l.quantity)}</td>
    <td><span id="stock-${i}"></span> ${stockButton(l.code, `stock-${i}`)}</td>
    <td><button type="button" data-remove="${i}" aria-label="Quitar la línea ${esc(l.code)}">Quitar</button></td></tr>`);
  page(`Nuevo pedido · ${c.name}`, `<form class="panel" id="line-form" novalidate><div class="inline">
      <div><label for="line-code">Artículo (código)</label><input id="line-code" class="short" autocomplete="off"></div>
      <div><label for="line-qty">Cantidad</label><input id="line-qty" class="short" autocomplete="off"></div>
      <button type="submit">Añadir línea</button></div><div class="error" id="err-line"></div></form>` +
    table("Líneas del pedido", ["Código", "Artículo", { label: "Precio", num: true }, { label: "Cantidad", num: true }, { label: "Importe", num: true }, "Stock", ""], rows,
      "El pedido todavía no tiene líneas.") +
    `<p><strong>Total del pedido: ${money(total(lines))}</strong></p>
    <div class="actions">${ORDER_ACTIONS.map(([k, label], i) => `<button type="button" ${i === 0 ? 'class="primary"' : ""} data-action="${k}">${label}</button>`).join("")}
      <button type="button" id="to-customer">Ver ficha del cliente</button></div><div class="error" id="err-order"></div>`);
  wireStockButtons();
  document.getElementById("to-customer").onclick = () => go(`#/ventas/clientes/${c.id}`);
  document.getElementById("line-form").addEventListener("submit", (e) => {
    e.preventDefault();
    const code = document.getElementById("line-code").value.trim().toUpperCase();
    const qty = Number(document.getElementById("line-qty").value.trim());
    const a = article(code);
    if (!a) return setError("err-line", `No existe ningún artículo con el código ${code || "(vacío)"}.`);
    if (!Number.isInteger(qty) || qty <= 0) return setError("err-line", "La cantidad debe ser un número entero mayor que cero.");
    lines.push({ code, quantity: qty, price: a.price });
    save();
    later(() => newOrder(customerId));
  });
  for (const b of view.querySelectorAll("button[data-remove]")) {
    b.onclick = () => { lines.splice(Number(b.dataset.remove), 1); save(); later(() => newOrder(customerId)); };
  }
  for (const b of view.querySelectorAll("button[data-action]")) {
    b.onclick = () => {
      if (!lines.length) return setError("err-order", "Añade al menos una línea.");
      const [, , status] = ORDER_ACTIONS.find(([k]) => k === b.dataset.action);
      const order = { id: nextId("sales_orders", "PV-2026-", 4), customer_id: c.id, date: state.work_date, status,
        lines: lines.map((l) => ({ ...l })) };
      if (status !== "Bloqueado") {
        for (const l of order.lines) {
          const a = article(l.code);
          if (status === "Entrega parcial") l.served = Math.min(l.quantity, Math.max(0, a.stock));
          a.stock -= status === "Entrega parcial" ? l.served : l.quantity;
        }
        const billed = order.lines.reduce((sum, l) => sum + l.price * (l.served ?? l.quantity), 0);
        c.outstanding = Math.round((c.outstanding + billed) * 100) / 100;
      }
      state.sales_orders.push(order);
      delete state.drafts[c.id];
      save();
      go(`#/ventas/pedidos/${order.id}`, `Pedido ${order.id} guardado con el estado «${status}».`);
    };
  }
}

function salesOrder(id) {
  const o = find("sales_orders", "id", id);
  if (!o) return notFound();
  const partial = o.lines.some((l) => l.served !== undefined);
  const rows = o.lines.map((l) => `<tr><td>${esc(l.code)}</td><td>${esc(article(l.code).name)}</td><td class="num">${money(l.price)}</td>
    <td class="num">${l.quantity}</td>${partial ? `<td class="num">${l.served}</td>` : ""}<td class="num">${money(l.price * l.quantity)}</td></tr>`);
  const headers = ["Código", "Artículo", { label: "Precio", num: true }, { label: "Cantidad", num: true }];
  if (partial) headers.push({ label: "Servido", num: true });
  headers.push({ label: "Importe", num: true });
  page(`Pedido ${o.id}`, `<div class="panel"><dl class="fields">
    <dt>Cliente</dt><dd><a href="#/ventas/clientes/${esc(o.customer_id)}">${esc(customer(o.customer_id).name)}</a></dd>
    <dt>Fecha</dt><dd>${date(o.date)}</dd><dt>Estado</dt><dd>${esc(o.status)}</dd>
    <dt>Total</dt><dd>${money(total(o.lines))}</dd></dl></div>` +
    table("Líneas del pedido", headers, rows, "") +
    `<div class="actions">
      ${o.status === "Entregado" ? `<button class="primary" id="claim">Registrar reclamación</button>` : `<button class="primary" id="reply">Responder al cliente</button>`}
      <button id="back">Volver a pedidos</button></div>`);
  const claim = document.getElementById("claim");
  if (claim) claim.onclick = () => go(`#/posventa/reclamaciones/nueva/${o.id}`);
  const reply = document.getElementById("reply");
  if (reply) reply.onclick = () => go(`#/correo/responder/order/${o.id}`);
  document.getElementById("back").onclick = () => go("#/ventas/pedidos");
}

// ---------- warehouse ----------

function articles(q) {
  const rows = state.articles.filter((a) => matches(q, a.code, a.name))
    .map((a) => `<tr><td><a href="#/almacen/articulos/${esc(a.code)}">${esc(a.code)}</a></td><td>${esc(a.name)}</td><td class="num">${money(a.price)}</td></tr>`);
  page("Artículos y stock", searchForm("ar-search", "Buscar por código o nombre", q) +
    table("Artículos", ["Código", "Artículo", { label: "Precio", num: true }], rows, "No se ha encontrado ningún artículo."));
  onSearch("ar-search", "#/almacen/articulos");
}

function articlePage(code) {
  const a = article(code);
  if (!a) return notFound();
  page(`${a.code} · ${a.name}`, `<div class="panel"><dl class="fields">
    <dt>Código</dt><dd>${esc(a.code)}</dd><dt>Artículo</dt><dd>${esc(a.name)}</dd><dt>Precio</dt><dd>${money(a.price)}</dd>
    <dt>Stock disponible</dt><dd><span id="stock-a"></span> ${stockButton(a.code, "stock-a")}</dd></dl></div>
    <div class="actions"><button id="back">Volver a artículos</button></div>`);
  wireStockButtons();
  document.getElementById("back").onclick = () => go("#/almacen/articulos");
}

// ---------- after-sales ----------

const CLAIM_ACTIONS = [
  ["replace", "Sustitución", "Sustitución"],
  ["refund", "Reembolso", "Reembolso"],
  ["reject", "Rechazar (fuera de plazo)", "Rechazada"],
  ["escalate", "Escalar a un responsable", "Escalada"],
];
const REASONS = ["Producto defectuoso", "No corresponde con lo pedido", "Desistimiento"];

function claims() {
  const rows = state.claims.map((r) => {
    const o = find("sales_orders", "id", r.sales_order_id);
    return `<tr><td><a href="#/posventa/reclamaciones/${esc(r.id)}">${esc(r.id)}</a></td><td>${esc(customer(o.customer_id).name)}</td>
      <td>${esc(r.sales_order_id)}</td><td>${date(r.date)}</td><td>${esc(r.reason)}</td><td>${esc(r.resolution)}</td><td class="num">${money(r.amount)}</td></tr>`;
  });
  page("Reclamaciones", `<p>Para registrar una reclamación, abre el pedido del cliente desde <a href="#/ventas/pedidos">Pedidos de cliente</a>.</p>` +
    table("Reclamaciones", ["Reclamación", "Cliente", "Pedido", "Fecha", "Motivo", "Resolución", { label: "Importe", num: true }], rows, "No hay reclamaciones."));
}

function newClaim(orderId) {
  const o = find("sales_orders", "id", orderId);
  if (!o) return notFound();
  page(`Nueva reclamación · pedido ${o.id}`, `<div class="panel"><dl class="fields">
    <dt>Cliente</dt><dd>${esc(customer(o.customer_id).name)}</dd><dt>Fecha del pedido</dt><dd>${date(o.date)}</dd>
    <dt>Total del pedido</dt><dd>${money(total(o.lines))}</dd></dl></div>
    <form class="panel" id="cl-form" novalidate>
      ${radios("cl-article", "Artículo reclamado", o.lines.map((l) => ({ value: l.code, label: `${l.code} · ${article(l.code).name} (${l.quantity} uds.)` })), o.lines[0].code)}
      <label for="cl-qty">Cantidad reclamada</label><input id="cl-qty" class="short" value="${o.lines[0].quantity}" autocomplete="off"><div class="error" id="err-qty"></div>
      ${radios("cl-reason", "Motivo", REASONS.map((r) => ({ value: r, label: r })), REASONS[0])}
      <label>Stock del artículo</label><span id="stock-c"></span> <button type="button" id="cl-stock">Consultar stock</button>
      <div class="actions">${CLAIM_ACTIONS.map(([k, label]) => `<button type="button" data-action="${k}">${label}</button>`).join("")}</div>
    </form>`);
  const select = { get value() { return chosen("cl-article"); } };
  document.getElementById("cl-article").onchange = () => {
    document.getElementById("cl-qty").value = o.lines.find((l) => l.code === select.value).quantity;
    document.getElementById("stock-c").textContent = "";
  };
  const stock = document.getElementById("cl-stock");
  stock.onclick = () => {
    stock.disabled = true;
    document.getElementById("stock-c").textContent = "Consultando stock…";
    setTimeout(() => {
      document.getElementById("stock-c").textContent = `${article(select.value).stock} unidades`;
      stock.disabled = false;
    }, state.settings.stock_delay_ms);
  };
  for (const b of view.querySelectorAll("button[data-action]")) {
    b.onclick = () => {
      const line = o.lines.find((l) => l.code === select.value);
      const qty = Number(document.getElementById("cl-qty").value.trim());
      if (!setError("err-qty", Number.isInteger(qty) && qty > 0 && qty <= line.quantity ? "" : `Cantidad no válida (entre 1 y ${line.quantity}).`)) return;
      const [, , resolution] = CLAIM_ACTIONS.find(([k]) => k === b.dataset.action);
      const refund = resolution === "Reembolso" || resolution === "Escalada" ? Math.round(line.price * qty * 100) / 100 : 0;
      if (resolution === "Sustitución") article(line.code).stock -= qty;
      const claim = { id: nextId("claims", "RC-", 4), sales_order_id: o.id, date: state.work_date, code: line.code, quantity: qty,
        reason: chosen("cl-reason"), resolution, amount: refund };
      state.claims.push(claim);
      save();
      go(`#/posventa/reclamaciones/${claim.id}`, `Reclamación ${claim.id} guardada: ${resolution}.`);
    };
  }
}

function claimPage(id) {
  const r = find("claims", "id", id);
  if (!r) return notFound();
  const o = find("sales_orders", "id", r.sales_order_id);
  page(`Reclamación ${r.id}`, `<div class="panel"><dl class="fields">
    <dt>Cliente</dt><dd>${esc(customer(o.customer_id).name)}</dd>
    <dt>Pedido</dt><dd><a href="#/ventas/pedidos/${esc(o.id)}">${esc(o.id)}</a></dd>
    <dt>Fecha</dt><dd>${date(r.date)}</dd>
    ${r.code ? `<dt>Artículo</dt><dd>${esc(r.code)} · ${esc(article(r.code).name)} (${r.quantity} uds.)</dd>` : ""}
    <dt>Motivo</dt><dd>${esc(r.reason)}</dd><dt>Resolución</dt><dd>${esc(r.resolution)}</dd>
    <dt>Importe</dt><dd>${money(r.amount)}</dd></dl></div>
    <div class="actions"><button class="primary" id="reply">Responder al cliente</button><button id="back">Volver a reclamaciones</button></div>`);
  document.getElementById("reply").onclick = () => go(`#/correo/responder/claim/${r.id}`);
  document.getElementById("back").onclick = () => go("#/posventa/reclamaciones");
}

// ---------- email (replies are sent from the ERP, ADR-003) ----------

function replyContext(kind, id) {
  if (kind === "invoice") {
    const i = find("supplier_invoices", "id", id);
    return i && { to: supplier(i.supplier_id).email, back: `#/compras/facturas/${id}`,
      values: { number: i.number, purchase_order: i.purchase_order_id, amount: amountText(i.amount) } };
  }
  if (kind === "order") {
    const o = find("sales_orders", "id", id);
    return o && { to: customer(o.customer_id).email, back: `#/ventas/pedidos/${id}`, values: { order: o.id, amount: amountText(total(o.lines)) } };
  }
  if (kind === "claim") {
    const r = find("claims", "id", id);
    const o = r && find("sales_orders", "id", r.sales_order_id);
    return r && { to: customer(o.customer_id).email, back: `#/posventa/reclamaciones/${id}`, values: { order: o.id, amount: amountText(r.amount) } };
  }
  return null;
}

const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, k) => (k === "company" ? state.company.name : values[k] ?? ""));

function reply(kind, id) {
  const ctx = replyContext(kind, id);
  if (!ctx) return notFound();
  const templates = state.templates.filter((t) => t.context === kind);
  page("Responder por correo", `<form class="panel" id="mail-form" novalidate>
    <label for="mail-to">Para</label><input id="mail-to" value="${esc(ctx.to)}" readonly>
    ${radios("mail-template", "Plantilla", templates.map((t) => ({ value: t.id, label: t.name })))}
    <label for="mail-subject">Asunto</label><input id="mail-subject" style="width:720px" autocomplete="off">
    <label for="mail-body">Mensaje</label><textarea id="mail-body"></textarea><div class="error" id="err-mail"></div>
    <div class="actions"><button class="primary" type="button" id="send">Enviar</button><button type="button" id="cancel">Cancelar</button></div>
  </form>`);
  document.getElementById("mail-template").onchange = () => {
    const t = templates.find((x) => x.id === chosen("mail-template"));
    document.getElementById("mail-subject").value = t ? fill(t.subject, ctx.values) : "";
    document.getElementById("mail-body").value = t ? fill(t.body, ctx.values) : "";
  };
  document.getElementById("cancel").onclick = () => go(ctx.back);
  document.getElementById("send").onclick = () => {
    const subject = document.getElementById("mail-subject").value.trim();
    const body = document.getElementById("mail-body").value.trim();
    if (!setError("err-mail", subject && body ? "" : "Escribe el asunto y el mensaje (o elige una plantilla).")) return;
    state.sent_emails.push({ to: ctx.to, subject, body, date: state.work_date, ref: `${kind}/${id}` });
    save();
    go("#/correo/enviados", `Correo enviado a ${ctx.to}.`);
  };
}

function sentEmails() {
  const rows = state.sent_emails.map((m) => `<tr><td>${date(m.date)}</td><td>${esc(m.to)}</td><td>${esc(m.subject)}</td></tr>`);
  page("Correos enviados", table("Correos enviados", ["Fecha", "Para", "Asunto"], rows, "No se ha enviado ningún correo."));
}

// ---------- router ----------

function notFound() { page("No encontrado", `<p>La página no existe. <a href="#/">Volver al inicio</a></p>`); }

function route() {
  const [path, query = ""] = location.hash.replace(/^#/, "").split("?");
  const params = Object.fromEntries(new URLSearchParams(query));
  const p = path.split("/").filter(Boolean).map(decodeURIComponent);
  const key = p.slice(0, 2).join("/");
  if (!p.length) return home();
  switch (key) {
    case "compras/pedidos": return p[2] ? purchaseOrder(p[2]) : purchaseOrders(params.q || "");
    case "compras/facturas": return p[2] === "nueva" ? newInvoice(params) : p[2] ? invoice(p[2]) : invoices();
    case "ventas/clientes": return p[2] === "nuevo" ? newCustomer() : p[2] ? customerPage(p[2]) : customers(params.q || "");
    case "ventas/pedidos": return p[2] === "nuevo" ? newOrder(p[3]) : p[2] ? salesOrder(p[2]) : salesOrders(params.q || "");
    case "almacen/articulos": return p[2] ? articlePage(p[2]) : articles(params.q || "");
    case "posventa/reclamaciones": return p[2] === "nueva" ? newClaim(p[3]) : p[2] ? claimPage(p[2]) : claims();
    case "correo/responder": return reply(p[2], p[3]);
    case "correo/enviados": return sentEmails();
    default: return notFound();
  }
}

if (!SEED) {
  document.title = "Mini-ERP · sin datos";
  view.innerHTML = "<h1>Faltan los datos del caso</h1><p>No se ha encontrado <code>datos.js</code> junto a esta página. Genéralo con <code>snap2bpmn.bench.cases</code>.</p>";
} else {
  state = loadState();
  document.getElementById("company").textContent = state.company.name;
  document.getElementById("workdate").textContent = `Fecha de trabajo: ${date(state.work_date)}`;
  window.addEventListener("hashchange", route);
  // Links follow the same delay as buttons
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a) return;
    e.preventDefault();
    go(a.getAttribute("href"));
  });
  route();
}
