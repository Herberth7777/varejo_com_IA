package br.varejo.base;

import com.fasterxml.jackson.core.JsonParser;
import com.fasterxml.jackson.databind.*;
import com.fasterxml.jackson.databind.node.ArrayNode;
import com.sun.net.httpserver.*;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.channels.FileChannel;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.function.Function;
import static br.varejo.base.Painel.*;

public final class Plataforma {
    private static final ObjectMapper JSON = new ObjectMapper()
        .enable(DeserializationFeature.USE_BIG_DECIMAL_FOR_FLOATS, DeserializationFeature.FAIL_ON_TRAILING_TOKENS)
        .enable(JsonParser.Feature.STRICT_DUPLICATE_DETECTION);
    private final String modulo, rede;
    private final Path arquivo;
    private final Function<List<JsonNode>, Painel> analisar;
    private List<JsonNode> eventos = List.of();
    private final String marca;

    private Plataforma(String modulo, String rede, Function<List<JsonNode>, Painel> analisar) throws IOException {
        this.modulo = modulo;
        this.rede = rede;
        this.analisar = analisar;
        this.arquivo = Path.of("local-java", rede, modulo, "eventos.json");
        Files.createDirectories(arquivo.getParent());
        this.marca = identidade(rede);
    }

    public static void iniciar(String modulo, int porta, String[] args, Function<List<JsonNode>, Painel> analisar) throws IOException {
        boolean demo = Arrays.equals(args, new String[]{"--demo"});
        if (!demo && (args.length != 2 || !args[0].equals("--rede") || !args[1].matches("[a-z0-9]+(-[a-z0-9]+)*") || args[1].equals("demonstracao")))
            throw new IllegalArgumentException("Use --demo ou --rede nome-da-rede.");
        var app = new Plataforma(modulo, demo ? "demonstracao" : args[1], analisar);
        var canal = FileChannel.open(app.arquivo.resolveSibling("sessao.lock"), StandardOpenOption.CREATE, StandardOpenOption.WRITE);
        var trava = canal.tryLock();
        if (trava == null) { canal.close(); throw new IOException("A posição já está aberta em outra sessão."); }
        if (Files.exists(app.arquivo)) {
            app.incorporar(JSON.readTree(app.arquivo.toFile()), false);
        } else if (demo) {
            try (var in = Plataforma.class.getResourceAsStream("/exemplo.json")) {
                app.incorporar(JSON.readTree(Objects.requireNonNull(in)), true);
            }
        }
        var servidor = HttpServer.create(new InetSocketAddress("127.0.0.1", porta), 0);
        String endereco = "127.0.0.1:" + porta;
        servidor.createContext("/", h -> app.atender(h, endereco));
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            servidor.stop(0);
            try { trava.release(); canal.close(); } catch (IOException ignored) { }
        }));
        servidor.start();
        System.out.println("Abra http://" + endereco + "/ na sua máquina. Para sair, pressione Ctrl+C.");
    }

    private synchronized void incorporar(JsonNode lote, boolean gravar) throws IOException {
        if (lote == null || !modulo.equals(lote.path("modulo").asText()) || !rede.equals(lote.path("rede").asText())
            || !(lote.path("eventos") instanceof ArrayNode novos))
            throw new IllegalArgumentException("Confira módulo, rede e lista de eventos do arquivo.");
        var unicos = new LinkedHashMap<String, JsonNode>();
        for (var r : eventos) unicos.put(texto(r, "id"), r);
        for (var r : novos) {
            String id = texto(r, "id");
            instante(r, "instante");
            texto(r, "origem");
            var anterior = unicos.putIfAbsent(id, r);
            if (anterior != null && !anterior.equals(r)) throw new IllegalArgumentException("ID repetido com conteúdo diferente: " + id);
        }
        var lista = new ArrayList<>(unicos.values());
        lista.sort(Comparator.comparing(r -> instante(r, "instante")));
        analisar.apply(lista);
        if (gravar && !lista.equals(eventos)) {
            var posicao = JSON.createObjectNode().put("modulo", modulo).put("rede", rede);
            posicao.set("eventos", JSON.valueToTree(lista));
            Path tmp = Files.createTempFile(arquivo.getParent(), "posicao-", ".tmp");
            try {
                JSON.writeValue(tmp.toFile(), posicao);
                Files.move(tmp, arquivo, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            } finally { Files.deleteIfExists(tmp); }
        }
        eventos = List.copyOf(lista);
    }

    private void atender(HttpExchange h, String endereco) throws IOException {
        try {
            String rota = h.getRequestURI().getPath();
            if (!endereco.equals(h.getRequestHeaders().getFirst("Host"))) {
                enviar(h, 403, "text/plain", "Use o endereço local indicado."); return;
            }
            if (rota.equals("/") && h.getRequestMethod().equals("GET")) {
                enviar(h, 200, "text/html", pagina()); return;
            }
            if (!rota.equals("/importar") || !h.getRequestMethod().equals("POST")) {
                enviar(h, 404, "text/plain", "Rota indisponível."); return;
            }
            var headers = h.getRequestHeaders();
            String origem = headers.getFirst("Origin");
            if ((origem != null && !origem.equals("http://" + endereco)) || !"application/json".equals(headers.getFirst("Content-Type"))) {
                enviar(h, 403, "text/plain", "Use o importador local de JSON."); return;
            }
            byte[] dados = h.getRequestBody().readNBytes(4_000_001);
            if (dados.length > 4_000_000) { enviar(h, 413, "text/plain", "Divida o lote em arquivos menores que 4 MB."); return; }
            incorporar(JSON.readTree(dados), true);
            enviar(h, 200, "text/plain", "Posição atualizada.");
        } catch (IllegalArgumentException | com.fasterxml.jackson.core.JsonProcessingException e) {
            enviar(h, 400, "text/plain", "Revise o lote. " + e.getMessage());
        } catch (IOException e) {
            enviar(h, 500, "text/plain", "Falha ao ler ou salvar a posição local.");
        } finally { h.close(); }
    }

    private static void enviar(HttpExchange h, int status, String tipo, String conteudo) throws IOException {
        byte[] bytes = conteudo.getBytes(StandardCharsets.UTF_8);
        h.getResponseHeaders().set("Content-Type", tipo + "; charset=utf-8");
        h.getResponseHeaders().set("Cache-Control", "no-store");
        h.sendResponseHeaders(status, bytes.length);
        h.getResponseBody().write(bytes);
    }

    private static String esc(String s) {
        return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace("\"","&quot;");
    }

    private static String identidade(String rede) throws IOException {
        var arquivo = Path.of("identidades_locais", rede, "perfil.json");
        if (!Files.exists(arquivo)) return "";
        var perfil = JSON.readTree(arquivo.toFile());
        var cor = perfil.path("primaria").asText();
        var logo = perfil.path("logo").asText();
        if (!cor.matches("#[0-9a-fA-F]{6}") || !logo.matches("[A-Za-z0-9+/]+=*")) throw new IOException("Revise o perfil visual da rede.");
        return "<style>:root{--marca:" + cor + "}</style><img width='112' alt=\"" + esc(perfil.path("nome").asText()) +
                "\" src='data:image/png;base64," + logo + "'>";
    }

    private synchronized String pagina() {
        Painel p = analisar.apply(eventos);
        var html = new StringBuilder("""
            <!DOCTYPE html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
            <style>:root{--marca:#25476f}*{box-sizing:border-box}body{margin:0;color:#162c45;background:#f7f7f3;font:16px/1.5 system-ui}
            main{max-width:1250px;margin:auto;padding:clamp(1rem,4vw,3rem)}header{border-top:7px solid var(--marca);padding-top:1.3rem}
            h1{font:600 clamp(2rem,5vw,3.8rem)/1.05 Georgia,serif;margin:.5rem 0}section{border:1px solid #c8d0d7;border-radius:8px;background:white;padding:1rem;margin:1rem 0}
            .tabela{overflow:auto}table{width:100%;border-collapse:collapse}th,td{text-align:left;padding:.6rem;border-bottom:1px solid #dce0e4;white-space:nowrap}
            th{font-size:.85rem}button,input{font:inherit;max-width:100%}button{cursor:pointer}button:focus-visible,input:focus-visible{outline:3px solid #ad6630}</style>
            """);
        html.append("<title>").append(esc(p.titulo())).append("</title><main><header>").append(marca)
            .append("<div>").append(rede.equals("demonstracao") ? "Demonstração fictícia" : esc(rede)).append("</div><h1>")
            .append(esc(p.titulo())).append("</h1><p>").append(esc(p.resumo())).append("</p></header><section class='tabela'><table><thead><tr>");
        for (String c : p.colunas()) html.append("<th>").append(esc(c)).append("</th>");
        html.append("</tr></thead><tbody>");
        for (var linha : p.linhas()) {
            html.append("<tr>");
            for (String v : linha) html.append("<td>").append(esc(v)).append("</td>");
            html.append("</tr>");
        }
        html.append("</tbody></table></section><details class='tabela'><summary>Histórico por documento</summary>")
            .append("<table><thead><tr><th>Instante</th><th>Evento</th><th>Documento / SKU</th><th>Etapa</th><th>Origem</th></tr></thead><tbody>");
        for (var r : eventos.reversed()) {
            String documento = r.path(modulo.equals("erp") ? "pedido" : "demanda").asText() + " / " + r.path("sku").asText();
            html.append("<tr>");
            for (String campo : List.of(texto(r, "instante"), texto(r, "id"), documento, texto(r, "tipo"), texto(r, "origem"))) {
                html.append("<td>").append(esc(campo)).append("</td>");
            }
            html.append("</tr>");
        }
        return html.append("</tbody></table></details><section><h2>Atualizar a posição</h2><p>")
            .append(eventos.size()).append(" eventos registrados. Selecione um lote JSON da mesma rede.</p>").append("""
            <form><input type="file" accept=".json" required aria-label="Arquivo de eventos"> <button>Importar lote</button></form>
            <p role="status" id="status"></p></section></main><script>
            document.querySelector('form').onsubmit=async e=>{e.preventDefault();const status=document.querySelector('#status');
            try{const f=document.querySelector('input').files[0];const r=await fetch('/importar',{method:'POST',headers:{'Content-Type':'application/json'},body:f});
            if(r.ok){location.reload();return}status.textContent=await r.text()}catch{status.textContent='Não foi possível importar o arquivo.'}};
            </script></html>
            """).toString();
    }
}
