"""Identidade local compartilhada pelas plataformas de uma empresa."""
import argparse
import base64
import colorsys
import html
import io
import json
import os
import re
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent / "identidades_locais"


def validar_rede(rede):
    if not isinstance(rede, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", rede):
        raise ValueError("Use um identificador de rede em minúsculas, números e hífens.")
    return rede


def registrar(rede, nome, arquivo, cor=None):
    from PIL import Image, ImageOps
    if not nome.strip():
        raise ValueError("Informe o nome da empresa.")
    pasta = RAIZ / validar_rede(rede)
    with Image.open(arquivo) as original:
        imagem = ImageOps.exif_transpose(original).convert("RGBA")
    imagem.thumbnail((600,240))
    if cor is None:
        pixels = imagem.get_flattened_data() if hasattr(imagem,"get_flattened_data") else imagem.getdata()
        visiveis = [p[:3] for p in pixels if p[3] > 160]
        if not visiveis:
            raise ValueError("A imagem é transparente. Escolha uma logo visível.")
        amostra = Image.new("RGB", (len(visiveis), 1))
        amostra.putdata(visiveis)
        paleta = amostra.quantize(colors=8).convert("RGB").getcolors(8)
        def peso(par):
            frequencia, rgb = par
            _, luz, saturacao = colorsys.rgb_to_hls(*(v/255 for v in rgb))
            return frequencia * (.04 + saturacao) * (.1 if luz>.92 else 1)
        rgb = max(paleta,key=peso)[1]
        cor = "#%02x%02x%02x" % rgb
    if not re.fullmatch("#[0-9a-fA-F]{6}",cor):
        raise ValueError("Informe a cor no formato #RRGGBB.")
    buffer = io.BytesIO()
    imagem.save(buffer,format="PNG")
    perfil = {"nome":nome.strip(),"primaria":cor,"logo":base64.b64encode(buffer.getvalue()).decode("ascii")}
    pasta.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile("w",dir=pasta,delete=False,encoding="utf-8") as f:
        json.dump(perfil,f,ensure_ascii=False)
    os.replace(f.name,pasta/"perfil.json")


def aplicar(pagina, rede):
    if not rede:
        return pagina
    arquivo = RAIZ / validar_rede(rede) / "perfil.json"
    if not arquivo.is_file():
        return pagina
    p = json.loads(arquivo.read_text(encoding="utf-8"))
    cor=p["primaria"]
    if not re.fullmatch("#[a-fA-F0-9]{6}",cor):
        raise ValueError("Cor inválida no perfil da empresa.")
    rgb=[int(cor[i:i+2],16)/255 for i in (1,3,5)]
    luminancia=sum(peso*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,peso in zip(rgb,(.2126,.7152,.0722)))
    frente="#000" if luminancia>.179 else "#fff"
    css=f"""<style>:root{{--marca:{cor};--sobre:{frente};--green:{cor};--mist:color-mix(in srgb,{cor} 5%,white);--paper:var(--mist)}}
header{{background:var(--marca);color:var(--sobre)}}header small,header .brand{{color:var(--sobre)}}
header .logo-rede{{display:block;max-width:180px;max-height:60px;object-fit:contain;padding:5px;background:#fff;border-radius:5px;margin-bottom:10px}}
.fill,.bars i:not(.neg),button.primario{{background:var(--marca);color:var(--sobre)}}
.shelf span,.shelf span:nth-child(even){{background:color-mix(in srgb,var(--marca) 22%,white)}}
.shelf{{border-color:var(--marca)}}.reading{{border-color:var(--marca)}}input,select{{accent-color:var(--marca)}}
</style>"""
    logo='<img class="logo-rede" alt="'+html.escape(p["nome"],quote=True)+'" src="data:image/png;base64,'+base64.b64encode(base64.b64decode(p["logo"],validate=True)).decode("ascii")+'">'
    # Apenas marcação do template. Os dados da ficha podem conter texto semelhante.
    pagina=pagina.replace("</style>","</style>"+css,1)
    return re.sub(r"<header(?:\s[^>]*)?>", lambda m:m[0]+logo,pagina,count=1)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--rede",required=True)
    cli.add_argument("--nome",required=True)
    cli.add_argument("--logo",required=True,type=Path)
    cli.add_argument("--cor")
    opt=cli.parse_args()
    try:
        registrar(opt.rede,opt.nome,opt.logo,opt.cor)
    except ImportError:
        cli.exit(1,"Instale Pillow para ler a imagem (python3 -m pip install Pillow).\n")
    except (ValueError,OSError) as exc:
        cli.exit(1,f"{exc}\n")
    print("Identidade registrada para "+opt.rede)
