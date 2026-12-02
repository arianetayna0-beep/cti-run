package com.example.cti.controller;

import com.example.cti.model.Cliente;
import com.example.cti.service.AnalisePythonService;
import tools.jackson.databind.JsonNode;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/analise")
public class AnaliseController {
    private final AnalisePythonService service;
    public AnaliseController(AnalisePythonService service) { this.service = service; }

    /** Executa Pandas/SciPy nos mesmos registros persistidos pelo endpoint de importação. */
    @PostMapping
    public JsonNode analisar(@RequestBody List<Cliente> clientes) {
        if (clientes == null || clientes.isEmpty()) throw new org.springframework.web.server.ResponseStatusException(org.springframework.http.HttpStatus.BAD_REQUEST, "Não há dados para analisar.");
        return service.analisar(clientes);
    }

    @GetMapping("/ultima")
    public JsonNode ultima() { return service.ultimaAnalise(); }
}
