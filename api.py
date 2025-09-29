from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, func
from typing import List, Optional
import math

from database import get_db
from models import Organization, Building, Activity, Phone
from schemas import (
    Organization as OrganizationSchema,
    OrganizationCreate,
    OrganizationListResponse,
    Building as BuildingSchema,
    BuildingListResponse,
    Activity as ActivitySchema,
    ActivityListResponse,
    OrganizationByBuilding,
    OrganizationByActivity,
    OrganizationByLocation,
    OrganizationSearch
)
from auth import verify_api_key

router = APIRouter()

# Вспомогательные функции для работы с деятельностями
def get_activity_with_children(db: Session, activity_id: int) -> List[int]:
    """Получить ID деятельности и всех её дочерних деятельностей"""
    activity_ids = [activity_id]
    
    # Получаем все дочерние деятельности рекурсивно
    def get_children(parent_id: int):
        children = db.query(Activity).filter(Activity.parent_id == parent_id).all()
        for child in children:
            activity_ids.append(child.id)
            get_children(child.id)
    
    get_children(activity_id)
    return activity_ids

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Вычислить расстояние между двумя точками в километрах (формула гаверсинуса)"""
    R = 6371  # Радиус Земли в километрах
    
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    
    a = (math.sin(dlat/2) * math.sin(dlat/2) + 
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * 
         math.sin(dlon/2) * math.sin(dlon/2))
    
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    distance = R * c
    
    return distance

# API endpoints

@router.get("/organizations", response_model=OrganizationListResponse)
async def get_organizations(
    skip: int = Query(0, ge=0, description="Количество записей для пропуска"),
    limit: int = Query(100, ge=1, le=1000, description="Максимальное количество записей"),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех организаций"""
    organizations = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    ).offset(skip).limit(limit).all()
    
    total = db.query(Organization).count()
    
    return OrganizationListResponse(organizations=organizations, total=total)

@router.get("/organizations/{organization_id}", response_model=OrganizationSchema)
async def get_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить информацию об организации по ID"""
    organization = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    ).filter(Organization.id == organization_id).first()
    
    if not organization:
        raise HTTPException(status_code=404, detail="Организация не найдена")
    
    return organization

@router.get("/organizations/by-building/{building_id}", response_model=OrganizationListResponse)
async def get_organizations_by_building(
    building_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список организаций в конкретном здании"""
    organizations = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    ).filter(Organization.building_id == building_id).offset(skip).limit(limit).all()
    
    total = db.query(Organization).filter(Organization.building_id == building_id).count()
    
    return OrganizationListResponse(organizations=organizations, total=total)

@router.get("/organizations/by-activity/{activity_id}", response_model=OrganizationListResponse)
async def get_organizations_by_activity(
    activity_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список организаций по виду деятельности (включая дочерние)"""
    # Получаем ID деятельности и всех её дочерних
    activity_ids = get_activity_with_children(db, activity_id)
    
    organizations = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    ).join(Organization.activities).filter(
        Activity.id.in_(activity_ids)
    ).offset(skip).limit(limit).all()
    
    total = db.query(Organization).join(Organization.activities).filter(
        Activity.id.in_(activity_ids)
    ).count()
    
    return OrganizationListResponse(organizations=organizations, total=total)

@router.post("/organizations/by-location", response_model=OrganizationListResponse)
async def get_organizations_by_location(
    location: OrganizationByLocation,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить организации в заданном радиусе или прямоугольной области"""
    query = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    )
    
    if location.radius:
        # Поиск по радиусу
        organizations = query.all()
        filtered_organizations = []
        
        for org in organizations:
            distance = calculate_distance(
                location.latitude, location.longitude,
                org.building.latitude, org.building.longitude
            )
            if distance <= location.radius:
                filtered_organizations.append(org)
        
        # Применяем пагинацию
        total = len(filtered_organizations)
        filtered_organizations = filtered_organizations[skip:skip+limit]
        
    elif (location.min_lat and location.max_lat and 
          location.min_lng and location.max_lng):
        # Поиск по прямоугольной области
        query = query.join(Building).filter(
            and_(
                Building.latitude >= location.min_lat,
                Building.latitude <= location.max_lat,
                Building.longitude >= location.min_lng,
                Building.longitude <= location.max_lng
            )
        )
        
        organizations = query.offset(skip).limit(limit).all()
        total = query.count()
        filtered_organizations = organizations
        
    else:
        raise HTTPException(
            status_code=400, 
            detail="Необходимо указать либо радиус, либо границы прямоугольной области"
        )
    
    return OrganizationListResponse(organizations=filtered_organizations, total=total)

@router.get("/organizations/search/name", response_model=OrganizationListResponse)
async def search_organizations_by_name(
    name: str = Query(..., description="Название для поиска"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Поиск организаций по названию"""
    organizations = db.query(Organization).options(
        joinedload(Organization.building),
        joinedload(Organization.phones),
        joinedload(Organization.activities)
    ).filter(Organization.name.ilike(f"%{name}%")).offset(skip).limit(limit).all()
    
    total = db.query(Organization).filter(Organization.name.ilike(f"%{name}%")).count()
    
    return OrganizationListResponse(organizations=organizations, total=total)

@router.get("/buildings", response_model=BuildingListResponse)
async def get_buildings(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех зданий"""
    buildings = db.query(Building).offset(skip).limit(limit).all()
    total = db.query(Building).count()
    
    return BuildingListResponse(buildings=buildings, total=total)

@router.get("/activities", response_model=ActivityListResponse)
async def get_activities(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Получить список всех деятельностей"""
    activities = db.query(Activity).options(
        joinedload(Activity.children)
    ).filter(Activity.parent_id.is_(None)).offset(skip).limit(limit).all()
    
    total = db.query(Activity).count()
    
    return ActivityListResponse(activities=activities, total=total)

@router.post("/organizations", response_model=OrganizationSchema)
async def create_organization(
    organization: OrganizationCreate,
    db: Session = Depends(get_db),
    api_key: str = Depends(verify_api_key)
):
    """Создать новую организацию"""
    # Проверяем существование здания
    building = db.query(Building).filter(Building.id == organization.building_id).first()
    if not building:
        raise HTTPException(status_code=404, detail="Здание не найдено")
    
    # Проверяем существование телефонов
    phones = db.query(Phone).filter(Phone.id.in_(organization.phone_ids)).all()
    if len(phones) != len(organization.phone_ids):
        raise HTTPException(status_code=404, detail="Один или несколько телефонов не найдены")
    
    # Проверяем существование деятельностей
    activities = db.query(Activity).filter(Activity.id.in_(organization.activity_ids)).all()
    if len(activities) != len(organization.activity_ids):
        raise HTTPException(status_code=404, detail="Одна или несколько деятельностей не найдены")
    
    # Создаем организацию
    db_organization = Organization(
        name=organization.name,
        building_id=organization.building_id
    )
    db.add(db_organization)
    db.flush()  # Получаем ID
    
    # Добавляем телефоны и деятельности
    db_organization.phones = phones
    db_organization.activities = activities
    
    db.commit()
    db.refresh(db_organization)
    
    return db_organization
