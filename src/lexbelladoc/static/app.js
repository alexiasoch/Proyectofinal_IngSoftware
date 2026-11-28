// Indicador de progreso mientras la IA genera (RNF003) y confirmaciones.
document.addEventListener("submit", function (evento) {
  const formulario = evento.target;
  const mensaje = formulario.dataset.confirm;
  if (mensaje && !window.confirm(mensaje)) { evento.preventDefault(); return; }
  const boton = evento.submitter;
  const generando = formulario.dataset.generating !== undefined ||
    (boton && boton.dataset.generating !== undefined);
  if (generando) {
    document.getElementById("cubierta").classList.add("visible");
    // Se desactivan después del envío para que el valor del botón pulsado sí se mande.
    setTimeout(function () {
      formulario.querySelectorAll("button").forEach(function (b) { b.disabled = true; });
    }, 0);
  }
});
