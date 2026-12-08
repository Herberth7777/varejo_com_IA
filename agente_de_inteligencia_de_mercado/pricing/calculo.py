import math
from datetime import date
from decimal import Decimal, ROUND_CEILING
from statistics import median
from executar import fmt, inteiro, lista, numero, positivo, percentual, rs, tabela, texto, unicos

TITULO = "Pricing"


def referencia(i, corte, janela):
    """Uma cotação por concorrente no mesmo mercado e sob a mesma condição."""
    recentes={}
    for c in i.get("cotacoes",[]):
        data=date.fromisoformat(texto(c,"data"))
        if not 0 <= (corte-data).days <= janela:
            continue
        if c.get("origem")!="concorrente" or c.get("disponivel") is not True:
            continue
        if any(texto(c,k)!=texto(i,k) for k in ("ean","praca","condicao")):
            continue
        vendedor=texto(c,"concorrente")
        preco=positivo(c,"preco")
        if vendedor not in recentes or recentes[vendedor][0]<data:
            recentes[vendedor]=(data,preco)
        elif recentes[vendedor][0]==data and recentes[vendedor][1]!=preco:
            raise ValueError("Duas cotações divergentes no mesmo concorrente e data.")
    return median(v[1] for v in recentes.values()) if recentes else None, len(recentes)


def resposta_piloto(pares):
    # Diferença das variações logarítmicas entre teste e controle, por par de lojas.
    if not pares:
        return None
    unicos(pares,"par")
    xy=[]
    for p in pares:
        p0,p1,q0,q1,c0,c1=[positivo(p,k) for k in ("p0","p1","q0","q1","controle_q0","controle_q1")]
        if p0==p1:
            raise ValueError("Par do piloto sem variação do preço testado.")
        xy.append((math.log(p1/p0),math.log(q1/q0)-math.log(c1/c0)))
    return sum(x*y for x,y in xy)/sum(x*x for x,y in xy)


def analisar(d):
    itens=lista(d,"itens")
    unicos(itens,"loja","sku")
    pesquisar=any(i.get("cotacoes") for i in itens)
    corte=date.fromisoformat(texto(d,"data_corte")) if pesquisar else None
    janela=inteiro(d,"validade_cotacao_dias",0) if pesquisar else None
    posicoes,simulacoes,pilotos=[],[],[]
    cesta_propria=cesta_mercado=peso_total=peso_comum=0
    for i in itens:
        sku,loja=texto(i,"sku"),texto(i,"loja")
        if i.get("cotacoes"):
            for k in ("ean","praca","condicao"):
                texto(i,k)
        p0=positivo(i,"preco_atual")
        q0=positivo(i,"unidades_base") if i.get("unidades_base") is not None else None
        custo=numero(i,"custo_variavel_unitario",0) if i.get("custo_variavel_unitario") is not None else None
        taxa=numero(i,"taxa_variavel",0) if i.get("taxa_variavel") is not None else None
        margem=numero(i,"margem_minima",0) if i.get("margem_minima") is not None else None
        if any(v is not None and v>=1 for v in (taxa,margem)):
            raise ValueError("Taxas e margem mínima devem ser frações menores que 1.")
        piso=None
        if None not in (custo,taxa,margem):
            den=Decimal("1")-Decimal(str(taxa))-Decimal(str(margem))
            if den<=0:
                raise ValueError("Taxas e margem mínima devem somar menos de 1.")
            piso=(Decimal(str(custo))/den).quantize(Decimal("0.01"),rounding=ROUND_CEILING)
        mercado,n=referencia(i,corte,janela)
        if q0 is not None:
            peso_total+=p0*q0
            if mercado:
                cesta_propria+=p0*q0
                cesta_mercado+=mercado*q0
                peso_comum+=p0*q0
        posicoes.append([loja,sku,rs(p0),rs(piso),rs(mercado),n,fmt(100*p0/mercado,1) if mercado else "s/d"])
        pares=i.get("pilotos",[])
        beta=resposta_piloto(pares)
        # Variação entre estimativas ao retirar um par. Não é intervalo de confiança.
        if beta is not None:
            limites=[resposta_piloto(pares[:j]+pares[j+1:]) for j in range(len(pares))] if len(pares)>1 else []
            pilotos.append([loja,sku,len(pares),fmt(beta),fmt(min(limites)) if limites else "s/d",fmt(max(limites)) if limites else "s/d"])
        hipoteses=i.get("elasticidades_hipoteticas",[])
        if not isinstance(hipoteses,list):
            raise ValueError("elasticidades_hipoteticas deve ser uma lista.")
        casos=[("Hipótese",numero({"e":e},"e")) for e in hipoteses]
        if beta is not None and beta<0:
            casos.append(("Piloto da rede",beta))
        precos=i.get("precos_candidatos",[])
        if not isinstance(precos,list):
            raise ValueError(f"{sku}: informe os preços a simular.")
        for candidato in precos:
            p=positivo({"preco":candidato},"preco")
            if Decimal(str(p))!=Decimal(str(p)).quantize(Decimal(".01")):
                raise ValueError("Preço candidato deve estar em centavos.")
            m0=p0*(1-taxa)-custo if None not in (taxa,custo) else None
            m1=p*(1-taxa)-custo if m0 is not None else None
            equilibrio=q0*m0/m1 if m0 is not None and m0>0 and m1>0 and q0 else None
            for fonte,e in casos or [("Sem estimativa",None)]:
                q=q0*(p/p0)**e if e is not None and q0 else None
                delta=q*m1-q0*m0 if q is not None and m0 is not None else None
                regra="Piso s/d" if piso is None else ("Abaixo do piso" if Decimal(str(p))<piso else "Atende ao piso")
                simulacoes.append([loja,sku,rs(p),regra,rs(m1),fmt(equilibrio),fonte,fmt(e),fmt(q),rs(delta)])
    return [tabela("Posição frente ao mercado",["Loja","SKU","Preço atual","Piso da rede","Mediana externa","Concorrentes","Índice (100 = mercado)"],posicoes),
            tabela("Cesta comparável a quantidades fixas",["Índice da cesta","Cobertura da receita-base com peso informado"],[[fmt(100*cesta_propria/cesta_mercado,1) if cesta_mercado else "s/d",percentual(peso_comum,peso_total)]]),
            tabela("Simulação para o mesmo horizonte da base",["Loja","SKU","Preço candidato","Política","Contribuição/un.","Qtd. de equilíbrio","Origem da resposta","Elasticidade","Qtd. cenário","Δ contribuição"],simulacoes),
            tabela("Sensibilidade do piloto",["Loja","SKU","Pares","Elasticidade","Mín. omitindo um par","Máx. omitindo um par"],pilotos)]
