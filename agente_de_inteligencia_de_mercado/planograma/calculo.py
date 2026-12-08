import math
from executar import fmt, inteiro, lista, numero, positivo, tabela, texto, unicos

TITULO = "Planograma"


def analisar(d):
    prateleiras=lista(d,"prateleiras")
    itens=lista(d,"itens")
    unicos(prateleiras,"id")
    unicos(itens,"prateleira","sku")
    capacidades={texto(p,"id"):p for p in prateleiras}
    if any(texto(i,"prateleira") not in capacidades for i in itens):
        raise ValueError("SKU atribuído a uma prateleira inexistente.")
    linhas=[]
    resumo=[]
    for pid,p in capacidades.items():
        largura,altura,profundidade=[inteiro(p,k) for k in ("largura_mm","altura_mm","profundidade_mm")]
        livres=largura
        blocos=[]
        for i in (i for i in itens if i["prateleira"]==pid):
            sku=texto(i,"sku")
            w,h,z=[inteiro(i,k) for k in ("largura_mm","altura_mm","profundidade_mm")]
            faces=inteiro(i,"min_frentes")
            limite=inteiro(i,"max_frentes")
            alvo=math.ceil(numero(i,"unidades_dia",0)*positivo(i,"dias_entre_reposicoes"))
            if h>altura or z>profundidade or faces>limite:
                raise ValueError(f"{pid}/{sku}: dimensões ou limites incompatíveis.")
            livres-=faces*w
            blocos.append({"sku":sku,"w":w,"faces":faces,"limite":limite,"fundo":profundidade//z,"alvo":alvo})
        if livres<0:
            raise ValueError(f"{pid}: mínimos excedem a largura em {-livres} mm. Revise o móvel ou o mix.")
        while True:
            opcoes=[b for b in blocos if b["faces"]<b["limite"] and b["w"]<=livres and b["faces"]*b["fundo"]<b["alvo"]]
            if not opcoes:
                break
            def ganho(b):
                deficit=b["alvo"]-b["faces"]*b["fundo"]
                return min(b["fundo"],deficit)/b["w"]
            b=max(opcoes,key=ganho)
            b["faces"]+=1
            livres-=b["w"]
        x=0
        for b in blocos:
            fim=x+b["w"]*b["faces"]
            cap=b["fundo"]*b["faces"]
            linhas.append([pid,b["sku"],x,fim,b["faces"],cap,b["alvo"],max(0,b["alvo"]-cap)])
            x=fim
        resumo.append([pid,largura,x,livres,fmt(100*x/largura,1)+"%"])
    return [tabela("Ocupação física",["Prateleira","Largura mm","Ocupada mm","Livre mm","Ocupação"],resumo),
            tabela("Sequência da esquerda para a direita",["Prateleira","SKU","Início mm","Fim mm","Frentes","Capacidade un.","Demanda até repor","Déficit un."],linhas)]
