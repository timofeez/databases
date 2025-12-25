from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session
import models
import schemas


def commit_or_rollback(db: Session) -> None:
    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

def get_client(db: Session, client_id: int) -> Optional[models.Client]:
    return db.query(models.Client).filter(models.Client.id == client_id).first()

def get_clients(db: Session, skip: int = 0, limit: int = 10000) -> List[models.Client]:
    return db.query(models.Client).order_by(models.Client.id.asc()).offset(skip).limit(limit).all()

def create_client(db: Session, client: schemas.ClientCreate) -> models.Client:
    db_client = models.Client(**client.model_dump())
    db.add(db_client)
    commit_or_rollback(db)
    db.refresh(db_client)
    return db_client

def update_client(db: Session, client_id: int, client: schemas.ClientUpdate) -> Optional[models.Client]:
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client:
        update_data = client.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_client, field, value)
        commit_or_rollback(db)
        db.refresh(db_client)
    return db_client

def delete_client(db: Session, client_id: int) -> bool:
    db_client = db.query(models.Client).filter(models.Client.id == client_id).first()
    if db_client:
        db.delete(db_client)
        commit_or_rollback(db)
        return True
    return False

def get_technician(db: Session, technician_id: int) -> Optional[models.Technician]:
    return db.query(models.Technician).filter(models.Technician.id == technician_id).first()

def get_technicians(db: Session, skip: int = 0, limit: int = 100) -> List[models.Technician]:
    return db.query(models.Technician).order_by(models.Technician.id.asc()).offset(skip).limit(limit).all()

def create_technician(db: Session, technician: schemas.TechnicianCreate) -> models.Technician:
    db_technician = models.Technician(**technician.model_dump())
    db.add(db_technician)
    commit_or_rollback(db)
    db.refresh(db_technician)
    return db_technician

def update_technician(db: Session, technician_id: int, technician: schemas.TechnicianUpdate) -> Optional[models.Technician]:
    db_technician = db.query(models.Technician).filter(models.Technician.id == technician_id).first()
    if db_technician:
        update_data = technician.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_technician, field, value)
        commit_or_rollback(db)
        db.refresh(db_technician)
    return db_technician

def delete_technician(db: Session, technician_id: int) -> bool:
    db_technician = db.query(models.Technician).filter(models.Technician.id == technician_id).first()
    if db_technician:
        db.delete(db_technician)
        commit_or_rollback(db)
        return True
    return False

def get_instrument(db: Session, instrument_id: int) -> Optional[models.Instrument]:
    return db.query(models.Instrument).filter(models.Instrument.id == instrument_id).first()

def get_instruments(db: Session, skip: int = 0, limit: int = 100, client_id: int | None = None) -> List[models.Instrument]:
    q = db.query(models.Instrument)
    if client_id is not None:
        q = q.filter(models.Instrument.client_id == client_id)
    return q.order_by(models.Instrument.id.asc()).offset(skip).limit(limit).all()

def get_instruments_by_client(db: Session, client_id: int) -> List[models.Instrument]:
    return db.query(models.Instrument).filter(models.Instrument.client_id == client_id).all()

def create_instrument(db: Session, instrument: schemas.InstrumentCreate) -> models.Instrument:
    db_instrument = models.Instrument(**instrument.model_dump())
    db.add(db_instrument)
    commit_or_rollback(db)
    db.refresh(db_instrument)
    return db_instrument

def update_instrument(db: Session, instrument_id: int, instrument: schemas.InstrumentUpdate) -> Optional[models.Instrument]:
    db_instrument = db.query(models.Instrument).filter(models.Instrument.id == instrument_id).first()
    if db_instrument:
        update_data = instrument.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_instrument, field, value)
        commit_or_rollback(db)
        db.refresh(db_instrument)
    return db_instrument

def delete_instrument(db: Session, instrument_id: int) -> bool:
    db_instrument = db.query(models.Instrument).filter(models.Instrument.id == instrument_id).first()
    if db_instrument:
        db.delete(db_instrument)
        commit_or_rollback(db)
        return True
    return False

def get_repair_order(db: Session, order_id: int) -> Optional[models.RepairOrder]:
    return db.query(models.RepairOrder).filter(models.RepairOrder.id == order_id).first()

def get_repair_orders(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    status: str | None = None,
    instrument_id: int | None = None,
    technician_id: int | None = None,
) -> List[models.RepairOrder]:
    q = db.query(models.RepairOrder)
    if status is not None:
        q = q.filter(models.RepairOrder.status == status)
    if instrument_id is not None:
        q = q.filter(models.RepairOrder.instrument_id == instrument_id)
    if technician_id is not None:
        q = q.filter(models.RepairOrder.technician_id == technician_id)
    return q.order_by(models.RepairOrder.id.asc()).offset(skip).limit(limit).all()

def create_repair_order(db: Session, order: schemas.RepairOrderCreate) -> models.RepairOrder:
    db_order = models.RepairOrder(**order.model_dump())
    db.add(db_order)
    commit_or_rollback(db)
    db.refresh(db_order)
    return db_order

