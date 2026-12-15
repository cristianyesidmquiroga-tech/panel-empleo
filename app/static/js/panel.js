const $ = (selector, raiz = document) => raiz.querySelector(selector);
const NOMBRE_CANAL = { correo: "Correo", portal: "Portal", linkedin: "LinkedIn", otro: "Otro" };
const hoy = () => new Date().toLocaleDateString("en-CA");
const filtro = { estado: "", q: "" };
let actual = null;

async function api(ruta, opciones = {}) {
  const respuesta = await fetch(`/api${ruta}`, {
    ...opciones,
    headers: { "Content-Type": "application/json" },
    body: opciones.body && JSON.stringify(opciones.body),
  });
  const datos = await respuesta.json();
  if (!respuesta.ok) throw Object.assign(new Error(datos.error || "No se pudo guardar"), { datos });
  return datos;
}

const formatoPesos = new Intl.NumberFormat("es-CO", { style: "currency", currency: "COP", maximumFractionDigits: 0 });
const pesos = (n) => formatoPesos.format(n);

function pintarQueda(celda, p) {
  celda.className = "";
  if (p.le_queda !== null) {
    celda.textContent = p.le_queda >= 0 ? pesos(p.le_queda) : `Faltan ${pesos(-p.le_queda)}`;
    celda.classList.add(p.le_queda >= 0 ? "alcanza" : "no-alcanza");
  } else {
    celda.textContent = p.salario !== null && p.ciudad ? `Falta el costo de ${p.ciudad}` : "—";
    celda.classList.add("sin-dato");
  }
}

function fecha(iso) {
  if (!iso) return "—";
  const [a, m, d] = iso.slice(0, 10).split("-").map(Number);
  return new Date(a, m - 1, d).toLocaleDateString("es-CO", { day: "numeric", month: "short", year: "numeric" });
}

function enlaceSeguro(destino) {
  if (!destino) return null;
  const primero = destino.split(",")[0].trim();
  if (/^[^\s@]+@[^\s@]+$/.test(primero)) return `mailto:${primero}`;
  try {
    const url = new URL(primero);
    return ["http:", "https:"].includes(url.protocol) ? url.href : null;
  } catch {
    return null;
  }
}

async function cargarResumen() {
  const datos = await api("/resumen");
  $('[data-cuenta="total"]').textContent = datos.total;
  for (const [estado, n] of Object.entries(datos.por_estado)) $(`[data-cuenta="${estado}"]`).textContent = n;
  const n = datos.seguimientos_hoy;
  $("#aviso-seguimiento").textContent = n
    ? `Tienes ${n} ${n === 1 ? "empresa" : "empresas"} para escribir de nuevo hoy.`
    : "No tienes seguimientos pendientes para hoy.";
}

async function cargarLista() {
  const parametros = new URLSearchParams(Object.entries(filtro).filter(([, v]) => v));
  const lista = await api(`/postulaciones?${parametros}`);
  const plantilla = $("#plantilla-fila");
  const filas = lista.map((p) => {
    const fila = plantilla.content.cloneNode(true);
    const boton = $(".enlace-fila", fila);
    boton.textContent = p.empresa;
    $("tr", fila).addEventListener("click", () => abrirDetalle(p.id));
    $(".cargo", fila).textContent = p.cargo || "";
    $(".destino", fila).textContent = p.destino || "";
    const etiqueta = $(".etiqueta", fila);
    etiqueta.textContent = p.estado;
    etiqueta.dataset.estado = p.estado;
    const salario = $('[data-campo="salario"]', fila);
    salario.textContent = p.salario !== null ? pesos(p.salario) : "—";
    salario.classList.toggle("sin-dato", p.salario === null);
    pintarQueda($('[data-campo="le_queda"]', fila), p);
    $('[data-campo="canal"]', fila).textContent = NOMBRE_CANAL[p.canal];
    $('[data-campo="fecha_envio"]', fila).textContent = fecha(p.fecha_envio);
    const seguimiento = $('[data-campo="proximo_seguimiento"]', fila);
    seguimiento.textContent = fecha(p.proximo_seguimiento);
    seguimiento.classList.toggle("vencido", Boolean(p.proximo_seguimiento && p.proximo_seguimiento <= hoy()));
    return fila;
  });
  $("#filas").replaceChildren(...filas);
  $("#vacio").hidden = lista.length > 0;
}

