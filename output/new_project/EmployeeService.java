package com.demo.services;

import org.springframework.stereotype.Service;
import java.util.ArrayList;
import java.util.List;

@Service
public class EmployeeService {
    private List<Employee> employees = new ArrayList<>();

    public EmployeeService() {
        // Initialize employee list with sample data
        employees.add(new Employee(1, "Will", "Doe"));
        employees.add(new Employee(2, "Sarah", "Sea"));
        employees.add(new Employee(3, "David", "Joe"));
        employees.add(new Employee(4, "Mary", "Poe"));
    }

    public List<Employee> getAllEmployees() {
        return employees;
    }

    public Employee getEmployeeById(int id) {
        return employees.stream()
                .filter(employee -> employee.getId() == id)
                .findFirst()
                .orElse(null);
    }
}