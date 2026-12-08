"""Execução e cobertura dos pontos negociados por loja."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artefatos.rotina import executar, moeda, registros, texto, valor


def analisar(dados, pasta):
    """Confira os pontos planejados, as evidências e as verbas por entrega."""
    linhas = []
    validados = 0
    corte = date.fromisoformat(texto(dados, "corte"))
    pontos = registros(dados["pontos"], "id")
    for p in pontos:
        prazo = date.fromisoformat(texto(p, "prazo"))
        evidencia = str(p.get("evidencia") or "").strip()
        conferida = bool(evidencia) and p.get("aceite") is True
        validados += int(conferida)
        estado = "Validado" if conferida else "Aguardando conferência" if evidencia else "Aguardando evidência"
        if not conferida and prazo < corte:
            estado += " · vencido"
        linhas.append([texto(p, "acordo"), texto(p, "loja"), texto(p, "posicao"), texto(p, "responsavel"),
                       prazo.strftime("%d/%m/%Y"), evidencia or "s/d", estado, moeda(valor(p, "verba_ponto"))])
    return dict(titulo="Execução de trade nas lojas", leitura=f"{validados} de {len(pontos)} pontos planejados têm evidência aceita. A verba por ponto é o valor pactuado.",
                colunas=["Acordo", "Loja", "Posição", "Responsável", "Prazo", "Evidência", "Situação", "Verba pactuada"], linhas=linhas)


if __name__ == "__main__":
    executar(analisar, "trade-marketing")