function pintarDetalle(p) {
  actual = p;
  $("#detalle-titulo").textContent = p.empresa;
  $("#detalle-sub").textContent = [p.cargo, p.ciudad, NOMBRE_CANAL[p.canal], p.pais,
    p.fecha_envio && `enviada el ${fecha(p.fecha_envio)}`]
    .filter(Boolean).join(" · ");
  const destino = $("#detalle-destino");
  const href = enlaceSeguro(p.destino);
  if (href) {
    const a = Object.assign(document.createElement("a"), { href, textContent: p.destino, rel: "noopener noreferrer" });
    if (href.startsWith("http")) a.target = "_blank";
    destino.replaceChildren(a);
  } else {
    destino.textContent = p.destino || "";
  }
  const form = $("#form-editar");
  form.estado.value = p.estado;
  form.proximo_seguimiento.value = p.proximo_seguimiento || "";
  form.notas.value = p.notas || "";
  form.cargo.value = p.cargo || "";
  form.enlace_oferta.value = p.enlace_oferta || "";
  form.salario.value = p.salario ?? "";
  form.ciudad.value = p.ciudad || "";
  $("#mensaje-editar").textContent = "";
  $("#detalle-eventos").replaceChildren(...p.eventos.map((e) => {
    const li = document.createElement("li");
    const meta = Object.assign(document.createElement("small"), { textContent: `${fecha(e.fecha)} · ${e.tipo}` });
    li.append(meta, e.detalle);
    return li;
  }));
  const datos = [["Oferta", p.enlace_oferta], ["A qué se dedica", p.empresa_info.dedica], ["Portal de empleo", p.empresa_info.portal],
    ["Nota", p.empresa_info.notas],
    ...p.contactos.map((c) => ["Contacto", [c.nombre, c.cargo].filter(Boolean).join(", "), c.perfil])];
  const dl = $("#detalle-empresa");
  dl.replaceChildren(...datos.filter(([, v]) => v).flatMap(([nombre, valor, perfil]) => {
    const dd = document.createElement("dd");
    const href = enlaceSeguro(perfil || (["Portal de empleo", "Oferta"].includes(nombre) ? valor : null));
    if (href) {
      dd.append(Object.assign(document.createElement("a"), {
        href, textContent: valor, target: "_blank", rel: "noopener noreferrer",
      }));
    } else {
      dd.textContent = valor;
    }
    return [Object.assign(document.createElement("dt"), { textContent: nombre }), dd];
  }));
  $("#seccion-empresa").hidden = !dl.children.length;
}

async function abrirDetalle(id) {
  pintarDetalle(await api(`/postulaciones/${id}`));
  $("#detalle").showModal();
}

async function enviar(evento, accion, mensaje) {
  evento.preventDefault();
  const form = evento.currentTarget;
  const boton = $("button:not([type=button])", form);
  boton.disabled = true;
  mensaje.classList.remove("error");
  try {
    await accion(Object.fromEntries(new FormData(form)));
    await Promise.all([cargarLista(), cargarResumen()]);
    return true;
  } catch (error) {
    mensaje.textContent = error.message;
    mensaje.classList.add("error");
    return false;
  } finally {
    boton.disabled = false;
  }
}

$("#form-editar").addEventListener("submit", async (e) => {
  const mensaje = $("#mensaje-editar");
  const ok = await enviar(e, async (datos) => pintarDetalle(
    await api(`/postulaciones/${actual.id}`, { method: "PATCH", body: datos })), mensaje);
  if (ok) mensaje.textContent = "Guardado";
});

$("#form-evento").addEventListener("submit", async (e) => {
  const form = e.currentTarget;
  const ok = await enviar(e, async (datos) => pintarDetalle(
    await api(`/postulaciones/${actual.id}/eventos`, { method: "POST", body: datos })), $("#mensaje-editar"));
  if (ok) form.detalle.value = "";
});

const MOTIVO = {
  misma_oferta: "misma oferta",
  mismo_correo: "mismo correo",
  misma_empresa: "misma empresa",
};

