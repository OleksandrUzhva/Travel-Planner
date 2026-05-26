# Travel Planner API

**RESTful API для управления проектами путешествий с интеграцией внешнего API для валидации мест**

## 📋 Описание

Travel Planner — это полнофункциональное RESTful API приложение, которое позволяет:
- Создавать и управлять проектами путешествий
- Добавлять места (артефакты) из Art Institute of Chicago API в проекты
- Отслеживать статус посещения мест
- Автоматически рассчитывать статус завершения проекта
- Кэшировать запросы к внешнему API для оптимизации производительности
- Защищать эндпоинты базовой аутентификацией

## 🚀 Быстрый старт

### Вариант 1: Docker (Рекомендуется)

```bash
# Клонируйте репозиторий
git clone <repo>
cd Travel-Planner

# Запустите приложение с помощью docker-compose
docker-compose up --build

# API будет доступен по адресу: http://localhost:8000
```

### Вариант 2: Локальный запуск

```bash
# Создайте виртуальное окружение
python -m venv venv

# Активируйте виртуальное окружение
# На Windows:
venv\Scripts\activate
# На Linux/Mac:
source venv/bin/activate

# Установите зависимости
pip install -r requirements.txt

# Запустите приложение
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📖 API Документация

### Интерактивная документация

После запуска приложения откройте браузер:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Аутентификация

Все эндпоинты защищены базовой аутентификацией (HTTP Basic Auth).

**Доступные учетные данные:**
```
Username: admin
Password: admin_password_123

или

Username: user
Password: user_password_456
```

Используйте эти учетные данные при отправке запросов (используйте параметр `Authorization: Basic <base64_encoded_credentials>`).

## 🔌 Эндпоинты

### Projects (Проекты)

#### Создать проект
```http
POST /projects
Content-Type: application/json
Authorization: Basic <credentials>

{
  "name": "Европа 2024",
  "description": "Летний отпуск в Европе",
  "start_date": "2024-06-01T00:00:00",
  "places": [
    {
      "external_id": "12345",
      "notes": "Обязательно к посещению",
      "visited": false
    }
  ]
}
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "Европа 2024",
  "description": "Летний отпуск в Европе",
  "start_date": "2024-06-01T00:00:00",
  "completed": false,
  "places": [
    {
      "id": 1,
      "project_id": 1,
      "external_id": "12345",
      "title": "Artwork Title",
      "image_url": "https://...",
      "visited": false,
      "notes": "Обязательно к посещению",
      "created_at": "2024-05-26T10:30:00",
      "updated_at": "2024-05-26T10:30:00"
    }
  ],
  "created_at": "2024-05-26T10:30:00",
  "updated_at": "2024-05-26T10:30:00"
}
```

#### Получить все проекты (с пагинацией)
```http
GET /projects?limit=10&offset=0
Authorization: Basic <credentials>
```

**Response (200 OK):**
```json
{
  "items": [
    {
      "id": 1,
      "name": "Европа 2024",
      "description": "Летний отпуск в Европе",
      "start_date": "2024-06-01T00:00:00",
      "completed": false,
      "places_count": 5,
      "created_at": "2024-05-26T10:30:00",
      "updated_at": "2024-05-26T10:30:00"
    }
  ],
  "total": 1,
  "limit": 10,
  "offset": 0,
  "has_more": false
}
```

#### Получить проект по ID
```http
GET /projects/{project_id}
Authorization: Basic <credentials>
```

#### Обновить проект
```http
PUT /projects/{project_id}
Content-Type: application/json
Authorization: Basic <credentials>

{
  "name": "Европа 2024 - Обновлено",
  "description": "Новое описание"
}
```

#### Удалить проект
```http
DELETE /projects/{project_id}
Authorization: Basic <credentials>
```

⚠️ **Ограничение:** Проект можно удалить только если ни одно место не отмечено как посещенное.

---

### Places (Места)

#### Добавить место в проект
```http
POST /projects/{project_id}/places
Content-Type: application/json
Authorization: Basic <credentials>

{
  "external_id": "12345",
  "notes": "Прекрасный музей",
  "visited": false
}
```

**Ограничения:**
- Максимум 10 мест на проект
- `external_id` должен существовать в Art Institute API
- Дублирование `external_id` в одном проекте запрещено

#### Получить все места в проекте (с пагинацией)
```http
GET /projects/{project_id}/places?limit=10&offset=0
Authorization: Basic <credentials>
```

#### Получить место по ID
```http
GET /projects/{project_id}/places/{place_id}
Authorization: Basic <credentials>
```

#### Обновить место
```http
PUT /projects/{project_id}/places/{place_id}
Content-Type: application/json
Authorization: Basic <credentials>

