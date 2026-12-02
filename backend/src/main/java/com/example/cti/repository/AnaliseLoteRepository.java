package com.example.cti.repository;

import com.example.cti.model.AnaliseLote;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AnaliseLoteRepository extends JpaRepository<AnaliseLote, Long> {
    java.util.Optional<AnaliseLote> findTopByOrderByGeradoEmDesc();
}
