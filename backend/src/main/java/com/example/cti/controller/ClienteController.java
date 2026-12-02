package com.example.cti.controller;

import com.example.cti.model.Cliente;
import com.example.cti.service.ClienteService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

@RestController
@RequestMapping("/api/clientes")
public class ClienteController {
    private final ClienteService service;

    public ClienteController(ClienteService service) { this.service = service; }

    @GetMapping
    public List<Cliente> listar() { return service.listarTodos(); }

    @GetMapping("/{id}")
    public Cliente buscar(@PathVariable Long id) { return service.buscarPorId(id).orElseThrow(() -> naoEncontrado(id)); }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public Cliente criar(@Valid @RequestBody Cliente cliente) { return service.salvar(cliente); }

    /** Importa em lote os registros tratados pelo front-end. */
    @PostMapping("/importar")
    public List<Cliente> importar(@RequestBody List<@Valid Cliente> clientes) {
        if (clientes.isEmpty()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "A planilha não contém registros.");
        return service.importar(clientes);
    }

    @PutMapping("/{id}")
    public Cliente atualizar(@PathVariable Long id, @Valid @RequestBody Cliente cliente) {
        if (service.buscarPorId(id).isEmpty()) throw naoEncontrado(id);
        cliente.setId(id);
        return service.salvar(cliente);
    }

    @DeleteMapping("/{id}")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void excluir(@PathVariable Long id) {
        if (service.buscarPorId(id).isEmpty()) throw naoEncontrado(id);
        service.deletar(id);
    }

    private ResponseStatusException naoEncontrado(Long id) {
        return new ResponseStatusException(HttpStatus.NOT_FOUND, "Cliente " + id + " não encontrado.");
    }
}
