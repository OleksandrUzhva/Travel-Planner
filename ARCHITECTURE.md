# Architecture Overview - Travel Planner API

## 📐 System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                          CLIENT APPLICATIONS                         │
│  (Browser, Mobile App, REST Client, cURL, Postman, etc.)            │
└────────────────────────────────┬────────────────────────────────────┘
                                 │
                                 │ HTTP Requests
                                 │ Basic Auth
                                 ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    FASTAPI APPLICATION LAYER                        │
├─────────────────────────────────────────────────────────────────────┤
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  HTTP Routers                                                │  │
│  │  ├─ POST   /projects                  (Create Project)      │  │
│  │  ├─ GET    /projects                  (List Projects)       │  │
│  │  ├─ GET    /projects/{id}             (Get Project)         │  │
│  │  ├─ PUT    /projects/{id}             (Update Project)      │  │
│  │  ├─ DELETE /projects/{id}             (Delete Project)      │  │
│  │  ├─ POST   /projects/{id}/places      (Add Place)           │  │
│  │  ├─ GET    /projects/{id}/places      (List Places)         │  │
│  │  ├─ GET    /projects/{id}/places/{id} (Get Place)           │  │
│  │  ├─ PUT    /projects/{id}/places/{id} (Update Place)        │  │
│  │  └─ DELETE /projects/{id}/places/{id} (Delete Place)        │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                 ▼                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Authentication Module (auth.py)                             │  │
│  │  └─ verify_credentials (Basic Auth)                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                 ▼                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Request Validation (schemas.py - Pydantic)                 │  │
│  │  ├─ ProjectCreate/Update                                    │  │
│  │  ├─ PlaceCreate/Update                                      │  │
│  │  └─ Response Models                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                 ▼                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Business Logic Layer (crud.py)                             │  │
│  │  ├─ ProjectCRUD                                             │  │
│  │  │  ├─ create_project()                                     │  │
│  │  │  ├─ get_project()                                        │  │
│  │  │  ├─ get_projects()                                       │  │
│  │  │  ├─ update_project()                                     │  │
│  │  │  ├─ delete_project()                                     │  │
│  │  │  └─ update_project_completion_status()                  │  │
│  │  └─ PlaceCRUD                                               │  │
│  │     ├─ add_place_to_project()                              │  │
│  │     ├─ get_place()                                          │  │
│  │     ├─ get_places()                                         │  │
│  │     ├─ update_place()                                       │  │
│  │     └─ delete_place()                                       │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                 ▼                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  External API Service (services.py)                         │  │
│  │  ├─ ExternalAPIService                                      │  │
│  │  │  ├─ validate_artwork_exists()                           │  │
│  │  │  ├─ extract_artwork_info()                              │  │
│  │  │  └─ _is_cache_valid()                                   │  │
│  │  └─ Cache Management (In-Memory)                            │  │
│  │     ├─ CACHE_TTL = 3600 seconds                            │  │
│  │     └─ Auto-expiry                                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────┬────────────────────────────────────┘
                                 │
                    ┌────────────┴─────────────┐
                    │                          │
                    ▼                          ▼
    ┌──────────────────────────┐   ┌────────────────────────────┐
    │  SQLAlchemy ORM Layer    │   │  External API Service      │
    │  (models.py, db config)  │   │  (Art Institute API)       │
    │                          │   │                            │
    │  ├─ Project Model        │   │  GET /api/v1/artworks/    │
    │  ├─ Place Model          │   │  validate external_id      │
    │  └─ Relationships        │   │  fetch artwork metadata    │
    └──────────────┬───────────┘   └────────────────────────────┘
                    │
                    ▼
    ┌──────────────────────────┐
    │  SQLite Database         │
    │  (travel_planner.db)     │
    │                          │
    │  ├─ projects table       │
    │  │  ├─ id (PK)           │
    │  │  ├─ name              │
    │  │  ├─ description       │
    │  │  ├─ start_date        │
    │  │  ├─ completed         │
    │  │  └─ timestamps        │
    │  │                       │
    │  └─ places table         │
    │     ├─ id (PK)           │
    │     ├─ project_id (FK)   │
    │     ├─ external_id       │
    │     ├─ title             │
    │     ├─ image_url         │
    │     ├─ visited           │
    │     ├─ notes             │
    │     └─ timestamps        │
    └──────────────────────────┘
```

## 🔄 Data Flow

### Создание проекта с местами:

```
1. POST /projects
   └─ Request validation (Pydantic)
      └─ authenticate (Basic Auth)
         └─ ProjectCRUD.create_project()
            ├─ Create Project instance
            ├─ For each place:
            │  ├─ ExternalAPIService.validate_artwork_exists()
            │  │  ├─ Check cache
            │  │  └─ If miss: Call external API + cache result
            │  ├─ Check max 10 places limit
            │  ├─ Check for duplicate external_id
            │  ├─ Extract artwork metadata
            │  └─ Create Place instance
            ├─ Save to database
            └─ Return ProjectResponse
```

### Отметить место как посещенное:

```
1. PUT /projects/{id}/places/{id}
   └─ Request validation
      └─ Authenticate
         └─ PlaceCRUD.update_place()
            ├─ Find place in database
            ├─ Update visited status
            ├─ Save to database
            └─ ProjectCRUD.update_project_completion_status()
               ├─ Check if all places visited
               ├─ Update project.completed flag
               └─ Save to database
```

## 🔐 Security Layers

```
┌─────────────────┐
│ HTTP Request    │
└────────┬────────┘
         │
         ▼
