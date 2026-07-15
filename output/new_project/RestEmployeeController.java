package com.demo.controller;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.demo.service.EmployeeService;
import com.demo.model.Employee;

@RestController
@RequestMapping("/employees")
public class RestEmployeeController {

    @Autowired
    private EmployeeService employeeService;

    /**
     * Tüm çalışanları döndürmek için endpoint.
     * @return Tüm çalışanların listesi
     */
    @GetMapping
    public ResponseEntity<List<Employee>> getAllEmployees() {
        return ResponseEntity.ok(employeeService.getAllEmployees());
    }

    /**
     * Belirli bir çalışanı ID'si ile almak için endpoint.
     * @param id Çalışanın ID'si
     * @return Belirli çalışanın bilgisi
     */
    @GetMapping("/{id}")
    public ResponseEntity<Employee> getEmployeeById(@PathVariable Long id) {
        Employee employee = employeeService.getEmployeeById(id);
        if (employee != null) {
            return ResponseEntity.ok(employee);
        } else {
            return ResponseEntity.notFound().build();
        }
    }
}