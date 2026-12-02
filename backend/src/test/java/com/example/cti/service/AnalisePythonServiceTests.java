package com.example.cti.service;

import com.example.cti.model.AnaliseLote;
import com.example.cti.model.Cliente;
import com.example.cti.model.Consultor;
import com.example.cti.repository.AnaliseLoteRepository;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import tools.jackson.databind.json.JsonMapper;

import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.atomic.AtomicReference;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

class AnalisePythonServiceTests {
    private HttpServer servidor;

    @AfterEach
    void encerrarServidor() {
        if (servidor != null) servidor.stop(0);
    }

    @Test
    void enviaLoteAutenticadoAoFastApiEPersisteResultado() throws Exception {
        AtomicReference<String> corpoRecebido = new AtomicReference<>();
        AtomicReference<String> chaveRecebida = new AtomicReference<>();
        servidor = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        servidor.createContext("/etl", troca -> {
            chaveRecebida.set(troca.getRequestHeaders().getFirst("X-ETL-Key"));
            corpoRecebido.set(new String(troca.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
            byte[] resposta = "{\"registros\":1,\"insights\":[\"Teste integrado\"]}"
                    .getBytes(StandardCharsets.UTF_8);
            troca.getResponseHeaders().set("Content-Type", "application/json");
            troca.sendResponseHeaders(200, resposta.length);
            troca.getResponseBody().write(resposta);
            troca.close();
        });
        servidor.start();

        AnaliseLoteRepository repositorio = mock(AnaliseLoteRepository.class);
        String url = "http://127.0.0.1:" + servidor.getAddress().getPort() + "/etl";
        AnalisePythonService servico = new AnalisePythonService(
                JsonMapper.builder().build(), repositorio, url, "chave-de-teste");

        Cliente cliente = new Cliente();
        cliente.setCodigoCTI("CTI-TESTE");
        cliente.setNome("Cliente Teste");
        cliente.setSegmento("Serviços");
        cliente.setNivel("A");
        cliente.setFaixaFaturamento(1000.0);
        cliente.setServicosContratados("Internet");
        Consultor consultor = new Consultor();
        consultor.setNome("Ana Consultora");
        cliente.setConsultor(consultor);

        var resultado = servico.analisar(List.of(cliente));

        assertEquals(1, resultado.get("registros").asInt());
        assertEquals("chave-de-teste", chaveRecebida.get());
        assertTrue(corpoRecebido.get().contains("CTI-TESTE"));
        assertTrue(corpoRecebido.get().contains("Ana Consultora"));
        assertTrue(corpoRecebido.get().contains("faixaFaturamento"));
        verify(repositorio).save(any(AnaliseLote.class));
    }
}
