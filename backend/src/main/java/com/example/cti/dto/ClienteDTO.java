package com.example.cti.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.Size;

public class ClienteDTO {

    @NotBlank(message = "O código CTI é obrigatório")
    private String codigoCTI;

    @NotBlank(message = "O segmento é obrigatório")
    private String segmento;

    @NotBlank(message = "O nível é obrigatório")
    @Size(min = 1, max = 2, message = "O nível deve ser informado (ex: A, B, C)")
    private String nivel;

    @NotNull(message = "A faixa de faturamento é obrigatória")
    @Positive(message = "A faixa de faturamento deve ser um valor positivo")
    private Double faixaFaturamento;

    // Construtores
    public ClienteDTO() {}

    public ClienteDTO(String codigoCTI, String segmento, String nivel, Double faixaFaturamento) {
        this.codigoCTI = codigoCTI;
        this.segmento = segmento;
        this.nivel = nivel;
        this.faixaFaturamento = faixaFaturamento;
    }

    // Getters e Setters
    public String getCodigoCTI() {
        return codigoCTI;
    }

    public void setCodigoCTI(String codigoCTI) {
        this.codigoCTI = codigoCTI;
    }

    public String getSegmento() {
        return segmento;
    }

    public void setSegmento(String segmento) {
        this.segmento = segmento;
    }

    public String getNivel() {
        return nivel;
    }

    public void setNivel(String nivel) {
        this.nivel = nivel;
    }

    public Double getFaixaFaturamento() {
        return faixaFaturamento;
    }

    public void setFaixaFaturamento(Double faixaFaturamento) {
        this.faixaFaturamento = faixaFaturamento;
    }
}