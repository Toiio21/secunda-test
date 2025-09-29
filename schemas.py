from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

# Схемы для телефонов
class PhoneBase(BaseModel):
    number: str = Field(..., description="Номер телефона")

class PhoneCreate(PhoneBase):
    pass

class Phone(PhoneBase):
    id: int
    
    class Config:
        from_attributes = True

# Схемы для зданий
class BuildingBase(BaseModel):
    address: str = Field(..., description="Адрес здания")
    latitude: float = Field(..., description="Широта")
    longitude: float = Field(..., description="Долгота")

class BuildingCreate(BuildingBase):
    pass

class Building(BuildingBase):
    id: int
    
    class Config:
        from_attributes = True

# Схемы для деятельностей
class ActivityBase(BaseModel):
    name: str = Field(..., description="Название деятельности")
    parent_id: Optional[int] = Field(None, description="ID родительской деятельности")
    level: int = Field(..., description="Уровень вложенности (0-2)")

class ActivityCreate(ActivityBase):
    pass

class Activity(ActivityBase):
    id: int
    children: List['Activity'] = []
    
    class Config:
        from_attributes = True

# Схемы для организаций
class OrganizationBase(BaseModel):
    name: str = Field(..., description="Название организации")
    building_id: int = Field(..., description="ID здания")

class OrganizationCreate(OrganizationBase):
    phone_ids: List[int] = Field(..., description="Список ID телефонов")
    activity_ids: List[int] = Field(..., description="Список ID деятельностей")

class Organization(OrganizationBase):
    id: int
    building: Building
    phones: List[Phone] = []
    activities: List[Activity] = []
    
    class Config:
        from_attributes = True

# Схемы для поиска
class OrganizationSearch(BaseModel):
    name: Optional[str] = Field(None, description="Поиск по названию организации")

class OrganizationByBuilding(BaseModel):
    building_id: int = Field(..., description="ID здания")

class OrganizationByActivity(BaseModel):
    activity_id: int = Field(..., description="ID деятельности")

class OrganizationByLocation(BaseModel):
    latitude: float = Field(..., description="Широта центра поиска")
    longitude: float = Field(..., description="Долгота центра поиска")
    radius: Optional[float] = Field(None, description="Радиус поиска в км")
    min_lat: Optional[float] = Field(None, description="Минимальная широта для прямоугольной области")
    max_lat: Optional[float] = Field(None, description="Максимальная широта для прямоугольной области")
    min_lng: Optional[float] = Field(None, description="Минимальная долгота для прямоугольной области")
    max_lng: Optional[float] = Field(None, description="Максимальная долгота для прямоугольной области")

# Схемы для ответов
class OrganizationListResponse(BaseModel):
    organizations: List[Organization]
    total: int

class BuildingListResponse(BaseModel):
    buildings: List[Building]
    total: int

class ActivityListResponse(BaseModel):
    activities: List[Activity]
    total: int

# Обновляем forward references
Activity.model_rebuild()

