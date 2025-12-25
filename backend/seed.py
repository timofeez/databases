import logging
import random
from datetime import datetime, timedelta

from faker import Faker
from sqlalchemy.orm import Session

import models
from database import SessionLocal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

fake = Faker("ru_RU")


def seed_data(db: Session) -> None:

    if db.query(models.Client).count() > 0:
        logger.info("Seed skipped: data already exists.")
        return

    n_clients = 800
    n_technicians = 80
    n_parts = 600
    n_instruments = 1000
    n_orders = 5000

    instrument_types = ["Акустическая гитара", "Электрогитара", "Скрипка", "Саксофон", "Фортепиано", "Бас-гитара"]
    conditions = ["Новый", "Б/У", "Требует ремонта", "В идеале"]
    categories = ["Струны", "Колки", "Лады", "Звукосниматели", "Бридж", "Электроника", "Расходники"]
    specializations = ["Гитары", "Духовые", "Клавишные", "Универсальный мастер", "Смычковые"]

    logger.info("Creating technicians: %s", n_technicians)
    technicians: list[models.Technician] = []
    for _ in range(n_technicians):
        t = models.Technician(
            full_name=fake.name(),
            phone=fake.phone_number(),
            email=fake.email(),
            specialization=random.choice(specializations),
            experience_years=random.randint(0, 60),
            status=random.choice(["active", "active", "active", "inactive"]),
        )
        db.add(t)
        technicians.append(t)
    db.commit()

    logger.info("Creating clients: %s", n_clients)
    clients: list[models.Client] = []
    for _ in range(n_clients):
        c = models.Client(
            full_name=fake.name(),
            phone=fake.phone_number(),
            email=fake.email(),
            address=fake.address(),
        )
        db.add(c)
        clients.append(c)
    db.commit()

    logger.info("Creating parts: %s", n_parts)
    parts: list[models.Part] = []
    for _ in range(n_parts):
        purchase = round(random.uniform(50, 6000), 2)
        p = models.Part(
            part_name=f"{fake.word().capitalize()} {fake.word()}",
            part_number=fake.ean13(),
            category=random.choice(categories),
            supplier=fake.company(),
            purchase_price=purchase,
            selling_price=round(purchase * random.uniform(1.2, 1.8), 2),
            quantity_in_stock=random.randint(50, 400),
            min_stock_level=random.randint(10, 50),
            unit="шт",
        )
        db.add(p)
        parts.append(p)
    db.commit()

    logger.info("Creating instruments: %s", n_instruments)
    instruments: list[models.Instrument] = []
    for _ in range(n_instruments):
        cl = random.choice(clients)
        i = models.Instrument(
            client_id=cl.id,
            instrument_type=random.choice(instrument_types),
            brand=fake.company(),
            model=f"{fake.word().upper()}-{random.randint(100, 999)}",
            serial_number=fake.uuid4()[:10].upper(),
            condition_status=random.choice(conditions),
            materials=fake.word(),
            notes=fake.sentence(),
        )
        db.add(i)
        instruments.append(i)
    db.commit()

    logger.info("Creating app users (admin + linked client/technician users)")
    for i in range(3):
        db.add(models.AppUser(username=f"admin{i+1}", email=f"admin{i+1}@example.com", password_hash=None, role="admin", is_active=True))

    for cl in random.sample(clients, k=min(200, len(clients))):
        db.add(
            models.AppUser(
                username=f"client{cl.id}",
                email=f"client{cl.id}@example.com",
                password_hash=None,
                role="client",
                client_id=cl.id,
                technician_id=None,
                is_active=True,
            )
        )

    for t in random.sample(technicians, k=min(50, len(technicians))):
        db.add(
            models.AppUser(
                username=f"tech{t.id}",
                email=f"tech{t.id}@example.com",
                password_hash=None,
                role="technician",
                client_id=None,
                technician_id=t.id,
                is_active=True,
            )
        )

    db.commit()

    logger.info("Creating repair orders (>= 5000): %s", n_orders)
    start = datetime.utcnow() - timedelta(days=365 * 2)
    batch = 250
    for idx in range(1, n_orders + 1):
        if idx % batch == 1:
            logger.info("Orders batch: %s..%s", idx, min(idx + batch - 1, n_orders))

        created_at = start + timedelta(days=random.randint(0, 730), hours=random.randint(0, 23), minutes=random.randint(0, 59))
        status = random.choice(["completed", "completed", "in_progress", "pending", "cancelled"])
        priority = random.choice(["low", "normal", "high"])

        inst = random.choice(instruments)
        tech = random.choice(technicians) if status != "pending" else None

        order = models.RepairOrder(
            instrument_id=inst.id,
            technician_id=tech.id if tech else None,
            order_number=f"ORD-{idx:06d}",
            problem_description=fake.text(max_nb_chars=120),
            status=status,
            priority=priority,
            estimated_cost=None,
            actual_cost=None,
            start_date=(created_at + timedelta(days=1)).date() if status in {"in_progress", "completed"} else None,
            estimated_completion_date=(created_at + timedelta(days=7)).date(),
            actual_completion_date=(created_at + timedelta(days=random.randint(2, 14))).date() if status == "completed" else None,
            created_at=created_at,
        )
        db.add(order)
        db.flush()

        if tech:
            db.add(
                models.InspectionReport(
                    repair_order_id=order.id,
                    technician_id=tech.id,
                    defects_found=fake.text(max_nb_chars=80),
                    recommendations=fake.text(max_nb_chars=80),
                    estimated_repair_time=random.randint(1, 24),
                    severity=random.choice(["low", "medium", "high"]),
                )
            )

        if tech:
            n_tasks = random.randint(1, 3)
            for _ in range(n_tasks):
                task_status = "completed" if status == "completed" else random.choice(["pending", "in_progress", "completed"])
                task = models.RepairTask(
                    repair_order_id=order.id,
                    technician_id=tech.id,
                    task_name=fake.sentence(nb_words=4),
                    task_type=random.choice(["Ремонт", "Настройка", "Чистка", "Замена"]),
                    description=fake.sentence(),
                    status=task_status,
                    labor_cost=round(random.uniform(200, 6000), 2),
                    start_time=created_at + timedelta(days=1),
                    end_time=(created_at + timedelta(days=1, hours=random.randint(1, 6))) if task_status == "completed" else None,
                )
                db.add(task)
                db.flush()

                for _ in range(random.randint(0, 2)):
                    part = random.choice(parts)
                    qty = random.randint(1, 3)
                    if part.quantity_in_stock < qty + 5:
                        part.quantity_in_stock += 50
                    db.add(
                        models.PartUsage(
                            repair_task_id=task.id,
                            part_id=part.id,
                            quantity_used=qty,
                            unit_cost=part.selling_price,
                        )
                    )

        db.add(
            models.RepairHistory(
                instrument_id=inst.id,
                repair_order_id=order.id,
                operation_type="created",
                operation_description="Order created (seed)",
                performed_by=tech.id if tech else None,
                cost=None,
            )
        )

        if idx % batch == 0:
            db.commit()

    db.commit()
    logger.info("Seeding completed.")


if __name__ == "__main__":
    session = SessionLocal()
    try:
        seed_data(session)
    except Exception as e:
        session.rollback()
        raise
    finally:
        session.close()

