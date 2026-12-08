package br.varejo.cd;

import br.varejo.base.Painel;
import br.varejo.base.Plataforma;
import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.math.BigDecimal;
import java.util.*;
import static br.varejo.base.Painel.*;

public class CentroDistribuicao {
    record Item(String cd, String loja, String demanda, String sku) {}

    static final class Operacao {
        private static final List<String> ETAPAS = List.of("DEMANDA", "RECEBIMENTO", "SEPARACAO", "EXPEDICAO", "CONFIRMACAO_LOJA");
        private static final List<String> ACOES = List.of("Receber no CD", "Separar", "Expedir", "Confirmar na loja");
        final BigDecimal[] volumes = {BigDecimal.ZERO, BigDecimal.ZERO, BigDecimal.ZERO, BigDecimal.ZERO, BigDecimal.ZERO};
        final String unidade;
        String responsavel, origem;

        Operacao(String unidade) {
            if (!Set.of("kg", "un", "cx").contains(unidade)) throw new IllegalArgumentException("Use kg, un ou cx.");
            this.unidade = unidade;
        }

        void aplicar(String tipo, JsonNode r) {
            int etapa = ETAPAS.indexOf(tipo);
            if (etapa < 0) throw new IllegalArgumentException("Etapa desconhecida: " + tipo);
            if (!unidade.equals(texto(r, "unidade"))) throw new IllegalArgumentException("Unidade divergente para o mesmo item.");
            var qtd = numero(r, "quantidade", unidade.equals("kg") ? 3 : 0);
            volumes[etapa] = volumes[etapa].add(qtd);
            if (etapa > 0 && volumes[etapa].compareTo(volumes[etapa - 1]) > 0)
                throw new IllegalArgumentException("Quantidade de " + tipo + " excede o volume da etapa anterior.");
            responsavel = texto(r, "responsavel");
            origem = texto(r, "origem");
        }

        String fila() {
            var pendencias = new ArrayList<String>();
            for (int i = 0; i < ACOES.size(); i++) {
                var falta = volumes[i].subtract(volumes[i + 1]);
                if (falta.signum() > 0) pendencias.add(ACOES.get(i) + ": " + quantidade(falta) + " " + unidade);
            }
            return pendencias.isEmpty() ? "Entrega confirmada" : String.join(" · ", pendencias);
        }
    }

    static Painel analisar(List<JsonNode> eventos) {
        var operacoes = new LinkedHashMap<Item, Operacao>();
        for (var r : eventos) {
            var i = new Item(texto(r, "cd"), texto(r, "loja"), texto(r, "demanda"), texto(r, "sku"));
            var o = operacoes.get(i);
            String tipo = texto(r, "tipo");
            if (tipo.equals("DEMANDA")) {
                if (o != null) throw new IllegalArgumentException("Demanda repetida para o mesmo item.");
                o = new Operacao(texto(r, "unidade"));
                operacoes.put(i, o);
            } else if (o == null) throw new IllegalArgumentException("Abra a demanda antes de registrar a movimentação.");
            o.aplicar(tipo, r);
        }
        var linhas = new ArrayList<List<String>>();
        int confirmadas = 0;
        for (var par : operacoes.entrySet()) {
            var i = par.getKey();
            var o = par.getValue();
            if (o.volumes[0].compareTo(o.volumes[4]) == 0) confirmadas++;
            var linha = new ArrayList<>(List.of(i.cd(), i.loja(), i.demanda(), i.sku(), o.unidade));
            for (var volume : o.volumes) linha.add(quantidade(volume));
            linha.addAll(List.of(o.fila(), o.responsavel, o.origem));
            linhas.add(linha);
        }
        return new Painel("Acompanhamento do CD", confirmadas + " de " + operacoes.size() + " itens de demanda com entrega integral confirmada.",
                List.of("CD", "Loja", "Demanda", "SKU", "Unidade", "Previsto", "Recebido no CD", "Separado", "Expedido",
                        "Confirmado na loja", "Fila operacional", "Último responsável", "Última origem"), linhas);
    }

    public static void main(String[] args) throws IOException { Plataforma.iniciar("cd", 8182, args, CentroDistribuicao::analisar); }
}