def update_repair_order(db: Session, order_id: int, order: schemas.RepairOrderUpdate) -> Optional[models.RepairOrder]:
    db_order = db.query(models.RepairOrder).filter(models.RepairOrder.id == order_id).first()
    if db_order:
        update_data = order.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_order, field, value)
        commit_or_rollback(db)
        db.refresh(db_order)
    return db_order

def delete_repair_order(db: Session, order_id: int) -> bool:
    db_order = db.query(models.RepairOrder).filter(models.RepairOrder.id == order_id).first()
    if db_order:
        db.delete(db_order)
        commit_or_rollback(db)
        return True
    return False

def get_inspection_report(db: Session, report_id: int) -> Optional[models.InspectionReport]:
    return db.query(models.InspectionReport).filter(models.InspectionReport.id == report_id).first()

def get_inspection_reports(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    order_id: int | None = None,
    technician_id: int | None = None,
) -> List[models.InspectionReport]:
    q = db.query(models.InspectionReport)
    if order_id is not None:
        q = q.filter(models.InspectionReport.repair_order_id == order_id)
    if technician_id is not None:
        q = q.filter(models.InspectionReport.technician_id == technician_id)
    return q.order_by(models.InspectionReport.id.asc()).offset(skip).limit(limit).all()

def get_inspection_reports_by_order(db: Session, order_id: int) -> List[models.InspectionReport]:
    return db.query(models.InspectionReport).filter(models.InspectionReport.repair_order_id == order_id).all()

def create_inspection_report(db: Session, report: schemas.InspectionReportCreate) -> models.InspectionReport:
    db_report = models.InspectionReport(**report.model_dump())
    db.add(db_report)
    commit_or_rollback(db)
    db.refresh(db_report)
    return db_report

def update_inspection_report(db: Session, report_id: int, report: schemas.InspectionReportUpdate) -> Optional[models.InspectionReport]:
    db_report = db.query(models.InspectionReport).filter(models.InspectionReport.id == report_id).first()
    if db_report:
        update_data = report.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_report, field, value)
        commit_or_rollback(db)
        db.refresh(db_report)
    return db_report

def delete_inspection_report(db: Session, report_id: int) -> bool:
    db_report = db.query(models.InspectionReport).filter(models.InspectionReport.id == report_id).first()
    if db_report:
        db.delete(db_report)
        commit_or_rollback(db)
        return True
    return False

def get_repair_task(db: Session, task_id: int) -> Optional[models.RepairTask]:
    return db.query(models.RepairTask).filter(models.RepairTask.id == task_id).first()

def get_repair_tasks(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    order_id: int | None = None,
    technician_id: int | None = None,
) -> List[models.RepairTask]:
    q = db.query(models.RepairTask)
    if order_id is not None:
        q = q.filter(models.RepairTask.repair_order_id == order_id)
    if technician_id is not None:
        q = q.filter(models.RepairTask.technician_id == technician_id)
    return q.order_by(models.RepairTask.id.asc()).offset(skip).limit(limit).all()

def get_repair_tasks_by_order(db: Session, order_id: int) -> List[models.RepairTask]:
    return db.query(models.RepairTask).filter(models.RepairTask.repair_order_id == order_id).all()

def create_repair_task(db: Session, task: schemas.RepairTaskCreate) -> models.RepairTask:
    db_task = models.RepairTask(**task.model_dump())
    db.add(db_task)
    commit_or_rollback(db)
    db.refresh(db_task)
    return db_task

def update_repair_task(db: Session, task_id: int, task: schemas.RepairTaskUpdate) -> Optional[models.RepairTask]:
    db_task = db.query(models.RepairTask).filter(models.RepairTask.id == task_id).first()
    if db_task:
        update_data = task.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_task, field, value)
        commit_or_rollback(db)
        db.refresh(db_task)
    return db_task

def delete_repair_task(db: Session, task_id: int) -> bool:
    db_task = db.query(models.RepairTask).filter(models.RepairTask.id == task_id).first()
    if db_task:
        db.delete(db_task)
        commit_or_rollback(db)
        return True
    return False

def get_part(db: Session, part_id: int) -> Optional[models.Part]:
    return db.query(models.Part).filter(models.Part.id == part_id).first()

def get_parts(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    low_stock: bool = False,
) -> List[models.Part]:
    q = db.query(models.Part)
    if category is not None:
        q = q.filter(models.Part.category == category)
    if low_stock:
        q = q.filter(models.Part.quantity_in_stock <= models.Part.min_stock_level)
    return q.order_by(models.Part.id.asc()).offset(skip).limit(limit).all()

def create_part(db: Session, part: schemas.PartCreate) -> models.Part:
    db_part = models.Part(**part.model_dump())
    db.add(db_part)
    commit_or_rollback(db)
    db.refresh(db_part)
    return db_part

def update_part(db: Session, part_id: int, part: schemas.PartUpdate) -> Optional[models.Part]:
    db_part = db.query(models.Part).filter(models.Part.id == part_id).first()
    if db_part:
        update_data = part.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_part, field, value)
        commit_or_rollback(db)
        db.refresh(db_part)
    return db_part

