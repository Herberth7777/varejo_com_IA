from collections import defaultdict
from executar import fmt, lista, numero, percentual, rs, tabela, texto, unicos

TITULO = "Gerenciamento por categoria"


def analisar(d):
    itens=lista(d,"itens")
    unicos(itens,"loja","sku")
    grupos=defaultdict(list)
    vendas_sku=defaultdict(lambda: defaultdict(float))
    for i in itens:
        venda=numero(i,"venda",0)
        cmv=numero(i,"cmv",0)
        estoque=numero(i,"estoque_medio_custo",0) if i.get("estoque_medio_custo") is not None else None
        categoria=texto(i,"categoria")
        vendas_sku[categoria][i["sku"]]+=venda
        grupos[categoria].append((venda,venda-cmv,estoque))
    total=sum(v for itens in grupos.values() for v,_,_ in itens)
    linhas=[]
    for categoria,itens in grupos.items():
        venda=sum(v for v,_,_ in itens)
        margem=sum(m for _,m,_ in itens)
        est=sum(e for _,_,e in itens) if all(e is not None for _,_,e in itens) else None
        linhas.append((venda,[categoria,rs(venda),percentual(venda,total),rs(margem),percentual(margem,venda),
                              rs(est),fmt(margem/est if est else None),percentual(max(vendas_sku[categoria].values()),venda)]))
    return [tabela("Desempenho do sortimento no recorte",["Categoria","Venda","Participação","Margem bruta","Margem %","Estoque médio a custo","GMROI no período","Participação do SKU líder"],
                   [r for _,r in sorted(linhas,key=lambda x:-x[0])])]
