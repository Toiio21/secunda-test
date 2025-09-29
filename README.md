# Справочник Организаций API

REST API приложения для справочника Организаций, Зданий и Деятельностей.

## Описание

Приложение предоставляет REST API для управления справочником организаций с поддержкой:

- **Организации** - карточки организаций с названием, телефонами, зданием и видами деятельности
- **Здания** - информация о зданиях с адресом и географическими координатами
- **Деятельности** - древовидная классификация видов деятельности (до 3 уровней вложенности)

## Технологический стек

- **FastAPI** - веб-фреймворк для создания API
- **SQLAlchemy** - ORM для работы с базой данных
- **Alembic** - миграции базы данных
- **PostgreSQL** - основная база данных
- **Pydantic** - валидация данных
- **Docker** - контейнеризация

## Функционал API

### Основные возможности

1. **Организации**

   - Получение списка всех организаций
   - Получение информации об организации по ID
   - Создание новых организаций
   - Поиск организаций по названию

2. **Поиск по зданиям**

   - Список всех организаций в конкретном здании

3. **Поиск по деятельности**

   - Список организаций по виду деятельности (включая дочерние)

4. **Географический поиск**

   - Поиск организаций в заданном радиусе от точки
   - Поиск организаций в прямоугольной области

5. **Справочники**
   - Список всех зданий
   - Список всех деятельностей

## Разворачивание

### Требования

- Docker и Docker Compose
- Python 3.11+ (для локальной разработки)

### Быстрый старт с Docker

1. **Клонируйте репозиторий**

   ```bash
   git clone <repository-url>
   cd secunda-test
   ```

2. **Запустите приложение**

   ```bash
   docker-compose up -d
   ```

3. **Проверьте работу**
   - API доступно по адресу: http://localhost:8000
   - Swagger UI: http://localhost:8000/docs
   - ReDoc: http://localhost:8000/redoc

### Локальная разработка

1. **Создайте виртуальное окружение**

   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate  # Windows
   ```

2. **Установите зависимости**

   ```bash
   pip install -r requirements.txt
   ```

3. **Настройте базу данных**

   - Установите PostgreSQL
   - Создайте базу данных `organizations_db`
   - Обновите `DATABASE_URL` в файле `.env`

4. **Запустите миграции**

   ```bash
   alembic upgrade head
   ```

5. **Заполните тестовыми данными**

   ```bash
   python seed_data.py
   ```

6. **Запустите приложение**
   ```bash
   uvicorn main:app --reload
   ```

## Конфигурация

### Переменные окружения

- `DATABASE_URL` - URL подключения к базе данных
- `API_KEY` - API ключ для аутентификации

### Пример .env файла

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/organizations_db
API_KEY=your-secret-api-key-here
```

## Использование API

### Аутентификация

Все API endpoints требуют аутентификации через Bearer токен:

```bash
curl -H "Authorization: Bearer your-secret-api-key-here" \
     http://localhost:8000/api/v1/organizations
```

### Примеры запросов

1. **Получить список организаций**

   ```bash
   curl -H "Authorization: Bearer your-secret-api-key-here" \
        http://localhost:8000/api/v1/organizations
   ```

2. **Поиск организаций по зданию**

   ```bash
   curl -H "Authorization: Bearer your-secret-api-key-here" \
        http://localhost:8000/api/v1/organizations/by-building/1
   ```

3. **Поиск организаций по деятельности**

   ```bash
   curl -H "Authorization: Bearer your-secret-api-key-here" \
        http://localhost:8000/api/v1/organizations/by-activity/1
   ```

4. **Географический поиск (радиус)**

   ```bash
   curl -X POST \
        -H "Authorization: Bearer your-secret-api-key-here" \
        -H "Content-Type: application/json" \
        -d '{"latitude": 55.7558, "longitude": 37.6176, "radius": 5.0}' \
        http://localhost:8000/api/v1/organizations/by-location
   ```

5. **Поиск по названию**
   ```bash
   curl -H "Authorization: Bearer your-secret-api-key-here" \
        "http://localhost:8000/api/v1/organizations/search/name?name=Рога"
   ```

## Структура проекта

```
secunda-test/
├── alembic/                 # Миграции базы данных
├── api.py                   # API endpoints
├── auth.py                  # Аутентификация
├── database.py              # Настройка базы данных
├── main.py                  # Главный файл приложения
├── models.py                # SQLAlchemy модели
├── schemas.py               # Pydantic схемы
├── seed_data.py             # Тестовые данные
├── requirements.txt         # Python зависимости
├── Dockerfile              # Docker образ
├── docker-compose.yml      # Docker Compose конфигурация
├── alembic.ini             # Конфигурация Alembic
└── README.md               # Документация
```

## API Endpoints

### Организации

- `GET /api/v1/organizations` - Список всех организаций
- `GET /api/v1/organizations/{id}` - Информация об организации
- `POST /api/v1/organizations` - Создание организации
- `GET /api/v1/organizations/by-building/{building_id}` - Организации в здании
- `GET /api/v1/organizations/by-activity/{activity_id}` - Организации по деятельности
- `POST /api/v1/organizations/by-location` - Географический поиск
- `GET /api/v1/organizations/search/name` - Поиск по названию

### Справочники

- `GET /api/v1/buildings` - Список зданий
- `GET /api/v1/activities` - Список деятельностей

## Тестовые данные

Приложение поставляется с тестовыми данными:

- 4 здания в разных городах
- 12 видов деятельности в древовидной структуре
- 5 организаций с различными видами деятельности
- 8 телефонных номеров

## Разработка

### Добавление новых endpoints

1. Добавьте новый endpoint в `api.py`
2. Создайте соответствующие Pydantic схемы в `schemas.py`
3. Обновите документацию

### Миграции базы данных

1. Внесите изменения в модели в `models.py`
2. Создайте миграцию:
   ```bash
   alembic revision --autogenerate -m "Описание изменений"
   ```
3. Примените миграцию:
   ```bash
   alembic upgrade head
   ```
