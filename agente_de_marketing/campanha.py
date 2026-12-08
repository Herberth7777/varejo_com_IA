"""Mapa de ofertas e pendências de uma campanha."""
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artefatos.rotina import executar, moeda, registros, texto, valor


def condicao(oferta):
    mecanica = oferta.get("mecanica", "direta")
    if mecanica == "direta":
        return "Preço direto"
    if mecanica == "clube":
        return "Preço para cliente identificado no clube"
    if mecanica == "leve_pague":
        levar, pagar = oferta.get("levar"), oferta.get("pagar")
        if type(levar) is not int or type(pagar) is not int or not 0 < pagar < levar:
            raise ValueError("Informe quantas unidades levar e quantas pagar.")
        return f"Leve {levar} e pague {pagar}"
    if mecanica == "progressiva":
        condicoes = []
        anterior = 1
        for faixa in oferta["faixas"]:
            qtd = faixa["a_partir"]
            if type(qtd) is not int or qtd <= anterior:
                raise ValueError("Ordene as faixas por quantidade crescente.")
            condicoes.append(f"A partir de {qtd} un.: {moeda(valor(faixa, 'preco'))}/un.")
            anterior = qtd
        if condicoes:
            return " · ".join(condicoes)
    raise ValueError("Confira a mecânica e as condições da oferta.")


def analisar(dados, pasta):
    """Prepare a conferência da lâmina por oferta e loja."""
    inicio, fim = (date.fromisoformat(texto(dados, k)) for k in ("inicio", "fim"))
    if fim < inicio:
        raise ValueError("Confira a vigência da campanha.")
    linhas = []
    for r in registros(dados["ofertas"], "id"):
        pendentes = []
        for chave, acao in (("preco_conferido", "Conferir preço no PDV"), ("imagem_liberada", "Validar imagem"),
                            ("arte_aprovada", "Conferir prova diagramada")):
            if r.get(chave) is not True:
                pendentes.append(acao)
        linhas.append([texto(r, "loja"), texto(r, "sku"), texto(r, "produto"), moeda(valor(r, "preco")),
                       texto(r, "unidade"), condicao(r), texto(r, "canal"), texto(r, "responsavel"),
                       "; ".join(pendentes) or "Pronta para execução"])
    return dict(titulo=texto(dados, "campanha"), leitura=f"Vigência de {inicio:%d/%m} a {fim:%d/%m/%Y}. Confira a prova das ofertas por loja antes da distribuição.",
                colunas=["Loja", "SKU", "Oferta", "Preço", "Unidade", "Condição", "Canal", "Responsável", "Próxima ação"], linhas=linhas)


if __name__ == "__main__":
    executar(analisar, "marketing")
