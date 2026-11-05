package com.example.cti.controller;

import com.example.cti.dto.ClienteDTO;
import com.example.cti.model.Cliente;
import com.example.cti.repository.ClienteRepository;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/clientes")
@CrossOrigin(origins = "*")
public class ClienteController {

    private final ClienteRepository clienteRepository;

    public ClienteController(ClienteRepository clienteRepository) {
        this.clienteRepository = clienteRepository;
    }

    @GetMapping
    public ResponseEntity<List<Cliente>> listarClientes() {
        List<Cliente> clientes = clienteRepository.findAll();
        return ResponseEntity.ok(clientes);
    }

    @PostMapping
    public ResponseEntity<Cliente> salvarCliente(@RequestBody @Valid ClienteDTO clienteDTO) {
        Cliente cliente = new Cliente();
        cliente.setCodigoCTI(clienteDTO.getCodigoCTI());
        cliente.setSegmento(clienteDTO.getSegmento());
        cliente.setNivel(clienteDTO.getNivel());
        cliente.setFaixaFaturamento(clienteDTO.getFaixaFaturamento());

        Cliente novoCliente = clienteRepository.save(cliente);
        return ResponseEntity.status(HttpStatus.CREATED).body(novoCliente);
    }
}