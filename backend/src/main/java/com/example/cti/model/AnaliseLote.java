package com.example.cti.model;

import jakarta.persistence.*;
import java.time.LocalDateTime;

@Entity
@Table(name = "analises_lote")
public class AnaliseLote {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    @Column(nullable = false) private LocalDateTime geradoEm = LocalDateTime.now();
    @Column(nullable = false, columnDefinition = "TEXT") private String resultado;
    public AnaliseLote() { }
    public AnaliseLote(String resultado) { this.resultado = resultado; }
    public Long getId() { return id; }
    public LocalDateTime getGeradoEm() { return geradoEm; }
    public String getResultado() { return resultado; }
}
