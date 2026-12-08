"""Hub de experiências com IA no varejo. Aplicação WSGI."""

import hmac
import io
import json
import os
import secrets
import sqlite3
import time
import unicodedata
import uuid
import warnings
from contextlib import closing
from pathlib import Path

import click
from dotenv import dotenv_values
from flask import (
    Flask,
    abort,
    g,
    redirect,
    render_template,
    request,
    send_file,
    session,
    url_for,
)
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.utils import secure_filename

from catalogo import ROOT, popular

AREAS = (
    "Compras e categorias",
    "Operação de loja",
    "Gestão e finanças",
    "Marketing e trade",
    "Sistemas e logística",
)
LIMITE = 8 * 1024 * 1024
SCHEMA = """
CREATE TABLE IF NOT EXISTS casos (
 id INTEGER PRIMARY KEY, slug TEXT UNIQUE NOT NULL, tipo TEXT NOT NULL, area TEXT NOT NULL,
 titulo TEXT NOT NULL, resumo TEXT NOT NULL, metodo TEXT NOT NULL, resultado TEXT NOT NULL,
 autor TEXT NOT NULL, estado TEXT NOT NULL CHECK(estado IN ('pendente','publicado','recusado')),
 fonte TEXT NOT NULL DEFAULT '', criado TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP);
CREATE TABLE IF NOT EXISTS arquivos (
 id INTEGER PRIMARY KEY, caso INTEGER NOT NULL REFERENCES casos(id) ON DELETE CASCADE,
 nome TEXT NOT NULL, mime TEXT NOT NULL, tamanho INTEGER NOT NULL, dados BLOB NOT NULL, UNIQUE(caso,nome));
CREATE TABLE IF NOT EXISTS envios (cliente TEXT NOT NULL, hora INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS ritmo ON envios(cliente,hora);
CREATE INDEX IF NOT EXISTS visibilidade ON casos(estado,area);
"""


def normal(texto):
    return "".join(
        c
        for c in unicodedata.normalize("NFKD", texto or "").casefold()
        if not unicodedata.combining(c)
    )


def ler_anexo(f):
    nome = secure_filename(f.filename or "")
    ext = Path(nome).suffix.lower()
    dados = f.stream.read(LIMITE + 1)
    if not nome or not dados or len(dados) > LIMITE:
        raise ValueError("Confira o nome e o limite de 8 MB por arquivo.")
    if ext in (".png", ".jpg", ".jpeg", ".webp"):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                with Image.open(io.BytesIO(dados)) as im:
                    if im.width * im.height > 16_000_000 or im.format not in (
                        "PNG",
                        "JPEG",
                        "WEBP",
                    ):
                        raise ValueError("Use uma imagem de até 16 megapixels.")
                    # Remover metadados, inclusive localização, antes de armazenar.
                    im.thumbnail((2400, 2400))
                    foto = ImageOps.exif_transpose(im).convert(
                        "RGBA" if "A" in im.getbands() else "RGB"
                    )
                    out = io.BytesIO()
                    foto.info.clear()
                    foto.save(out, "WEBP", quality=88)
                    return Path(nome).stem + ".webp", "image/webp", out.getvalue()
        except (
            OSError,
            UnidentifiedImageError,
            Image.DecompressionBombWarning,
            Image.DecompressionBombError,
        ):
            raise ValueError("A imagem não pôde ser lida.") from None
    if ext == ".pdf" and dados.startswith(b"%PDF-") and b"%%EOF" in dados[-2048:]:
        return nome, "application/pdf", dados
    if ext in (".txt", ".csv", ".json"):
        try:
            texto = dados.decode("utf-8-sig")
            if any(ord(c) < 32 and c not in "\t\r\n" for c in texto):
                raise ValueError()
            if ext == ".json":
                json.loads(texto)
        except (UnicodeError, ValueError, RecursionError):
            raise ValueError("Use um arquivo de texto UTF-8 válido.") from None
        return (
            nome,
            {".json": "application/json", ".csv": "text/csv", ".txt": "text/plain"}[
                ext
            ],
            dados,
        )
    raise ValueError("Use PNG, JPG, WebP, PDF, CSV, JSON ou TXT.")


