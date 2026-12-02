package com.example.cti.service;

import com.example.cti.model.Cliente;
import com.example.cti.model.AnaliseLote;
import com.example.cti.repository.AnaliseLoteRepository;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.concurrent.TimeUnit;

@Service
public class AnalisePythonService {
    private final ObjectMapper mapper;
    private final AnaliseLoteRepository analiseRepository;
    @Value("${cti.analytics.python:python}") private String python;
    @Value("${cti.analytics.script:analytics-python/cti_insights.py}") private String script;
    @Value("${cti.analytics.output:analytics-python/relatorio-cti}") private String output;

    public AnalisePythonService(ObjectMapper mapper, AnaliseLoteRepository analiseRepository) { this.mapper = mapper; this.analiseRepository = analiseRepository; }

    public JsonNode analisar(List<Cliente> clientes) {
        Path temp = null;
        try {
            Path scriptPath = localizarScript();
            temp = Files.createTempDirectory("cti-analytics-");
            Path csv = temp.resolve("clientes.csv");
            Path configuredOutput = Path.of(output);
            Path outputPath = configuredOutput.isAbsolute()
                    ? configuredOutput.toAbsolutePath().normalize()
                    : scriptPath.getParent().resolve(configuredOutput.getFileName()).toAbsolutePath().normalize();
            Files.createDirectories(outputPath);
            StringBuilder conteudo = new StringBuilder("codigoCTI,consultor,segmento,nivel,faixaFaturamento,servicosContratados\n");
            for (Cliente c : clientes) conteudo.append(csv(c.getCodigoCTI())).append(',').append(csv(c.getConsultor() == null ? "" : c.getConsultor().getNome())).append(',')
                    .append(csv(c.getSegmento())).append(',').append(csv(c.getNivel())).append(',').append(csv(c.getFaixaFaturamento()))
                    .append(',').append(csv(c.getServicosContratados())).append('\n');
            Files.writeString(csv, conteudo, StandardCharsets.UTF_8);
            Process process = new ProcessBuilder(python, scriptPath.toString(), csv.toString(), "--saida", outputPath.toString()).start();
            boolean terminou = process.waitFor(90, TimeUnit.SECONDS);
            if (!terminou) { process.destroyForcibly(); throw new IllegalStateException("A análise Python excedeu 90 segundos."); }
            String stdout = new String(process.getInputStream().readAllBytes(), StandardCharsets.UTF_8);
            String stderr = new String(process.getErrorStream().readAllBytes(), StandardCharsets.UTF_8);
            if (process.exitValue() != 0) throw new IllegalStateException("Falha ao executar a análise Python: " + stderr);
            JsonNode resultado = mapper.readTree(stdout);
            analiseRepository.save(new AnaliseLote(mapper.writeValueAsString(resultado)));
            return resultado;
        } catch (IOException e) {
            throw new IllegalStateException("Não foi possível iniciar a análise Python. Instale analytics-python/requirements.txt e configure o caminho do script.", e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Análise Python interrompida.", e);
        } finally {
            if (temp != null) try (var paths = Files.walk(temp)) { paths.sorted(java.util.Comparator.reverseOrder()).forEach(p -> { try { Files.deleteIfExists(p); } catch (IOException ignored) { } }); } catch (IOException ignored) { }
        }
    }

    public JsonNode ultimaAnalise() {
        return analiseRepository.findTopByOrderByGeradoEmDesc()
                .map(item -> { try { return mapper.readTree(item.getResultado()); } catch (RuntimeException e) { throw new IllegalStateException("Resultado da análise armazenado está inválido.", e); } })
                .orElse(null);
    }

    private Path localizarScript() {
        Path configured = Path.of(script);
        if (configured.isAbsolute() && Files.exists(configured)) return configured;
        for (Path candidate : List.of(configured, Path.of("../").resolve(configured), Path.of("backend/../").resolve(configured)))
            if (Files.exists(candidate)) return candidate.toAbsolutePath().normalize();
        throw new IllegalStateException("Script de análise não encontrado: " + script);
    }

    private String csv(Object valor) {
        String texto = valor == null ? "" : valor.toString();
        return "\"" + texto.replace("\"", "\"\"") + "\"";
    }
}
