"""Carga idempotente do acervo público do projeto."""

from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
GITHUB = "https://github.com/Herberth7777/varejo_com_IA/blob/main/"


def popular(db):
    catalogo = json.loads((ROOT / "guias.json").read_text(encoding="utf-8"))
    for guia in catalogo:
        db.execute(
            """INSERT INTO casos(slug,tipo,area,titulo,resumo,metodo,resultado,autor,estado,fonte)
                   VALUES(?, 'Guia', ?, ?, ?, ?, ?, 'Acervo Varejo com IA', 'publicado', ?)
                   ON CONFLICT(slug) DO UPDATE SET titulo=excluded.titulo, resumo=excluded.resumo,
                   metodo=excluded.metodo,resultado=excluded.resultado,area=excluded.area,fonte=excluded.fonte
                   WHERE casos.tipo='Guia'""",
            (
                guia["id"],
                guia["area"],
                guia["titulo"],
                guia["resumo"],
                guia["metodo"],
                guia["resultado"],
                GITHUB + guia["fonte"],
            ),
        )
        cid = db.execute("SELECT id FROM casos WHERE slug=?", (guia["id"],)).fetchone()[
            0
        ]
        for nome, arquivo in guia.get("materiais", []):
            dados = (REPO / arquivo).read_bytes()
            tipo = "application/json" if arquivo.endswith(".json") else "text/csv"
            db.execute(
                """INSERT INTO arquivos(caso,nome,mime,tamanho,dados) VALUES(?,?,?,?,?)
                       ON CONFLICT(caso,nome) DO UPDATE SET dados=excluded.dados,tamanho=excluded.tamanho,mime=excluded.mime""",
                (cid, nome, tipo, len(dados), dados),
            )
