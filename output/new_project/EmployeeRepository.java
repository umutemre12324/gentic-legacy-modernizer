package com.demo.repository;

import org.springframework.stereotype.Repository;
import com.demo.model.Employee;

import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class EmployeeRepository {

    private List<Employee> employees = new ArrayList<>();

    public EmployeeRepository() {
        // Initialize the list with sample data
        employees.add(new Employee(1, "Will", "Doe"));
        employees.add(new Employee(2, "Sarah", "Sea"));
        employees.add(new Employee(3, "David", "Joe"));
        employees.add(new Employee(4, "Mary", "Poe"));
    }

    public List<Employee> findAll() {
        // Return the list of all employees
        return employees;
    }

    public Optional<Employee> findById(int id) {
        // Find an employee by ID
        return employees.stream()
                .filter(employee -> employee.getId() == id)
                .findFirst();
    }
}