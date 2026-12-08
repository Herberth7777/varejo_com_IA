from collections import defaultdict
from executar import lista, numero, percentual, rs, tabela, texto, unicos

TITULO = "Análise de dados"


def analisar(d):
    itens = lista(d,"itens")
    unicos(itens,"loja","sku")
    totais = defaultdict(float)
    linhas = []
    for i in itens:
        loja, sku = texto(i,"loja"), texto(i,"sku")
        texto(i,"unidade")
        v0,v1,q0,q1 = [numero(i,k,0) for k in ("venda_base","venda_atual","qtd_base","qtd_atual")]
        if (q0==0 and v0!=0) or (q1==0 and v1!=0):
            raise ValueError(f"{sku}: há venda sem quantidade; reconcilie ajustes antes de decompor.")
        preco=volume=sortimento=0
        if q0 and q1:
            volume=(q1-q0)*v0/q0
            preco=q1*(v1/q1-v0/q0)
        else:
            sortimento=v1-v0
        delta=v1-v0
        for k,v in {"base":v0,"atual":v1,"preco":preco,"volume":volume,"sortimento":sortimento}.items():
            totais[k]+=v
        linhas.append((abs(delta),[loja,sku,rs(delta),rs(preco),rs(volume),rs(sortimento)]))
    t=totais
    delta=t["atual"]-t["base"]
    return [tabela("Ponte de receita",["Base","Atual","Variação","Variação relativa","Preço","Volume","Itens vendidos em um só período"],
                   [[rs(t["base"]),rs(t["atual"]),rs(delta),percentual(delta,t["base"]),rs(t["preco"]),rs(t["volume"]),rs(t["sortimento"])]]),
            tabela("Maiores mudanças em reais",["Loja","SKU","Variação","Preço médio","Volume","Um só período"],
                   [r for _,r in sorted(linhas,key=lambda x:-x[0])])]
