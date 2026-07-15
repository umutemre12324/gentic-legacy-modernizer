package restapi.com.demo.controller;

import java.util.List;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import restapi.com.demo.model.Employee;
import restapi.com.demo.services.EmployeeService;



@RequestMapping("/rest/api/employee") //  localhost:8080/api/employee gibi bir endpoint  oluşturmak için kullanılır. ortak kök ekler.
@RestController
public class RestEmployeeController {
    @Autowired
    private EmployeeService employeeService;  

    @GetMapping(path = "/employees")
    public List<Employee> getAllEmployees() {
        return employeeService.getAllEmployees();
    }
    
    
    public String getMethodName(@RequestParam String param) {
        return new String();
    }
    
    
    @GetMapping("/Employee-list/{id}")
     public Employee getEmployeeById(@PathVariable(name="id", required=true) String id) {
    return employeeService.getEmployeeBYıD(id);
    
}
    
    
    @GetMapping(path="employee-list-with-params")
    public List<Employee> getEmployeeWithParams(@RequestParam(name="firstName",required=false) String name, 
                                                @RequestParam(name="lastName",required=false) String lastName) {

        
        return employeeService.getEmployeeWithParams(name, lastName);
    }
   
    @PostMapping("post-employee")
    public Employee postEmployee(@RequestBody Employee employee) {
    return employeeService.postEmployee(employee);
}
    
    @DeleteMapping(path="/delete-employee/{id}")
    public boolean deleteEmployee(@PathVariable(name = "id") String id) {
        return employeeService.deleteEmployee(id);
    }

    
   @PutMapping("/update-employee/{id}")
    public Employee updateEmployee(
        @PathVariable("id") String id,
        @RequestBody Employee updatedEmployee) {

    return employeeService.updateEmployee(id, updatedEmployee);
    }

}
