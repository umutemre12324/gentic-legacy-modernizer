package restapi.com.demo.repository;

import java.util.ArrayList;
import java.util.List;

import org.springframework.stereotype.Repository;

import jakarta.annotation.PostConstruct;
import restapi.com.demo.model.Employee;



@Repository
public class EmployeeRepository {


    private final List<Employee> employeeList = new ArrayList<>();

    
    @PostConstruct
    public void init() {
        // Örnek veriler — ihtiyaca göre güncelleyebilirsiniz
        employeeList.add(new Employee("1", "John", "Doe"));
        employeeList.add(new Employee("2", "Jane", "Smith"));
        employeeList.add(new Employee("3", "Mary", "Done"));
        employeeList.add(new Employee("4", "Sadie", "Lane"));
        employeeList.add(new Employee("5", "Will", "Poe"));
        employeeList.add(new Employee("6", "Abraham", "Cain"));
        employeeList.add(new Employee("7", "Sarah", "Toe"));
        employeeList.add(new Employee("8", "Katie", "Joe"));
        employeeList.add(new Employee("9", "Tina", "Eve"));
    }

    public List<Employee> getAllEmployeeList(){
        return employeeList;
    }

    public Employee getEmployeeById(String id) {
        Employee employeeFound = null;
        for(Employee employee: employeeList){
            if(id.equals(employee.getId())){

                employeeFound = employee;
                break;
        
                
            }
        }
        return employeeFound;
    }

    public List<Employee> getEmployeeWithParams(String firstName, String lastName){
        
        List <Employee> filteredEmployees = new ArrayList<>();
        if(firstName == null && lastName == null){
            return employeeList;
        }
        
          
        for(Employee employee: employeeList){
           
            if(firstName != null && lastName != null){
                if(employee.getFirstName().equalsIgnoreCase(firstName) && employee.getLastName().equalsIgnoreCase(lastName)){
                    filteredEmployees.add(employee);
                }
            }
            if(firstName != null && lastName == null){
                if(employee.getFirstName().equalsIgnoreCase(firstName)){
                    filteredEmployees.add(employee);
                }
            }
            if(firstName == null && lastName != null){
                if(employee.getLastName().equalsIgnoreCase(lastName)){
                    filteredEmployees.add(employee);
                }
            }
        }

          

        return filteredEmployees;
    }

       public Employee save(Employee employee) {
        employeeList.add(employee);
        return employee;


    }



    public boolean deleteEmployee(String id) {
        Employee employeeToDelete = null;
        for (Employee employee : employeeList) {
            if (id.equals(employee.getId())) {
                
                employeeToDelete = employee;
                break;
                
            }
        }

        if(employeeToDelete == null){
            return false;
            
        }
       employeeList.remove(employeeToDelete);
       return true;
    }


    public Employee updateEmployee(String id, Employee updatedEmployee){


        for(Employee employee: employeeList){
            if(id.equals(employee.getId())){
                
                employee.setFirstName(updatedEmployee.getFirstName());
                employee.setLastName(updatedEmployee.getLastName());
                return employee;
            }

        }
        return null;
    }
}
    