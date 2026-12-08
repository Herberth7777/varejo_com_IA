package br.varejo.base;

import com.fasterxml.jackson.databind.JsonNode;
import java.math.BigDecimal;
import java.text.NumberFormat;
import java.time.Instant;
import java.util.List;
import java.util.Locale;

public record Painel(String titulo, String resumo, List<String> colunas, List<List<String>> linhas) {
    public static String texto(JsonNode r, String campo) {
        var v = r.path(campo);
        if (!v.isTextual() || v.asText().isBlank() || v.asText().length() > 200)
            throw new IllegalArgumentException("Confira o campo " + campo + ".");
        return v.asText().strip();
    }

    public static BigDecimal numero(JsonNode r, String campo, int casas) {
        var v = r.path(campo);
        if (!v.isNumber()) throw new IllegalArgumentException("Informe " + campo + " como número.");
        var n = v.decimalValue();
        if (n.signum() <= 0 || n.stripTrailingZeros().scale() > casas || n.compareTo(new BigDecimal("1000000000000")) >= 0)
            throw new IllegalArgumentException("Valor fora da faixa ou precisão inválida em " + campo + ".");
        return n;
    }

    public static Instant instante(JsonNode r, String campo) {
        try { return Instant.parse(texto(r, campo)); }
        catch (java.time.format.DateTimeParseException e) { throw new IllegalArgumentException("Informe " + campo + " em ISO 8601 com fuso."); }
    }

    public static String quantidade(BigDecimal n) { return n.stripTrailingZeros().toPlainString().replace('.', ','); }

    public static String reais(BigDecimal n) {
        return NumberFormat.getCurrencyInstance(Locale.forLanguageTag("pt-BR")).format(n);
    }
}
