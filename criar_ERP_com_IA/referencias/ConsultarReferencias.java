import java.io.IOException;
import java.net.URI;
import java.net.http.*;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.HexFormat;

/** Execute a partir da raiz. Consulta somente uma lista fixa de fontes públicas. */
class ConsultarReferencias {
    public static void main(String[] args) throws Exception {
        Path destino = Path.of("local-java/referencias");
        Files.createDirectories(destino);
        var http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
        var sha = MessageDigest.getInstance("SHA-256");
        for (String linha : Files.readAllLines(Path.of("criar_ERP_com_IA/referencias/manifesto.txt"))) {
            var c = linha.split("\t");
            var req = HttpRequest.newBuilder(URI.create(c[2])).timeout(Duration.ofSeconds(30)).GET().build();
            var resp = http.send(req, HttpResponse.BodyHandlers.ofByteArray());
            if (resp.statusCode() != 200 || !HexFormat.of().formatHex(sha.digest(resp.body())).equals(c[1]))
                throw new IOException("Não foi possível verificar a referência " + c[0]);
            Path arquivo = destino.resolve(c[0]);
            Path tmp = Files.createTempFile(destino, "fonte-", ".tmp");
            try {
                Files.write(tmp, resp.body());
                Files.move(tmp, arquivo, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            } finally { Files.deleteIfExists(tmp); }
            System.out.println("Referência conferida: " + arquivo);
        }
    }
}