def delete_part(db: Session, part_id: int) -> bool:
    db_part = db.query(models.Part).filter(models.Part.id == part_id).first()
    if db_part:
        db.delete(db_part)
        commit_or_rollback(db)
        return True
    return False

def get_part_usage(db: Session, usage_id: int) -> Optional[models.PartUsage]:
    return db.query(models.PartUsage).filter(models.PartUsage.id == usage_id).first()

def get_part_usages(db: Session, skip: int = 0, limit: int = 100, task_id: int | None = None) -> List[models.PartUsage]:
    q = db.query(models.PartUsage)
    if task_id is not None:
        q = q.filter(models.PartUsage.repair_task_id == task_id)
    return q.order_by(models.PartUsage.id.asc()).offset(skip).limit(limit).all()

def get_part_usages_by_task(db: Session, task_id: int) -> List[models.PartUsage]:
    return db.query(models.PartUsage).filter(models.PartUsage.repair_task_id == task_id).all()

def create_part_usage(db: Session, usage: schemas.PartUsageCreate) -> models.PartUsage:
    db_usage = models.PartUsage(**usage.model_dump())
    db.add(db_usage)
    commit_or_rollback(db)
    db.refresh(db_usage)
    return db_usage

def update_part_usage(db: Session, usage_id: int, usage: schemas.PartUsageUpdate) -> Optional[models.PartUsage]:
    db_usage = db.query(models.PartUsage).filter(models.PartUsage.id == usage_id).first()
    if db_usage:
        update_data = usage.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_usage, field, value)
        commit_or_rollback(db)
        db.refresh(db_usage)
    return db_usage

def delete_part_usage(db: Session, usage_id: int) -> bool:
    db_usage = db.query(models.PartUsage).filter(models.PartUsage.id == usage_id).first()
    if db_usage:
        db.delete(db_usage)
        commit_or_rollback(db)
        return True
    return False

def get_repair_history_item(db: Session, history_id: int) -> Optional[models.RepairHistory]:
    return db.query(models.RepairHistory).filter(models.RepairHistory.id == history_id).first()

def get_repair_history(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    instrument_id: int | None = None,
    repair_order_id: int | None = None,
) -> List[models.RepairHistory]:
    q = db.query(models.RepairHistory)
    if instrument_id is not None:
        q = q.filter(models.RepairHistory.instrument_id == instrument_id)
    if repair_order_id is not None:
        q = q.filter(models.RepairHistory.repair_order_id == repair_order_id)
    return q.order_by(models.RepairHistory.id.asc()).offset(skip).limit(limit).all()

def get_repair_history_by_instrument(db: Session, instrument_id: int) -> List[models.RepairHistory]:
    return db.query(models.RepairHistory).filter(models.RepairHistory.instrument_id == instrument_id).all()

def create_repair_history(db: Session, history: schemas.RepairHistoryCreate) -> models.RepairHistory:
    db_history = models.RepairHistory(**history.model_dump())
    db.add(db_history)
    commit_or_rollback(db)
    db.refresh(db_history)
    return db_history

def update_repair_history(db: Session, history_id: int, history: schemas.RepairHistoryUpdate) -> Optional[models.RepairHistory]:
    db_history = db.query(models.RepairHistory).filter(models.RepairHistory.id == history_id).first()
    if db_history:
        update_data = history.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_history, field, value)
        commit_or_rollback(db)
        db.refresh(db_history)
    return db_history

def delete_repair_history(db: Session, history_id: int) -> bool:
    db_history = db.query(models.RepairHistory).filter(models.RepairHistory.id == history_id).first()
    if db_history:
        db.delete(db_history)
        commit_or_rollback(db)
        return True
    return False


def get_user_by_username(db: Session, username: str) -> Optional[models.AppUser]:
    return db.query(models.AppUser).filter(models.AppUser.username == username).first()

def get_user(db: Session, user_id: int) -> Optional[models.AppUser]:
    return db.query(models.AppUser).filter(models.AppUser.id == user_id).first()

def get_users(db: Session, skip: int = 0, limit: int = 100, role: str | None = None) -> List[models.AppUser]:
    q = db.query(models.AppUser)
    if role is not None:
        q = q.filter(models.AppUser.role == role)
    return q.order_by(models.AppUser.id.asc()).offset(skip).limit(limit).all()


def create_user(db: Session, user: models.AppUser) -> models.AppUser:
    db.add(user)
    commit_or_rollback(db)
    db.refresh(user)
    return user


def set_user_active(db: Session, user_id: int, is_active: bool) -> Optional[models.AppUser]:
    obj = db.query(models.AppUser).filter(models.AppUser.id == user_id).first()
    if not obj:
        return None
    obj.is_active = is_active
    commit_or_rollback(db)
    db.refresh(obj)
    return obj


def delete_user(db: Session, user_id: int) -> bool:
    obj = db.query(models.AppUser).filter(models.AppUser.id == user_id).first()
    if not obj:
        return False
    db.delete(obj)
    commit_or_rollback(db)
    return True


