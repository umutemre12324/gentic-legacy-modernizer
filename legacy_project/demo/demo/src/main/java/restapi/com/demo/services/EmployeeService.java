package restapi.com.demo.services;

import java.util.List;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

import restapi.com.demo.model.Employee;
import restapi.com.demo.repository.EmployeeRepository;


@Service
public class EmployeeService {
    
    @Autowired
    private EmployeeRepository employeeRepository;


    public List<Employee> getAllEmployees() {
     
        

        
        // Implement the logic to retrieve all employees from the repository
        return employeeRepository.getAllEmployeeList(); // Placeholder return statement
    }
    
    public Employee getEmployeeBYıD(String id){
        return employeeRepository.getEmployeeById(id);
    }

    public List<Employee> getEmployeeWithParams(String firstName, String lastName) {
        
        return employeeRepository.getEmployeeWithParams(firstName, lastName);
    }

    public Employee postEmployee(Employee employee) {
    return employeeRepository.save(employee);
    
    }
      
    public boolean deleteEmployee(String id) {
        return employeeRepository.deleteEmployee(id);
    }

    public Employee updateEmployee(String id, Employee updatedEmployee) {
        return employeeRepository.updateEmployee(id, updatedEmployee);
    }


}
