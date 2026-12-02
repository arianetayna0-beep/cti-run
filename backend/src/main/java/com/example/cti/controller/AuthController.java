package com.example.cti.controller;

import com.example.cti.dto.AuthenticationDTO;
import com.example.cti.dto.LoginResponseDTO;
import com.example.cti.model.User;
import com.example.cti.repository.UserRepository;
import com.example.cti.security.TokenService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/auth")
public class AuthController {

    private final AuthenticationManager authenticationManager;
    private final TokenService tokenService;
    private final UserRepository repository;
    private final PasswordEncoder passwordEncoder;

    public AuthController(AuthenticationManager authenticationManager,
                          TokenService tokenService,
                          UserRepository repository,
                          PasswordEncoder passwordEncoder) {
        this.authenticationManager = authenticationManager;
        this.tokenService = tokenService;
        this.repository = repository;
        this.passwordEncoder = passwordEncoder;
    }

    @PostMapping("/register")
    public ResponseEntity<Void> register(@RequestBody AuthenticationDTO dto) {
        if (dto.email() == null || dto.email().isBlank()
                || dto.password() == null || dto.password().isBlank()) {
            return ResponseEntity.badRequest().build();                    // 400
        }
        String email = dto.email().trim().toLowerCase();
        if (repository.findByEmail(email) != null) {
            return ResponseEntity.status(HttpStatus.CONFLICT).build();     // 409: e-mail já existe
        }
        User user = new User();
        user.setName(dto.name() == null ? null : dto.name().trim());
        user.setEmail(email);
        user.setPassword(passwordEncoder.encode(dto.password()));          // salva o HASH, nunca a senha pura
        repository.save(user);
        return ResponseEntity.status(HttpStatus.CREATED).build();          // 201
    }

    @PostMapping("/login")
    public ResponseEntity<LoginResponseDTO> login(@RequestBody AuthenticationDTO dto) {
        if (dto == null || dto.email() == null || dto.email().isBlank()
                || dto.password() == null || dto.password().isBlank()) {
            return ResponseEntity.badRequest().build();
        }
        try {
            var credenciais = new UsernamePasswordAuthenticationToken(
                    dto.email().trim().toLowerCase(), dto.password());
            var auth = authenticationManager.authenticate(credenciais);    // confere com o hash
            var user = (User) auth.getPrincipal();
            return ResponseEntity.ok(new LoginResponseDTO(tokenService.generateToken(user)));
        } catch (AuthenticationException e) {
            return ResponseEntity.status(HttpStatus.UNAUTHORIZED).build(); // 401: e-mail ou senha errados
        }
    }

    @GetMapping("/me")                                                     // rota PROTEGIDA: só com token válido
    public ResponseEntity<Map<String, Object>> me(@AuthenticationPrincipal User user) {
        return ResponseEntity.ok(Map.of(
                "id", user.getId(),
                "email", user.getEmail(),
                "name", user.getName() == null ? "" : user.getName()));  // nunca devolve a senha
    }
}
