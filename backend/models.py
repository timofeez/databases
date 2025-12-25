from sqlalchemy import Column, Integer, String, Text, Numeric, Date, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

class Client(Base):
    __tablename__ = "client"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(255))
    address = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    instruments = relationship("Instrument", back_populates="client", passive_deletes=True)
    user = relationship("AppUser", back_populates="client", uselist=False, passive_deletes=True)

class Technician(Base):
    __tablename__ = "technician"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50), nullable=False)
    email = Column(String(255))
    specialization = Column(String(255))
    experience_years = Column(Integer)
    status = Column(String(50), default="active")
    created_at = Column(DateTime, server_default=func.now())
    
    repair_orders = relationship("RepairOrder", back_populates="technician")
    inspection_reports = relationship("InspectionReport", back_populates="technician", passive_deletes=True)
    repair_tasks = relationship("RepairTask", back_populates="technician", passive_deletes=True)
    repair_history = relationship("RepairHistory", back_populates="technician")
    user = relationship("AppUser", back_populates="technician", uselist=False, passive_deletes=True)


class AppUser(Base):
    __tablename__ = "app_user"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True)
    password_hash = Column(Text, nullable=True)
    role = Column(String(20), nullable=False, index=True)
    client_id = Column(Integer, ForeignKey("client.id", ondelete="CASCADE"), unique=True)
    technician_id = Column(Integer, ForeignKey("technician.id", ondelete="CASCADE"), unique=True)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, server_default=func.now())
    last_login_at = Column(DateTime)

    client = relationship("Client", back_populates="user")
    technician = relationship("Technician", back_populates="user")

class Instrument(Base):
    __tablename__ = "instrument"
    
    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("client.id", ondelete="CASCADE"), nullable=False)
    instrument_type = Column(String(100), nullable=False)
    brand = Column(String(100))
    model = Column(String(100))
    serial_number = Column(String(100))
    condition_status = Column(String(50))
    materials = Column(Text)
    notes = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    
    client = relationship("Client", back_populates="instruments")
    repair_orders = relationship("RepairOrder", back_populates="instrument", passive_deletes=True)
    repair_history = relationship("RepairHistory", back_populates="instrument", passive_deletes=True)

class RepairOrder(Base):
    __tablename__ = "repair_order"
    
    id = Column(Integer, primary_key=True, index=True)
    instrument_id = Column(Integer, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False)
    technician_id = Column(Integer, ForeignKey("technician.id", ondelete="SET NULL"))
    order_number = Column(String(50), unique=True, nullable=False)
    problem_description = Column(Text, nullable=False)
    status = Column(String(50), default="pending")
    priority = Column(String(20), default="normal")
    estimated_cost = Column(Numeric(10, 2))
    actual_cost = Column(Numeric(10, 2))
    start_date = Column(Date)
    estimated_completion_date = Column(Date)
    actual_completion_date = Column(Date)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    instrument = relationship("Instrument", back_populates="repair_orders")
    technician = relationship("Technician", back_populates="repair_orders")
    inspection_reports = relationship("InspectionReport", back_populates="repair_order", passive_deletes=True)
    repair_tasks = relationship("RepairTask", back_populates="repair_order", passive_deletes=True)
    repair_history = relationship("RepairHistory", back_populates="repair_order")

class InspectionReport(Base):
    __tablename__ = "inspection_report"
    
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_order.id", ondelete="CASCADE"), nullable=False)
    technician_id = Column(Integer, ForeignKey("technician.id", ondelete="CASCADE"), nullable=False)
    inspection_date = Column(DateTime, server_default=func.now())
    defects_found = Column(Text, nullable=False)
    recommendations = Column(Text)
    estimated_repair_time = Column(Integer)
    severity = Column(String(50))
    
    repair_order = relationship("RepairOrder", back_populates="inspection_reports")
    technician = relationship("Technician", back_populates="inspection_reports")

class RepairTask(Base):
    __tablename__ = "repair_task"
    
    id = Column(Integer, primary_key=True, index=True)
    repair_order_id = Column(Integer, ForeignKey("repair_order.id", ondelete="CASCADE"), nullable=False)
    technician_id = Column(Integer, ForeignKey("technician.id", ondelete="CASCADE"), nullable=False)
    task_name = Column(String(255), nullable=False)
    task_type = Column(String(100))
    description = Column(Text)
    status = Column(String(50), default="pending")
    labor_cost = Column(Numeric(10, 2))
    start_time = Column(DateTime)
    end_time = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    
    repair_order = relationship("RepairOrder", back_populates="repair_tasks")
    technician = relationship("Technician", back_populates="repair_tasks")
    part_usages = relationship("PartUsage", back_populates="repair_task", passive_deletes=True)

class Part(Base):
    __tablename__ = "part"
    
    id = Column(Integer, primary_key=True, index=True)
    part_name = Column(String(255), nullable=False)
    part_number = Column(String(100))
    category = Column(String(100))
    supplier = Column(String(255))
    purchase_price = Column(Numeric(10, 2))
    selling_price = Column(Numeric(10, 2))
    quantity_in_stock = Column(Integer, default=0)
    min_stock_level = Column(Integer, default=0)
    unit = Column(String(50))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    part_usages = relationship("PartUsage", back_populates="part", passive_deletes=True)

class PartUsage(Base):
    __tablename__ = "part_usage"
    
    id = Column(Integer, primary_key=True, index=True)
    repair_task_id = Column(Integer, ForeignKey("repair_task.id", ondelete="CASCADE"), nullable=False)
    part_id = Column(Integer, ForeignKey("part.id", ondelete="CASCADE"), nullable=False)
    quantity_used = Column(Integer, nullable=False)
    unit_cost = Column(Numeric(10, 2))
    usage_date = Column(DateTime, server_default=func.now())
    
    repair_task = relationship("RepairTask", back_populates="part_usages")
    part = relationship("Part", back_populates="part_usages")

class RepairHistory(Base):
    __tablename__ = "repair_history"
    
    id = Column(Integer, primary_key=True, index=True)
    instrument_id = Column(Integer, ForeignKey("instrument.id", ondelete="CASCADE"), nullable=False)
    repair_order_id = Column(Integer, ForeignKey("repair_order.id", ondelete="SET NULL"))
    operation_type = Column(String(100), nullable=False)
    operation_description = Column(Text, nullable=False)
    performed_by = Column(Integer, ForeignKey("technician.id", ondelete="SET NULL"))
    operation_date = Column(DateTime, server_default=func.now())
    cost = Column(Numeric(10, 2))
    
    instrument = relationship("Instrument", back_populates="repair_history")
    repair_order = relationship("RepairOrder", back_populates="repair_history")
    technician = relationship("Technician", back_populates="repair_history")

class AuditLog(Base):
    __tablename__ = "audit_log"
    
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String(100), nullable=False)
    record_id = Column(Integer, nullable=False)
    operation_type = Column(String(10), nullable=False)
    old_values = Column(JSON)
    new_values = Column(JSON)
    changed_by = Column(String(255))
    changed_at = Column(DateTime, server_default=func.now())
    ip_address = Column(String(50))
    user_agent = Column(Text)


