package com.demo.model;

import lombok.Data;

@Data
public class UpdateEmployeeRequest {
    private Long id;
    private String firstName;
    private String lastName;
}