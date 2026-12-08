"""Conciliação do diário, das parcelas de fornecedores e da posição fiscal."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agente_fiscal.conferir import conferir
from artefatos.rotina import executar, moeda, registros, texto, valor


def analisar(dados, pasta):
    """Concilie as compras a prazo pela chave e pelo estabelecimento no corte informado."""
    linhas = []
    contas = {r["codigo"]: texto(r, "grupo") for r in registros(dados["plano"], "codigo")}
    for nota, fiscal in conferir(dados, pasta):
        pendencias = list(fiscal)
        debitos = creditos = fornecedores = parcelas = 0
        partidas = registros(nota["partidas"], "linha")
        for p in partidas:
            dc = texto(p, "lado")
            conta = texto(p, "conta")
            if conta not in contas or dc not in ("D", "C"):
                raise ValueError("Confira a conta no plano local e o lado D ou C.")
            montante = valor(p, "valor")
            if dc == "D":
                debitos += montante
            else:
                creditos += montante
            if contas[conta] == "fornecedores":
                fornecedores += montante if dc == "C" else -montante
        if nota.get("total") is not None:
            if debitos != valor(nota, "total"):
                pendencias.append("Explicar diferença entre valor do documento e débitos da compra")
        if not partidas or debitos != creditos or debitos == 0:
            pendencias.append("Revisar partidas do diário")
        titulos = registros(nota["parcelas"], "id")
        for t in titulos:
            date.fromisoformat(texto(t, "vencimento"))
            parcelas += valor(t, "principal")
        if not titulos or fornecedores != parcelas:
            pendencias.append("Conciliar fornecedor no razão com o principal das parcelas")
        if nota.get("liquido_fornecedor") is None or parcelas != valor(nota, "liquido_fornecedor"):
            pendencias.append("Conferir líquido pactuado e composição do título")
        linhas.append([nota["chave"], moeda(debitos), moeda(creditos), moeda(fornecedores), moeda(parcelas), moeda(parcelas - fornecedores),
                       "; ".join(pendencias) or "Conciliada para revisão contábil"])
    return dict(titulo="Compras a prazo · conferência contábil", leitura="Cada linha acompanha uma compra no reconhecimento inicial. Use a chave para devolver pendências ao Fiscal.",
                colunas=["Chave", "Débitos", "Créditos", "Fornecedores no razão", "Principal dos títulos", "Parcelas menos razão", "Resultado"], linhas=linhas)


if __name__ == "__main__":
    executar(analisar, "financeiro")