def criar_app(pasta=None, chave=None):
    pasta = Path(pasta or os.environ.get("HUB_DATA_DIR", ROOT / "instance")).resolve()
    pasta.mkdir(mode=0o700, parents=True, exist_ok=True)
    config = dotenv_values(os.environ.get("HUB_ENV_FILE", ROOT / ".env"))
    segredo = chave or os.environ.get("HUB_SECRET") or config.get("HUB_SECRET")
    if not segredo:
        raise RuntimeError("Configure HUB_SECRET no ambiente privado.")
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=segredo,
        MAX_CONTENT_LENGTH=17 * 1024 * 1024,
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    def conectar():
        db = sqlite3.connect(pasta / "comunidade.sqlite", timeout=15)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.create_function("normal", 1, normal)
        return db

    with closing(conectar()) as inicial, inicial:
        inicial.execute("PRAGMA journal_mode=WAL")
        inicial.executescript(SCHEMA)
        popular(inicial)

    def db():
        if "db" not in g:
            g.db = conectar()
        return g.db

    @app.teardown_appcontext
    def fechar(_):
        if "db" in g:
            g.db.close()

    @app.after_request
    def cabecalhos(r):
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        r.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'; object-src 'none'"
        )
        if request.path.startswith("/contribuir"):
            r.headers["Cache-Control"] = "no-store"
        return r

    @app.get("/")
    def inicio():
        q = request.args.get("q", "").strip()[:100]
        area = request.args.get("area", "")
        tipo = request.args.get("tipo", "")
        if area not in AREAS:
            area = ""
        if tipo not in ("Guia", "Experiência"):
            tipo = ""
        args = (area, area, tipo, tipo, normal(q))
        consulta = """ FROM casos WHERE estado='publicado' AND (?='' OR area=?) AND (?='' OR tipo=?)
                     AND instr(normal(titulo||' '||resumo||' '||area||' '||metodo),?)>0 """
        total = db().execute("SELECT count(*)" + consulta, args).fetchone()[0]
        paginas = max(1, (total + 11) // 12)
        pag = min(max(request.args.get("pagina", 1, type=int), 1), paginas)
        casos = (
            db()
            .execute(
                "SELECT *"
                + consulta
                + " ORDER BY (tipo='Experiência') DESC,id LIMIT 12 OFFSET ?",
                (*args, (pag - 1) * 12),
            )
            .fetchall()
        )
        return render_template(
            "inicio.html",
            casos=casos,
            q=q,
            area=area,
            tipo=tipo,
            areas=AREAS,
            total=total,
            pag=pag,
            paginas=paginas,
        )

    @app.get("/casos/<slug>")
    def caso(slug):
        row = (
            db()
            .execute("SELECT * FROM casos WHERE slug=? AND estado='publicado'", (slug,))
            .fetchone()
        )
        if not row:
            abort(404)
        arquivos = (
            db()
            .execute(
                "SELECT id,nome,tamanho,mime FROM arquivos WHERE caso=? ORDER BY id",
                (row["id"],),
            )
            .fetchall()
        )
        return render_template("caso.html", c=row, arquivos=arquivos)

    @app.get("/materiais")
    def materiais():
        items = (
            db()
            .execute("""SELECT a.id,a.nome,a.tamanho,c.slug,c.titulo,c.area FROM arquivos a
                           JOIN casos c ON c.id=a.caso WHERE c.estado='publicado' ORDER BY a.id DESC""")
            .fetchall()
        )
        return render_template("materiais.html", items=items)

    @app.get("/materiais/<int:ident>")
    def baixar(ident):
        row = (
            db()
            .execute(
                """SELECT a.* FROM arquivos a JOIN casos c ON c.id=a.caso
                         WHERE a.id=? AND c.estado='publicado'""",
                (ident,),
            )
            .fetchone()
        )
        if not row:
            abort(404)
        return send_file(
            io.BytesIO(row["dados"]),
            mimetype=row["mime"],
            download_name=row["nome"],
            as_attachment=True,
        )

    @app.route("/contribuir", methods=["GET", "POST"])
    def contribuir():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(32)

        def formulario(erro="", status=200):
            return render_template(
                "contribuir.html", areas=AREAS, erro=erro, valores=request.form
            ), status

        if request.method in {"GET", "HEAD"}:
            return formulario()
        if not hmac.compare_digest(
            session["csrf"].encode(), request.form.get("csrf", "").encode()
        ):
            return formulario("Reabra o formulário e tente novamente.", 400)
        try:
            partes = {}
            for k, lim in (
                ("titulo", 110),
                ("resumo", 700),
                ("metodo", 3500),
                ("resultado", 1400),
            ):
                partes[k] = request.form.get(k, "").strip()
                if not 5 <= len(partes[k]) <= lim:
                    raise ValueError(
                        "Confira o tamanho dos campos indicados no formulário."
                    )
            area = request.form.get("area", "")
            autor = request.form.get("autor", "").strip() or "Comunidade"
            if (
                area not in AREAS
                or len(autor) > 90
                or request.form.get("permissao") != "sim"
            ):
                raise ValueError(
                    "Escolha uma área e confirme a autorização de publicação."
                )
            files = [f for f in request.files.getlist("arquivos") if f.filename]
            if len(files) > 2:
                raise ValueError("Envie até dois arquivos por relato.")
            anexos = [ler_anexo(f) for f in files]
            if len({a[0] for a in anexos}) != len(anexos):
                raise ValueError("Dê nomes distintos aos anexos.")
            instante = int(time.time())
            chave_ip = hmac.new(
                segredo.encode(), (request.remote_addr or "").encode(), "sha256"
            ).hexdigest()
            with db() as conn:
                conn.execute("BEGIN IMMEDIATE")
                conn.execute("DELETE FROM envios WHERE hora<?", (instante - 86400,))
                if (
                    conn.execute(
                        "SELECT count(*) FROM envios WHERE cliente=? AND hora>?",
                        (chave_ip, instante - 3600),
                    ).fetchone()[0]
                    >= 6
                ):
                    return formulario(
                        "Limite de contribuições atingido. Tente novamente em uma hora.",
                        429,
                    )
                pendentes = conn.execute(
                    "SELECT count(*) FROM casos WHERE estado='pendente'"
                ).fetchone()[0]
                ocupado = conn.execute(
                    "SELECT coalesce(sum(tamanho),0) FROM arquivos"
                ).fetchone()[0]
                if (
                    pendentes >= 500
                    or ocupado + sum(len(a[2]) for a in anexos) > 1024**3
                ):
                    return formulario(
                        "O acervo atingiu o limite de recebimento. Tente novamente mais tarde.",
                        503,
                    )
                slug = "relato-" + uuid.uuid4().hex
                cur = conn.execute(
                    """INSERT INTO casos(slug,tipo,area,titulo,resumo,metodo,resultado,autor,estado)
                                  VALUES(?,'Experiência',?,?,?,?,?,?,'pendente')""",
                    (
                        slug,
                        area,
                        partes["titulo"],
                        partes["resumo"],
                        partes["metodo"],
                        partes["resultado"],
                        autor,
                    ),
                )
                for nome, mime, dados in anexos:
                    conn.execute(
                        "INSERT INTO arquivos(caso,nome,mime,tamanho,dados) VALUES(?,?,?,?,?)",
                        (cur.lastrowid, nome, mime, len(dados), dados),
                    )
                conn.execute("INSERT INTO envios VALUES(?,?)", (chave_ip, instante))
        except ValueError as e:
            return formulario(str(e), 400)
        session.pop("csrf", None)
        return redirect(url_for("recebido"), code=303)

    @app.get("/contribuir/recebido")
    def recebido():
        return render_template("recebido.html")

    @app.errorhandler(413)
    def grande(_):
        return render_template(
            "contribuir.html",
            areas=AREAS,
            valores={},
            erro="O envio ultrapassou o limite. Envie até dois arquivos de até 8 MB cada.",
        ), 413

    @app.cli.command("pendentes")
    def pendentes():
        for c in db().execute(
            "SELECT id,titulo FROM casos WHERE estado='pendente' ORDER BY id"
        ):
            click.echo(f"{c['id']}  {c['titulo']}")

    @app.cli.command("revisar")
    @click.argument("ident", type=int)
    @click.option(
        "--destino",
        type=click.Path(path_type=Path),
        help="Pasta privada para conferir os anexos.",
    )
    def revisar(ident, destino):
        c = (
            db()
            .execute("SELECT * FROM casos WHERE id=? AND tipo='Experiência'", (ident,))
            .fetchone()
        )
        if not c:
            raise click.ClickException("Relato inexistente.")
        click.echo(json.dumps(dict(c), ensure_ascii=False, indent=2))
        for a in db().execute("SELECT * FROM arquivos WHERE caso=?", (ident,)):
            click.echo(f"Anexo {a['id']}: {a['nome']} ({a['tamanho']} bytes)")
            if destino:
                destino.mkdir(parents=True, mode=0o700, exist_ok=True)
                (destino / (str(a["id"]) + "-" + a["nome"])).write_bytes(a["dados"])

    @app.cli.command("moderar")
    @click.argument("ident", type=int)
    @click.argument("decisao", type=click.Choice(["publicar", "recusar"]))
    def moderar(ident, decisao):
        with db() as conn:
            if not conn.execute(
                "UPDATE casos SET estado=? WHERE id=? AND tipo='Experiência' AND estado='pendente'",
                ("publicado" if decisao == "publicar" else "recusado", ident),
            ).rowcount:
                raise click.ClickException("Relato pendente não encontrado.")
            if decisao == "recusar":
                conn.execute("DELETE FROM arquivos WHERE caso=?", (ident,))
        click.echo("Decisão registrada.")

    return app
