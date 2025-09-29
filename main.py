from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import router

# Создаем приложение FastAPI
app = FastAPI(
    title="Справочник Организаций API",
    description="""
    REST API приложения для справочника Организаций, Зданий и Деятельностей.
    
    ## Функционал
    
    * **Организации** - управление карточками организаций
    * **Здания** - информация о зданиях с географическими координатами
    * **Деятельности** - древовидная классификация видов деятельности (до 3 уровней)
    
    ## Аутентификация
    
    Все API endpoints требуют аутентификации через Bearer токен.
    Используйте API ключ в заголовке Authorization: Bearer your-api-key
    
    ## Основные возможности
    
    * Получение списка всех организаций
    * Поиск организаций по зданию
    * Поиск организаций по виду деятельности (включая дочерние)
    * Поиск организаций по географическому расположению (радиус или прямоугольная область)
    * Поиск организаций по названию
    * Получение информации об организации по ID
    * Создание новых организаций
    * Получение списка зданий и деятельностей
    """,
    version="1.0.0",
    contact={
        "name": "API Support",
        "email": "support@example.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене следует ограничить домены
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключаем роутер API
app.include_router(router, prefix="/api/v1", tags=["API"])

@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": "Добро пожаловать в API справочника организаций",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }

@app.get("/health")
async def health_check():
    """Проверка состояния приложения"""
    return {"status": "healthy", "message": "API работает корректно"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

