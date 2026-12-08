"""Conferência documental local de compras com NF-e modelo 55."""
import hashlib
import re
import sys
from pathlib import Path
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artefatos.rotina import executar, moeda, registros, texto, valor

NS = "{http://www.portalfiscal.inf.br/nfe}"


def conferir_xml(arquivo, chave, empresa, total, hash_validado):
    try:
        conteudo = arquivo.read_bytes()
        raiz = ET.fromstring(conteudo)
        inf = raiz.find(f"{NS}NFe/{NS}infNFe")
        prot = raiz.find(f"{NS}protNFe/{NS}infProt")
        if raiz.tag != NS + "nfeProc" or inf is None or prot is None:
            return "XML sem NF-e processada e protocolo"
        def campo(no, caminho):
            return no.findtext("/".join(NS + k for k in caminho.split("/")))
        if inf.get("Id") != "NFe" + chave or campo(prot, "chNFe") != chave:
            return "Chave divergente no XML ou protocolo"
        if campo(inf, "ide/mod") != "55" or campo(inf, "dest/CNPJ") != empresa:
            return "Conferir modelo e destinatário"
        if campo(inf, "ide/tpAmb") != "1" or campo(prot, "tpAmb") != "1":
            return "Documento fora do ambiente de produção"
        if campo(prot, "cStat") not in ("100", "150") or not campo(prot, "nProt"):
            return "Conferir autorização no protocolo"
        if valor({"total": campo(inf, "total/ICMSTot/vNF")}, "total") != total:
            return "Total divergente do XML"
        assinatura = raiz.find(f"{NS}NFe/{{http://www.w3.org/2000/09/xmldsig#}}Signature")
        if assinatura is None:
            return "XML sem assinatura"
        if hash_validado != hashlib.sha256(conteudo).hexdigest():
            return "Vincular o laudo técnico à versão do XML pelo SHA-256"
    except (OSError, ET.ParseError, ValueError):
        return "XML ausente, ilegível ou com total inválido"
    return ""


def conferir(dados, pasta):
    empresa = texto(dados, "estabelecimento")
    resultado = []
    for r in registros(dados["notas"], "chave"):
        chave = texto(r, "chave")
        if not re.fullmatch("[0-9]{44}", chave):
            raise ValueError("Preserve os 44 dígitos da chave como texto.")
        total = valor(r, "total") if r.get("total") is not None else None
        motivos = []
        if total is None or not r.get("xml"):
            motivos.append("Localizar XML e total da nota")
        else:
            arquivo = (pasta / texto(r, "xml")).resolve()
            if not arquivo.is_relative_to(pasta.resolve()):
                raise ValueError("Mantenha o XML na pasta privada da posição.")
            motivo = conferir_xml(arquivo, chave, empresa, total, r.get("sha256_validado"))
            if motivo:
                motivos.append(motivo)
        if (r.get("situacao") != "autorizada" or not r.get("evidencia_eventos")
                or r.get("corte_eventos") != dados["corte"]):
            motivos.append("Revisar situação e eventos no corte")
        if r.get("validacao_tecnica") != "conferida" or not r.get("evidencia_tecnica"):
            motivos.append("Obter evidência de validação do esquema e da assinatura")
        if r.get("total_erp") is None:
            motivos.append("Localizar escrituração no ERP")
        elif total != valor(r, "total_erp"):
            motivos.append("Conciliar valor escriturado")
        resultado.append((r, motivos))
    return resultado


def analisar(dados, pasta):
    """Confronte XML, posição de eventos e registro no ERP."""
    linhas = []
    for r, motivos in conferir(dados, pasta):
        linhas.append([r["chave"], moeda(valor(r, "total")) if r.get("total") is not None else "s/d",
                       str(r.get("situacao") or "s/d"), "; ".join(motivos) or "Conferida no corte",
                       str(r.get("evidencia_eventos") or "s/d"), str(r.get("evidencia_tecnica") or "s/d")])
    return dict(titulo="Conferência de notas de compra", leitura="Confira as pendências antes de levar a compra à contabilidade.",
                colunas=["Chave", "Total", "Situação informada", "Conferência", "Fonte dos eventos", "Fonte técnica"], linhas=linhas)


if __name__ == "__main__":
    executar(analisar, "fiscal")