┌──────────────────────────────┐
│ Basic Authentication Check   │
│ (verify_credentials)         │
│ ├─ Extract credentials       │
│ ├─ Compare with hardcoded    │
│ └─ Raise 401 if invalid      │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│ Request Validation           │
│ (Pydantic Schemas)           │
│ ├─ Type checking             │
│ ├─ Field constraints         │
│ ├─ String length validation  │
│ └─ Raise 400 if invalid      │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│ Business Logic Validation    │
│ ├─ Check resource exists     │
│ ├─ Enforce business rules    │
│ ├─ Check constraints         │
│ └─ Raise 400/404 if invalid  │
└────────┬─────────────────────┘
         │
         ▼
┌──────────────────────────────┐
│ Database Operation           │
│ ├─ Execute transaction       │
│ ├─ Commit or rollback        │
│ └─ Log operation             │
└──────────────────────────────┘
```

## 💾 Database Schema

```sql
-- Projects table
CREATE TABLE projects (
    id INTEGER PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    description TEXT,
    start_date DATETIME,
    completed BOOLEAN DEFAULT FALSE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Places table
CREATE TABLE places (
    id INTEGER PRIMARY KEY,
    project_id INTEGER NOT NULL,
    external_id VARCHAR(255) NOT NULL,
    title VARCHAR(255),
    image_url VARCHAR(512),
    visited BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id)
);

-- Indexes for performance
CREATE INDEX idx_projects_name ON projects(name);
CREATE INDEX idx_places_project_id ON places(project_id);
```

## 🚀 Deployment Architecture

```
┌────────────────────────────────────────────────────┐
│           Docker Container Environment             │
├────────────────────────────────────────────────────┤
│                                                    │
│  ┌──────────────────────────────────────────────┐ │
│  │ Python 3.11 Base Image                       │ │
│  └──────────────────────────────────────────────┘ │
│                      ▼                             │
│  ┌──────────────────────────────────────────────┐ │
│  │ Installed Dependencies (requirements.txt)    │ │
│  │ ├─ FastAPI                                   │ │
│  │ ├─ Uvicorn                                   │ │
│  │ ├─ SQLAlchemy                                │ │
│  │ ├─ Pydantic                                  │ │
│  │ └─ httpx                                     │ │
│  └──────────────────────────────────────────────┘ │
│                      ▼                             │
│  ┌──────────────────────────────────────────────┐ │
│  │ Application Code Copied                      │ │
│  │ ├─ All .py files                             │ │
│  │ └─ Static files (if any)                     │ │
│  └──────────────────────────────────────────────┘ │
│                      ▼                             │
│  ┌──────────────────────────────────────────────┐ │
│  │ Uvicorn Server                               │ │
│  │ ├─ Host: 0.0.0.0                            │ │
│  │ ├─ Port: 8000                                │ │
│  │ └─ Workers: 1 (development)                 │ │
│  └──────────────────────────────────────────────┘ │
│                      ▼                             │
│  ┌──────────────────────────────────────────────┐ │
│  │ Health Check                                 │ │
│  │ └─ Periodic requests to / endpoint           │ │
│  └──────────────────────────────────────────────┘ │
└────────────────────────────────────────────────────┘
              ▼          ▼              ▼
          ┌─────────────────────┐
          │   Port Mapping      │
          │   Host:8000 →       │
          │   Container:8000    │
          └─────────────────────┘
```

## 📊 Error Handling Flow

```
HTTP Request
    │
    ├─ Syntax Error in JSON?
    │  └─ Return 400: Invalid JSON
    │
    ├─ Pydantic Validation Error?
    │  └─ Return 422: Validation Error
    │
    ├─ Authentication Failed?
    │  └─ Return 401: Unauthorized
    │
    ├─ Resource Not Found?
    │  └─ Return 404: Not Found
    │
    ├─ Business Logic Violation?
    │  └─ Return 400: Bad Request
    │     (e.g., max 10 places, duplicate, visited check)
    │
    ├─ External API Unavailable?
    │  └─ Return 400: External Service Error
    │
    └─ Success?
       └─ Return 200/201/204: Success
```

## 🔄 Cache Management Flow

```
Request for artwork validation
    │
    ├─ Check if external_id in cache?
    │  │
    │  ├─ YES: Is cache still valid (TTL < 3600s)?
    │  │  ├─ YES: Return cached data
    │  │  └─ NO: Remove from cache, continue
    │  │
    │  └─ NO: Continue
    │
    ├─ Call external API (Art Institute)
    │  │
    │  ├─ Status 200: Found
    │  │  ├─ Cache with timestamp
    │  │  └─ Return data
    │  │
    │  ├─ Status 404: Not Found
    │  │  ├─ Cache negative result
    │  │  └─ Return error
    │  │
    │  └─ Status 5xx: API Error
    │     └─ Return error (no cache)
```

## 📈 Scalability Considerations

### Current (Development):
- Single Uvicorn worker
- In-memory cache
- SQLite database
- Basic authentication

### Production-Ready:
```
Recommended improvements:
├─ Multiple Uvicorn workers
├─ Gunicorn with multiple workers
├─ PostgreSQL or MySQL database
├─ Redis for distributed caching
├─ Load balancer (Nginx)
├─ JWT authentication
├─ Rate limiting
├─ API versioning
├─ Monitoring (Prometheus)
└─ Logging (ELK Stack)
```

---

This architecture ensures:
- ✅ Clean separation of concerns
- ✅ Easy testing and maintenance
- ✅ Scalability path
- ✅ Security compliance
- ✅ Performance optimization
