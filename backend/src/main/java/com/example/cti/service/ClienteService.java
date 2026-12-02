package com.example.cti.service;

import com.example.cti.model.Cliente;
import com.example.cti.repository.ClienteRepository;
import org.springframework.stereotype.Service;

import java.util.List;
import java.util.Optional;
import java.util.HashSet;
import java.util.Set;
import org.springframework.http.HttpStatus;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.server.ResponseStatusException;

@Service
public class ClienteService {

    private final ClienteRepository clienteRepository;

    public ClienteService(ClienteRepository clienteRepository) {
        this.clienteRepository = clienteRepository;
    }

    public List<Cliente> listarTodos() {
        return clienteRepository.findAll();
    }

    public Optional<Cliente> buscarPorId(Long id) {
        return clienteRepository.findById(id);
    }

    public Cliente salvar(Cliente cliente) {
        return clienteRepository.save(cliente);
    }

    @Transactional
    public List<Cliente> importar(List<Cliente> clientes) {
        Set<String> codigos = new HashSet<>();
        for (Cliente cliente : clientes) {
            String codigo = cliente.getCodigoCTI() == null ? "" : cliente.getCodigoCTI().trim();
            cliente.setCodigoCTI(codigo);
            if (codigo.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Cada cliente precisa de código CTI.");
            String segmento = cliente.getSegmento() == null ? "" : cliente.getSegmento().trim();
            cliente.setSegmento(segmento);
            if (segmento.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Cada cliente precisa de segmento.");
            String nivel = cliente.getNivel() == null ? "" : cliente.getNivel().trim().toUpperCase();
            cliente.setNivel(nivel);
            if (!Set.of("A", "B", "C").contains(nivel))
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "O nível do cliente deve ser A, B ou C.");
            Double faturamento = cliente.getFaixaFaturamento();
            if (faturamento == null || !Double.isFinite(faturamento) || faturamento < 0)
                throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "O faturamento deve ser um número maior ou igual a zero.");
            String servicos = cliente.getServicosContratados() == null ? "" : cliente.getServicosContratados().trim();
            cliente.setServicosContratados(servicos);
            if (servicos.isBlank()) throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Cada cliente precisa de pelo menos um serviço.");
            if (!codigos.add(codigo) || clienteRepository.existsByCodigoCTI(codigo))
                throw new ResponseStatusException(HttpStatus.CONFLICT, "Código CTI duplicado: " + codigo);
        }
        return clienteRepository.saveAll(clientes);
    }

    public void deletar(Long id) {
        clienteRepository.deleteById(id);
    }
}
