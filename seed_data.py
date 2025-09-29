from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Building, Activity, Organization, Phone


def get_or_create_building(db: Session, address: str, latitude: float, longitude: float) -> Building:
    building = db.query(Building).filter(Building.address == address).first()
    if building:
        return building
    building = Building(address=address, latitude=latitude, longitude=longitude)
    db.add(building)
    db.flush()
    return building


def get_or_create_phone(db: Session, number: str) -> Phone:
    phone = db.query(Phone).filter(Phone.number == number).first()
    if phone:
        return phone
    phone = Phone(number=number)
    db.add(phone)
    db.flush()
    return phone


def get_or_create_activity(db: Session, name: str, parent: Activity | None, level: int) -> Activity:
    query = db.query(Activity).filter(Activity.name == name)
    if parent is None:
        query = query.filter(Activity.parent_id.is_(None))
    else:
        query = query.filter(Activity.parent_id == parent.id)
    activity = query.first()
    if activity:
        return activity
    activity = Activity(name=name, parent_id=parent.id if parent else None, level=level)
    db.add(activity)
    db.flush()
    return activity


def get_or_create_organization(db: Session, name: str, building: Building) -> Organization:
    organization = db.query(Organization).filter(Organization.name == name).first()
    if organization:
        return organization
    organization = Organization(name=name, building_id=building.id)
    db.add(organization)
    db.flush()
    return organization


def create_test_data():
    # Создаем все таблицы
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        # Здания (идемпотентно по адресу)
        buildings_specs = [
            ("г. Москва, ул. Ленина 1, офис 3", 55.7558, 37.6176),
            ("г. Москва, ул. Блюхера, 32/1", 55.7600, 37.6200),
            ("г. Санкт-Петербург, Невский проспект, 28", 59.9311, 30.3609),
            ("г. Екатеринбург, ул. Малышева, 5", 56.8431, 60.6454),
        ]
        buildings_by_address: dict[str, Building] = {}
        for addr, lat, lng in buildings_specs:
            b = get_or_create_building(db, addr, lat, lng)
            buildings_by_address[addr] = b
        db.commit()

        # Деятельности (идемпотентно по паре name+parent)
        # строим по уровням, ссылаясь на родителя по имени
        activities_by_name: dict[str, Activity] = {}

        # уровень 0
        for name in ["Еда", "Автомобили", "Одежда"]:
            act = get_or_create_activity(db, name=name, parent=None, level=0)
            activities_by_name[name] = act
        db.commit()

        # уровень 1
        for name in ["Мясная продукция", "Молочная продукция", "Хлебобулочные изделия"]:
            act = get_or_create_activity(db, name=name, parent=activities_by_name["Еда"], level=1)
            activities_by_name[name] = act
        for name in ["Грузовые", "Легковые"]:
            act = get_or_create_activity(db, name=name, parent=activities_by_name["Автомобили"], level=1)
            activities_by_name[name] = act
        for name in ["Мужская одежда", "Женская одежда"]:
            act = get_or_create_activity(db, name=name, parent=activities_by_name["Одежда"], level=1)
            activities_by_name[name] = act
        db.commit()

        # уровень 2
        for name in ["Запчасти", "Аксессуары"]:
            act = get_or_create_activity(db, name=name, parent=activities_by_name["Легковые"], level=2)
            activities_by_name[name] = act
        db.commit()

        # Телефоны (идемпотентно по номеру)
        phone_numbers = [
            "2-222-222",
            "3-333-333",
            "8-923-666-13-13",
            "8-495-123-45-67",
            "8-812-987-65-43",
            "8-343-555-77-99",
            "8-800-123-45-67",
            "8-495-999-88-77",
        ]
        phones_by_number: dict[str, Phone] = {}
        for num in phone_numbers:
            p = get_or_create_phone(db, num)
            phones_by_number[num] = p
        db.commit()

        # Организации (идемпотентно по названию) + связи без дублей
        org_specs = [
            {
                "name": "ООО \"Рога и Копыта\"",
                "building": buildings_by_address["г. Москва, ул. Ленина 1, офис 3"],
                "phones": ["2-222-222", "3-333-333", "8-923-666-13-13"],
                "activities": ["Мясная продукция", "Молочная продукция"],
            },
            {
                "name": "ИП Иванов А.А.",
                "building": buildings_by_address["г. Москва, ул. Блюхера, 32/1"],
                "phones": ["8-495-123-45-67"],
                "activities": ["Хлебобулочные изделия"],
            },
            {
                "name": "ЗАО \"АвтоМир\"",
                "building": buildings_by_address["г. Москва, ул. Ленина 1, офис 3"],
                "phones": ["8-812-987-65-43", "8-343-555-77-99"],
                "activities": ["Грузовые", "Легковые", "Запчасти", "Аксессуары"],
            },
            {
                "name": "ООО \"Модный дом\"",
                "building": buildings_by_address["г. Санкт-Петербург, Невский проспект, 28"],
                "phones": ["8-800-123-45-67"],
                "activities": ["Мужская одежда", "Женская одежда"],
            },
            {
                "name": "ИП Петров С.С.",
                "building": buildings_by_address["г. Екатеринбург, ул. Малышева, 5"],
                "phones": ["8-495-999-88-77"],
                "activities": ["Еда", "Мясная продукция"],
            },
        ]

        for spec in org_specs:
            org = get_or_create_organization(db, name=spec["name"], building=spec["building"])

            # Связываем телефоны, избегая дублей
            current_phone_ids = {ph.id for ph in org.phones}
            for num in spec["phones"]:
                ph = phones_by_number[num]
                if ph.id not in current_phone_ids:
                    org.phones.append(ph)

            # Связываем деятельности, избегая дублей
            current_activity_ids = {ac.id for ac in org.activities}
            for act_name in spec["activities"]:
                ac = activities_by_name[act_name]
                if ac.id not in current_activity_ids:
                    org.activities.append(ac)

        db.commit()
        print("Тестовые данные успешно созданы (идемпотентно)!")

    except Exception as e:
        print(f"Ошибка при создании тестовых данных: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    create_test_data()

