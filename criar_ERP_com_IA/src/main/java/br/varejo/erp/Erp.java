package br.varejo.erp;

import br.varejo.base.Painel;
import br.varejo.base.Plataforma;
import com.fasterxml.jackson.databind.JsonNode;
import java.io.IOException;
import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.*;
import static br.varejo.base.Painel.*;

public class Erp {
    record Item(String filial, String pedido, String sku) {}

    static final class Compra {
        final String fornecedor;
        final BigDecimal pedida, preco;
        BigDecimal recebida = BigDecimal.ZERO, faturada = BigDecimal.ZERO, paga = BigDecimal.ZERO;
        String origem;

        Compra(JsonNode evento) {
            fornecedor = texto(evento, "fornecedor");
            pedida = numero(evento, "quantidade", 3);
            preco = numero(evento, "precoUnitario", 4);
        }

        BigDecimal valorRecebido() {
            return recebida.multiply(preco).setScale(2, RoundingMode.HALF_UP);
        }

        void aplicar(String tipo, JsonNode r) {
            switch (tipo) {
                case "RECEBIMENTO" -> {
                    recebida = recebida.add(numero(r, "quantidade", 3));
                    if (recebida.compareTo(pedida) > 0) throw new IllegalArgumentException("Quantidade recebida excede o pedido.");
                }
                case "FATURA_CONFERIDA" -> {
                    faturada = faturada.add(numero(r, "valor", 2));
                    if (faturada.compareTo(valorRecebido()) > 0)
                        throw new IllegalArgumentException("Fatura excede o valor recebido e conferido.");
                }
                case "PAGAMENTO" -> {
                    paga = paga.add(numero(r, "valor", 2));
                    if (paga.compareTo(faturada) > 0) throw new IllegalArgumentException("Pagamento excede a fatura conferida.");
                }
                default -> throw new IllegalArgumentException("Tipo de evento ERP desconhecido: " + tipo);
            }
        }
    }

    static Painel analisar(List<JsonNode> eventos) {
        var compras = new LinkedHashMap<Item, Compra>();
        for (var r : eventos) {
            var item = new Item(texto(r, "filial"), texto(r, "pedido"), texto(r, "sku"));
            String tipo = texto(r, "tipo");
            Compra c = compras.get(item);
            if (tipo.equals("PEDIDO")) {
                if (c != null) throw new IllegalArgumentException("Item de pedido já aberto: " + item.pedido());
                c = new Compra(r);
                compras.put(item, c);
            } else {
                if (c == null) throw new IllegalArgumentException("Falta o pedido de origem: " + item.pedido());
                c.aplicar(tipo, r);
            }
            c.origem = texto(r, "origem");
        }
        var linhas = new ArrayList<List<String>>();
        BigDecimal aberto = BigDecimal.ZERO;
        for (var par : compras.entrySet()) {
            Item i = par.getKey();
            Compra c = par.getValue();
            var saldo = c.faturada.subtract(c.paga);
            aberto = aberto.add(saldo);
            linhas.add(List.of(i.filial(), i.pedido(), i.sku(), c.fornecedor, quantidade(c.pedida), quantidade(c.recebida),
                    quantidade(c.pedida.subtract(c.recebida)), reais(c.valorRecebido()), reais(c.faturada), reais(c.paga), reais(saldo), c.origem));
        }
        return new Painel("Compras e fornecedores", "Saldo a pagar nas faturas conferidas: " + reais(aberto) + ".",
                List.of("Filial", "Pedido", "SKU", "Fornecedor", "Pedido (qtd.)", "Entrada (qtd.)", "A receber (qtd.)",
                        "Custo recebido", "Faturado", "Pago", "A pagar", "Última origem"), linhas);
    }

    public static void main(String[] args) throws IOException { Plataforma.iniciar("erp", 8181, args, Erp::analisar); }
}