function mostrarRepetidas(error) {
  const coincidencias = error.datos?.coincidencias;
  if (!coincidencias) return false;
  $("#aviso-titulo").textContent = error.message;
  $("#aviso-lista").replaceChildren(...coincidencias.map((c) => {
    const li = document.createElement("li");
    const cuando = c.fecha_envio ? ` el ${fecha(c.fecha_envio)}` : "";
    li.textContent = `${c.empresa}${c.cargo ? ` · ${c.cargo}` : ""}: ${c.estado}${cuando} (${MOTIVO[c.motivo]})`;
    return li;
  }));
  $("#crear-igual").hidden = coincidencias[0].motivo === "misma_oferta";
  $("#aviso-repetida").hidden = false;
  return true;
}

async function crearNueva(forzar) {
  const form = $("#form-nueva");
  const mensaje = $("#mensaje-nueva");
  const datos = { ...Object.fromEntries(new FormData(form)), forzar };
  mensaje.textContent = "";
  mensaje.classList.remove("error");
  try {
    await api("/postulaciones", { method: "POST", body: datos });
    form.reset();
    $("#aviso-repetida").hidden = true;
    $("#nueva").close();
    await Promise.all([cargarLista(), cargarResumen()]);
  } catch (error) {
    if (!mostrarRepetidas(error)) {
      mensaje.textContent = error.message;
      mensaje.classList.add("error");
    }
  }
}

$("#form-nueva").addEventListener("submit", (e) => {
  e.preventDefault();
  crearNueva(false);
});
$("#crear-igual").addEventListener("click", () => crearNueva(true));
$("#form-nueva").addEventListener("input", () => { $("#aviso-repetida").hidden = true; });

$("#abrir-nueva").addEventListener("click", () => {
  $("#mensaje-nueva").textContent = "";
  $("#aviso-repetida").hidden = true;
  $("#nueva").showModal();
});

async function cargarCiudades() {
  const ciudades = await api("/ciudades");
  $("#lista-ciudades").replaceChildren(...ciudades.map((c) => Object.assign(document.createElement("option"), { value: c.nombre })));
  $("#lista-costos").replaceChildren(...ciudades.map((c) => {
    const li = document.createElement("li");
    const costo = c.costo_mensual !== null ? `${pesos(c.costo_mensual)} al mes` : "sin costo";
    li.append(Object.assign(document.createElement("span"), { textContent: c.nombre }),
      Object.assign(document.createElement("span"), { textContent: costo }));
    return li;
  }));
}

$("#abrir-ciudades").addEventListener("click", () => {
  $("#mensaje-ciudad").textContent = "";
  $("#ciudades").showModal();
});

$("#form-ciudad").addEventListener("submit", async (e) => {
  const form = e.currentTarget;
  const mensaje = $("#mensaje-ciudad");
  const ok = await enviar(e, async (datos) => {
    await api("/ciudades", { method: "PUT", body: datos });
    await cargarCiudades();
  }, mensaje);
  if (ok) {
    mensaje.textContent = `Guardado: ${form.nombre.value}`;
    form.reset();
  }
});

for (const dialogo of document.querySelectorAll("dialog")) {
  $("[data-cerrar]", dialogo).addEventListener("click", () => dialogo.close());
  if (!("closedBy" in HTMLDialogElement.prototype)) cerrarAlTocarFuera(dialogo);
}

function cerrarAlTocarFuera(dialogo) {
  const fuera = (e) => {
    const r = dialogo.getBoundingClientRect();
    return e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom;
  };
  let empezoFuera = false;
  dialogo.addEventListener("pointerdown", (e) => { empezoFuera = fuera(e); });
  dialogo.addEventListener("pointerup", (e) => { if (empezoFuera && fuera(e)) dialogo.close(); });
}

for (const chip of document.querySelectorAll(".chip")) {
  chip.addEventListener("click", () => {
    for (const otro of document.querySelectorAll(".chip")) otro.setAttribute("aria-pressed", String(otro === chip));
    filtro.estado = chip.dataset.estado;
    cargarLista();
  });
}

let espera;
$("#buscar").addEventListener("input", (e) => {
  clearTimeout(espera);
  espera = setTimeout(() => {
    filtro.q = e.target.value.trim();
    cargarLista();
  }, 200);
});

cargarResumen();
cargarLista();
cargarCiudades();
