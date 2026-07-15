# Demo REST API

Bu proje, Spring Boot ile yazılmış basit bir Employee REST API'sidir.

## Teknolojiler
- Java 21
- Spring Boot
- Spring Web MVC
- Lombok

## Proje Yapısı
- `controller` : HTTP endpoint'leri
- `service` : iş mantığı
- `repository` : verileri saklama ve yönetme
- `model` : Employee modeli

## Çalıştırma
```bash
cd demo
./mvnw spring-boot:run
```

## API Endpoint'leri

### Tüm çalışanları listele
```http
GET /rest/api/employee/employees
```

### ID'ye göre çalışan getir
```http
GET /rest/api/employee/Employee-list/{id}
```

### Parametre ile çalışan ara
```http
GET /rest/api/employee/employee-list-with-params?firstName=John
GET /rest/api/employee/employee-list-with-params?lastName=Smith
```

### Yeni çalışan ekle
```http
POST /rest/api/employee/post-employee
Content-Type: application/json

{
  "id": "10",
  "firstName": "Ali",
  "lastName": "Yılmaz"
}
```

### Çalışan sil
```http
DELETE /rest/api/employee/delete-employee/{id}
```

### Çalışan güncelle
```http
PUT /rest/api/employee/update-employee/{id}
Content-Type: application/json

{
  "id": "1",
  "firstName": "Updated",
  "lastName": "Name"
}
```

## Notlar
- Bu proje şu an için hafif bir bellek tabanlı repository yapısı kullanmaktadır.
- Veriler uygulama başladığında örnek olarak yüklenir.
