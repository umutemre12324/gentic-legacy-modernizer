package main.config;

import java.util.ArrayList;
import java.util.List;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import restapi.com.demo.controller.Employee;


@Configuration
public class appConfig {

@Bean    
public List<Employee> employeeList() {
   
     
     List<Employee> employees = new ArrayList<>();
     employees.add(new Employee("1", "will", "doe"));
     employees.add(new Employee("2", "sarah", "sea"));
     employees.add(new Employee("3", "david", "joe")); 
     employees.add(new Employee("4", "marry", "poe"));

     return employees;
 
  }
}