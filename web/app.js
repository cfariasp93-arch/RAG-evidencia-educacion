// Front-end mínimo: envía la pregunta a la API y muestra respuesta, fuentes y fragmentos.
// nginx reenvía /api/... al contenedor de la API (ver nginx.conf).
const API = "/api";

const formulario = document.getElementById("formulario");
const pregunta = document.getElementById("pregunta");
const boton = document.getElementById("boton");
const contador = document.getElementById("contador");
const resultado = document.getElementById("resultado");
const error = document.getElementById("error");

pregunta.addEventListener("input", () => {
  contador.textContent = `${pregunta.value.length} / 150`;
});

// Enter envía; Shift+Enter hace salto de línea.
pregunta.addEventListener("keydown", (evento) => {
  if (evento.key === "Enter" && !evento.shiftKey) {
    evento.preventDefault();
    formulario.requestSubmit();
  }
});

formulario.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  const texto = pregunta.value.trim();
  if (texto.length < 3) return mostrarError("Escribe una pregunta de al menos 3 caracteres.");

  boton.disabled = true;
  boton.textContent = "Buscando…";
  error.hidden = true;
  resultado.hidden = true;

  try {
    const respuesta = await fetch(`${API}/consulta`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta: texto }),
    });
    const datos = await respuesta.json().catch(() => ({}));
    if (!respuesta.ok) {
      const detalle = (datos.campos || []).map((c) => `${c.campo}: ${c.problema}`).join("; ");
      mostrarError(`${datos.mensaje || "El servicio no pudo responder."}${detalle ? " (" + detalle + ")" : ""}`);
      return;
    }
    mostrarResultado(datos);
  } catch (e) {
    mostrarError("No se pudo conectar con la API. ¿Está levantada?");
  } finally {
    boton.disabled = false;
    boton.textContent = "Preguntar";
  }
});

function mostrarResultado(datos) {
  document.getElementById("respuesta").textContent = datos.respuesta;

  const fuentes = document.getElementById("fuentes");
  fuentes.replaceChildren(...(datos.fuentes || []).map((f) => elemento("li", f)));
  document.getElementById("bloque-fuentes").hidden = !(datos.fuentes || []).length;

  const citas = document.getElementById("citas");
  citas.replaceChildren(
    ...(datos.citas || []).map((c) => {
      const li = document.createElement("li");
      li.value = c.numero;
      li.append(elemento("span", c.fuente, "origen"));
      if (c.id) li.append(elemento("span", `ID: ${c.id}`, "origen id-chunk"));
      li.append(document.createTextNode(c.fragmento));
      return li;
    })
  );
  document.getElementById("bloque-citas").hidden = !(datos.citas || []).length;

  const m = datos.metricas || {};
  const partes = [];
  if (m.tiempo_total_ms != null) partes.push(`${(m.tiempo_total_ms / 1000).toFixed(1)} s`);
  if (m.tokens) partes.push(`${m.tokens.total} tokens`);
  if (m.costo_estimado_usd != null) partes.push(`USD ${m.costo_estimado_usd}`);
  document.getElementById("metricas").textContent = partes.join(" · ");

  resultado.hidden = false;
}

function mostrarError(mensaje) {
  error.textContent = mensaje;
  error.hidden = false;
}

function elemento(etiqueta, texto, clase) {
  const nodo = document.createElement(etiqueta);
  nodo.textContent = texto; // textContent: nunca se interpreta como HTML
  if (clase) nodo.className = clase;
  return nodo;
}

// Estado del servicio al abrir la página.
fetch(`${API}/salud`)
  .then((r) => r.json())
  .then((s) => {
    document.getElementById("estado").textContent = `Servicio activo · modelo ${s.modelo_chat}`;
  })
  .catch(() => {
    document.getElementById("estado").textContent = "La API no responde.";
  });
