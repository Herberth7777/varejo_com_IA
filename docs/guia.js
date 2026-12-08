"use strict";

const busca = document.querySelector("#busca");
const filtros = Array.from(document.querySelectorAll("#filtros button"));
const areas = Array.from(document.querySelectorAll(".area"));
const normalizar = (texto) => texto.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
let grupo = "Todas";

function filtrar() {
  const termos = normalizar(busca.value.trim()).split(/\s+/);
  let exibidos = 0;
  for (const area of areas) {
    // Inclui as especialidades dentro dos detalhes recolhidos.
    const conteudo = normalizar(area.textContent);
    area.hidden = (grupo !== "Todas" && area.dataset.grupo !== grupo)
      || termos.some((termo) => !conteudo.includes(termo));
    if (!area.hidden) exibidos++;
  }
  document.querySelector("#resultado").textContent = exibidos === 1
    ? "1 área encontrada" : exibidos + " áreas encontradas";
  document.querySelector("#vazio").hidden = exibidos > 0;
}

for (const filtro of filtros) {
  filtro.addEventListener("click", () => {
    grupo = filtro.textContent;
    for (const outro of filtros) outro.setAttribute("aria-pressed", String(outro === filtro));
    filtrar();
  });
}
busca.addEventListener("input", filtrar);
for (const id of ["filtros", "busca-label", "resultado"]) document.getElementById(id).hidden = false;
filtrar();

for (const area of areas) {
  const botao = area.querySelector(".copiar");
  botao.hidden = false;
  botao.addEventListener("click", async () => {
    const pedido = area.querySelector(".pedido");
    const instrucao = "Leia as instruções em " + area.querySelector(".especialista").href;
    try {
      await navigator.clipboard.writeText(instrucao + "\n\n" + pedido.textContent);
      botao.textContent = "Copiado ✓";
      document.getElementById("aviso").textContent = "Pedido e link do especialista copiados.";
      setTimeout(() => { botao.textContent = "Copiar pedido"; }, 2000);
    } catch {
      const intervalo = document.createRange();
      intervalo.selectNodeContents(pedido);
      const selecao = window.getSelection();
      selecao.removeAllRanges();
      selecao.addRange(intervalo);
      document.getElementById("resultado").textContent = "Pedido selecionado. Use a opção Copiar do seu dispositivo.";
    }
  });
}
