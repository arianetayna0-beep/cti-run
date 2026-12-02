package com.example.cti.service;

import com.example.cti.model.AnaliseLote;
import com.example.cti.model.Cliente;
import com.example.cti.repository.AnaliseLoteRepository;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;
import org.springframework.web.client.RestClientResponseException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.util.List;

@Service
public class AnalisePythonService {
    private final ObjectMapper mapper;
    private final AnaliseLoteRepository analiseRepository;
    private final RestClient restClient;
    private final String etlUrl;
    private final String etlKey;

    public AnalisePythonService(
            ObjectMapper mapper,
            AnaliseLoteRepository analiseRepository,
            @Value("${cti.analytics.url:http://localhost:8000/etl}") String etlUrl,
            @Value("${cti.analytics.key:cti-local-dev-key}") String etlKey) {
        this.mapper = mapper;
        this.analiseRepository = analiseRepository;
        this.restClient = RestClient.create();
        this.etlUrl = etlUrl;
        this.etlKey = etlKey;
    }

    public JsonNode analisar(List<Cliente> clientes) {
        try {
            List<ClienteEtl> lote = clientes.stream()
                    .map(cliente -> new ClienteEtl(
                            cliente.getCodigoCTI(),
                            cliente.getNome(),
                            cliente.getSegmento(),
                            cliente.getNivel(),
                            cliente.getFaixaFaturamento(),
                            cliente.getServicosContratados(),
                            cliente.getConsultor() == null
                                    ? null
                                    : new ConsultorEtl(cliente.getConsultor().getNome())))
                    .toList();

            String corpo = restClient.post()
                    .uri(etlUrl)
                    .contentType(MediaType.APPLICATION_JSON)
                    .header("X-ETL-Key", etlKey)
                    .body(lote)
                    .retrieve()
                    .body(String.class);

            if (corpo == null || corpo.isBlank()) {
                throw new IllegalStateException("A API Python retornou uma resposta vazia.");
            }

            JsonNode resultado = mapper.readTree(corpo);
            analiseRepository.save(new AnaliseLote(mapper.writeValueAsString(resultado)));
            return resultado;
        } catch (RestClientResponseException erro) {
            throw new IllegalStateException(
                    "A API Python recusou a análise (HTTP " + erro.getStatusCode().value() + ").", erro);
        } catch (RestClientException erro) {
            throw new IllegalStateException(
                    "Não foi possível acessar a API Python em " + etlUrl + ".", erro);
        } catch (RuntimeException erro) {
            if (erro instanceof IllegalStateException) throw erro;
            throw new IllegalStateException("A API Python retornou um resultado inválido.", erro);
        }
    }

    public JsonNode ultimaAnalise() {
        return analiseRepository.findTopByOrderByGeradoEmDesc()
                .map(item -> {
                    try {
                        return mapper.readTree(item.getResultado());
                    } catch (RuntimeException erro) {
                        throw new IllegalStateException("O resultado armazenado da análise está inválido.", erro);
                    }
                })
                .orElse(null);
    }

    private record ClienteEtl(
            String codigoCTI,
            String nome,
            String segmento,
            String nivel,
            Double faixaFaturamento,
            String servicosContratados,
            ConsultorEtl consultor) {
    }

    private record ConsultorEtl(String nome) {
    }
}
