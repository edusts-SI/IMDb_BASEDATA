package util;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;

/**
 * ExportadorMetricas — Classe utilitária desacoplada.
 *
 * Responsabilidade única: registrar resultados de benchmark em um arquivo
 * CSV (resultados_benchmark.csv), fazendo append a cada chamada.
 *
 * USO (chamada logo após o System.out.printf de resultado no Main.java):
 *
 *   ExportadorMetricas.registrarResultado("BubbleSort", "Ordenacao", n, tempoMs, comparacoes);
 *
 * O arquivo CSV gerado pode ser lido pelo script gerador_graficos.py
 * para produzir gráficos visuais. Nenhum pacote de algoritmo é alterado.
 */
public class ExportadorMetricas {

    /** Nome do arquivo de saída (relativo ao diretório de execução do Java). */
    private static final String ARQUIVO_CSV = "resultados_benchmark.csv";

    /** Cabeçalho padrão do CSV. */
    private static final String CABECALHO = "estrutura,operacao,tamanhoN,tempoMs,comparacoes,movimentacoes";

    /**
     * Registra um resultado de benchmark no arquivo CSV (sem movimentacoes).
     * Mantido para compatibilidade com chamadas de busca e arvores.
     */
    public static void registrarResultado(String estrutura,
                                          String operacao,
                                          int tamanhoN,
                                          long tempoMs,
                                          long comparacoes) {
        registrarResultado(estrutura, operacao, tamanhoN, tempoMs, comparacoes, 0);
    }

    /**
     * Registra um resultado de benchmark no arquivo CSV (com movimentacoes).
     *
     * @param estrutura    Nome da estrutura/algoritmo (ex: "ListaArranjo_BubbleSort", "AVL")
     * @param operacao     Tipo da operação (ex: "Ordenacao", "Insercao", "Busca", "Altura")
     * @param tamanhoN     Tamanho do conjunto de dados
     * @param tempoMs      Tempo de execução em milissegundos
     * @param comparacoes  Número de comparações realizadas
     * @param movimentacoes Número de movimentações/trocas realizadas (0 se não aplicável)
     */
    public static void registrarResultado(String estrutura,
                                          String operacao,
                                          int tamanhoN,
                                          long tempoMs,
                                          long comparacoes,
                                          long movimentacoes) {
        Path path = Paths.get(ARQUIVO_CSV);
        boolean arquivoNovo = !Files.exists(path);

        try (BufferedWriter writer = Files.newBufferedWriter(
                path,
                StandardOpenOption.CREATE,
                StandardOpenOption.APPEND)) {

            // Grava cabeçalho apenas na primeira vez
            if (arquivoNovo) {
                writer.write(CABECALHO);
                writer.newLine();
            }

            // Linha de dados: 6 colunas
            String linha = String.format("\"%s\",\"%s\",%d,%d,%d,%d",
                    estrutura.replace("\"", "'"),
                    operacao.replace("\"", "'"),
                    tamanhoN,
                    tempoMs,
                    comparacoes,
                    movimentacoes);

            writer.write(linha);
            writer.newLine();

        } catch (IOException e) {
            // Falha silenciosa: nunca interrompe o fluxo principal do benchmark
            System.err.println("[ExportadorMetricas] Aviso: nao foi possivel gravar no CSV — " + e.getMessage());
        }
    }

    /**
     * Apaga o arquivo CSV existente e recria com apenas o cabeçalho.
     * Chame este método no início de um benchmark completo para evitar
     * acúmulo de dados de execuções anteriores.
     */
    public static void limparArquivo() {
        Path path = Paths.get(ARQUIVO_CSV);
        try (BufferedWriter writer = Files.newBufferedWriter(
                path,
                StandardOpenOption.CREATE,
                StandardOpenOption.TRUNCATE_EXISTING)) {
            writer.write(CABECALHO);
            writer.newLine();
            System.out.println("  [ExportadorMetricas] Arquivo '" + ARQUIVO_CSV + "' reiniciado.");
        } catch (IOException e) {
            System.err.println("[ExportadorMetricas] Aviso: nao foi possivel limpar o CSV — " + e.getMessage());
        }
    }

    // Construtor privado — classe 100% estática, não deve ser instanciada
    private ExportadorMetricas() {}
}