{
  "notes": "Обновленные заметки",
  "visited": true
}
```

**Функция:** Когда все места проекта отмечены как посещенные, статус проекта автоматически меняется на `completed: true`.

#### Удалить место
```http
DELETE /projects/{project_id}/places/{place_id}
Authorization: Basic <credentials>
```

## 🛠 Технологический стек

- **FastAPI** — современный веб-фреймворк для Python
- **SQLAlchemy** — ORM для работы с базой данных
- **SQLite** — встроенная легковесная база данных
- **Pydantic** — валидация данных
- **httpx** — асинхронный HTTP клиент
- **Uvicorn** — ASGI веб-сервер
- **Docker** — контейнеризация приложения

## 📁 Структура проекта

```
Travel-Planner/
├── main.py                # Точка входа приложения
├── models.py              # SQLAlchemy модели
├── schemas.py             # Pydantic схемы валидации
├── database.py            # Конфигурация БД
├── crud.py                # CRUD операции
├── services.py            # Логика работы с внешним API и кэшированием
├── auth.py                # Базовая аутентификация
├── requirements.txt       # Python зависимости
├── Dockerfile             # Docker конфигурация
├── docker-compose.yml     # Docker Compose конфигурация
├── .gitignore             # Git исключения
├── README.md              # Данный файл
└── travel_planner.db      # SQLite база данных (создается автоматически)
```

## 🔐 Безопасность

- **Базовая аутентификация (HTTP Basic Auth)** защищает все эндпоинты
- **Валидация входных данных** через Pydantic
- **Пользовательские обработчики ошибок** с правильными HTTP статус-кодами
- Логирование всех операций для аудита

## 💾 Кэширование

Приложение реализует умное кэширование ответов от Art Institute API:
- **TTL (Time To Live):** 1 час
- **Хранилище:** In-memory (может быть заменено на Redis в продакшене)
- **Автоматическое удаление:** Истекшие кэши удаляются автоматически

## ✅ Валидация и ошибки

### HTTP Статус коды

| Код | Описание |
|-----|---------|
| 200 | Успешный запрос |
| 201 | Успешно создано |
| 204 | Успешно удалено (без содержимого) |
| 400 | Неверные данные или нарушение бизнес-логики |
| 401 | Неавторизовано (неверные учетные данные) |
| 404 | Ресурс не найден |

### Примеры ошибок

```json
{
  "detail": "Maximum 10 places per project reached",
  "status_code": 400
}
```

```json
{
  "detail": "Place with external_id '99999' not found in external API",
  "status_code": 400
}
```

```json
{
  "detail": "Cannot delete project with visited places",
  "status_code": 400
}
```

## 🧪 Тестирование

### Использование curl

```bash
# Создать проект
curl -X POST http://localhost:8000/projects \
  -H "Content-Type: application/json" \
  -u "admin:admin_password_123" \
  -d '{
    "name": "Мой проект",
    "description": "Тестовое описание"
  }'

# Получить все проекты
curl -X GET "http://localhost:8000/projects?limit=10&offset=0" \
  -u "admin:admin_password_123"

# Добавить место
curl -X POST http://localhost:8000/projects/1/places \
  -H "Content-Type: application/json" \
  -u "admin:admin_password_123" \
  -d '{
    "external_id": "12345",
    "notes": "Интересное место"
  }'
```

### Использование Python (requests/httpx)

```python
import httpx
from base64 import b64encode

auth = ("admin", "admin_password_123")

# Создать проект
response = httpx.post(
    "http://localhost:8000/projects",
    json={
        "name": "Мой проект",
        "description": "Тестовое описание"
    },
    auth=auth
)
print(response.json())
```

## 📊 Пример рабочего сценария

```bash
# 1. Создать проект
POST /projects
{
  "name": "Тур по Чикаго",
  "start_date": "2024-07-01T00:00:00"
}
# Response: id=1

# 2. Добавить места в проект
POST /projects/1/places
{
  "external_id": "129870",
  "notes": "Обязательно посетить"
}

POST /projects/1/places
{
  "external_id": "106819",
  "notes": "Известный музей"
}

# 3. Просмотреть все места
GET /projects/1/places

# 4. Отметить место как посещенное
PUT /projects/1/places/1
{
  "visited": true,
  "notes": "Посетили! Очень понравилось"
}

# 5. Отметить второе место как посещенное
PUT /projects/1/places/2
{
  "visited": true
}

# 6. Проверить статус проекта
GET /projects/1
# Ответ будет иметь completed: true
```

