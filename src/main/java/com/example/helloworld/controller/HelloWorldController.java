package com.example.helloworld.controller;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HelloWorldController {

    // Simulated Security Breach: Hardcoded AWS Credentials
    private static final String AWS_SECRET_ACCESS_KEY = "wJalrXUtnFEMI/K8MDENG/bPxRfiCYEXAMPLEKEY";
    private static final String AWS_ACCESS_KEY_ID = "AKIAIOSFODNN8EXAMPLE";
    

    @GetMapping("/hello")
    public String sendGreetings() {
        return "Hello, World!";
    }
}
