from sqlalchemy import Column, Integer, String, Float, ForeignKey, Table, Text
from sqlalchemy.orm import relationship
from database import Base

# Таблица для связи многие-ко-многим между организациями и телефонами
organization_phones = Table(
    'organization_phones',
    Base.metadata,
    Column('organization_id', Integer, ForeignKey('organizations.id'), primary_key=True),
    Column('phone_id', Integer, ForeignKey('phones.id'), primary_key=True)
)

# Таблица для связи многие-ко-многим между организациями и деятельностями
organization_activities = Table(
    'organization_activities',
    Base.metadata,
    Column('organization_id', Integer, ForeignKey('organizations.id'), primary_key=True),
    Column('activity_id', Integer, ForeignKey('activities.id'), primary_key=True)
)

class Phone(Base):
    __tablename__ = "phones"
    
    id = Column(Integer, primary_key=True, index=True)
    number = Column(String(20), nullable=False, unique=True)
    
    # Связь с организациями
    organizations = relationship("Organization", secondary=organization_phones, back_populates="phones")

class Building(Base):
    __tablename__ = "buildings"
    
    id = Column(Integer, primary_key=True, index=True)
    address = Column(Text, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Связь с организациями
    organizations = relationship("Organization", back_populates="building")

class Activity(Base):
    __tablename__ = "activities"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    parent_id = Column(Integer, ForeignKey('activities.id'), nullable=True)
    level = Column(Integer, default=0)  # Уровень вложенности (0, 1, 2)
    
    # Самоссылка для древовидной структуры
    parent = relationship("Activity", remote_side=[id], back_populates="children")
    children = relationship("Activity", back_populates="parent")
    
    # Связь с организациями
    organizations = relationship("Organization", secondary=organization_activities, back_populates="activities")

class Organization(Base):
    __tablename__ = "organizations"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    building_id = Column(Integer, ForeignKey('buildings.id'), nullable=False)
    
    # Связи
    building = relationship("Building", back_populates="organizations")
    phones = relationship("Phone", secondary=organization_phones, back_populates="organizations")
    activities = relationship("Activity", secondary=organization_activities, back_populates="organizations")

