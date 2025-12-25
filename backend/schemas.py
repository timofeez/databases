from pydantic import BaseModel, EmailStr, constr, conint
from typing import Optional
from datetime import date, datetime
from decimal import Decimal
from enum import Enum

PhoneStr = constr(pattern=r'^[0-9+()\-\s]{7,20}$')
NameStr = constr(min_length=2, strip_whitespace=True)

class RepairOrderStatus(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"

class RepairOrderPriority(str, Enum):
    low = "low"
    normal = "normal"
    high = "high"

class RepairTaskStatus(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"

class InspectionSeverity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"

class TechnicianStatus(str, Enum):
    active = "active"
    inactive = "inactive"

class ClientBase(BaseModel):
    full_name: NameStr
    phone: PhoneStr
    email: Optional[str] = None
    address: Optional[str] = None

class ClientCreate(ClientBase):
    pass

class ClientUpdate(BaseModel):
    full_name: Optional[NameStr] = None
    phone: Optional[PhoneStr] = None
    email: Optional[str] = None
    address: Optional[str] = None

class Client(ClientBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class TechnicianBase(BaseModel):
    full_name: NameStr
    phone: PhoneStr
    email: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[conint(ge=0, le=60)] = None
    status: Optional[TechnicianStatus] = TechnicianStatus.active

class TechnicianCreate(TechnicianBase):
    pass

class TechnicianUpdate(BaseModel):
    full_name: Optional[NameStr] = None
    phone: Optional[PhoneStr] = None
    email: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[conint(ge=0, le=60)] = None
    status: Optional[TechnicianStatus] = None

class Technician(TechnicianBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class InstrumentBase(BaseModel):
    client_id: int
    instrument_type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    condition_status: Optional[str] = None
    materials: Optional[str] = None
    notes: Optional[str] = None

class InstrumentCreate(InstrumentBase):
    pass

class InstrumentUpdate(BaseModel):
    client_id: Optional[int] = None
    instrument_type: Optional[str] = None
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    condition_status: Optional[str] = None
    materials: Optional[str] = None
    notes: Optional[str] = None

class Instrument(InstrumentBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class RepairOrderBase(BaseModel):
    instrument_id: int
    technician_id: Optional[int] = None
    order_number: str
    problem_description: str
    status: Optional[RepairOrderStatus] = RepairOrderStatus.pending
    priority: Optional[RepairOrderPriority] = RepairOrderPriority.normal
    estimated_cost: Optional[Decimal] = None
    actual_cost: Optional[Decimal] = None
    start_date: Optional[date] = None
    estimated_completion_date: Optional[date] = None
    actual_completion_date: Optional[date] = None

class RepairOrderCreate(RepairOrderBase):
    pass

class RepairOrderUpdate(BaseModel):
    instrument_id: Optional[int] = None
    technician_id: Optional[int] = None
    order_number: Optional[str] = None
    problem_description: Optional[str] = None
    status: Optional[RepairOrderStatus] = None
    priority: Optional[RepairOrderPriority] = None
    estimated_cost: Optional[Decimal] = None
    actual_cost: Optional[Decimal] = None
    start_date: Optional[date] = None
    estimated_completion_date: Optional[date] = None
    actual_completion_date: Optional[date] = None

class RepairOrder(RepairOrderBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class InspectionReportBase(BaseModel):
    repair_order_id: int
    technician_id: int
    defects_found: str
    recommendations: Optional[str] = None
    estimated_repair_time: Optional[int] = None
    severity: Optional[InspectionSeverity] = None

class InspectionReportCreate(InspectionReportBase):
    pass

class InspectionReportUpdate(BaseModel):
    repair_order_id: Optional[int] = None
    technician_id: Optional[int] = None
    defects_found: Optional[str] = None
    recommendations: Optional[str] = None
    estimated_repair_time: Optional[int] = None
    severity: Optional[InspectionSeverity] = None

class InspectionReport(InspectionReportBase):
    id: int
    inspection_date: datetime
    
    class Config:
        from_attributes = True

class RepairTaskBase(BaseModel):
    repair_order_id: int
    technician_id: int
    task_name: str
    task_type: Optional[str] = None
    description: Optional[str] = None
    status: Optional[RepairTaskStatus] = RepairTaskStatus.pending
    labor_cost: Optional[Decimal] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class RepairTaskCreate(RepairTaskBase):
    pass

class RepairTaskUpdate(BaseModel):
    repair_order_id: Optional[int] = None
    technician_id: Optional[int] = None
    task_name: Optional[str] = None
    task_type: Optional[str] = None
    description: Optional[str] = None
    status: Optional[RepairTaskStatus] = None
    labor_cost: Optional[Decimal] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class RepairTask(RepairTaskBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

class PartBase(BaseModel):
    part_name: str
    part_number: Optional[str] = None
    category: Optional[str] = None
    supplier: Optional[str] = None
    purchase_price: Optional[Decimal] = None
    selling_price: Optional[Decimal] = None
    quantity_in_stock: Optional[int] = 0
    min_stock_level: Optional[int] = 0
    unit: Optional[str] = None

class PartCreate(PartBase):
    pass

class PartUpdate(BaseModel):
    part_name: Optional[str] = None
    part_number: Optional[str] = None
    category: Optional[str] = None
    supplier: Optional[str] = None
    purchase_price: Optional[Decimal] = None
    selling_price: Optional[Decimal] = None
    quantity_in_stock: Optional[int] = None
    min_stock_level: Optional[int] = None
    unit: Optional[str] = None

class Part(PartBase):
    id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PartUsageBase(BaseModel):
    repair_task_id: int
    part_id: int
    quantity_used: int
    unit_cost: Optional[Decimal] = None

class PartUsageCreate(PartUsageBase):
    pass

class PartUsageUpdate(BaseModel):
    repair_task_id: Optional[int] = None
    part_id: Optional[int] = None
    quantity_used: Optional[int] = None
    unit_cost: Optional[Decimal] = None

class PartUsage(PartUsageBase):
    id: int
    usage_date: datetime
    
    class Config:
        from_attributes = True

class RepairHistoryBase(BaseModel):
    instrument_id: int
    repair_order_id: Optional[int] = None
    operation_type: str
    operation_description: str
    performed_by: Optional[int] = None
    cost: Optional[Decimal] = None

class RepairHistoryCreate(RepairHistoryBase):
    pass

class RepairHistoryUpdate(BaseModel):
    instrument_id: Optional[int] = None
    repair_order_id: Optional[int] = None
    operation_type: Optional[str] = None
    operation_description: Optional[str] = None
    performed_by: Optional[int] = None
    cost: Optional[Decimal] = None

class RepairHistory(RepairHistoryBase):
    id: int
    operation_date: datetime
    
    class Config:
        from_attributes = True


class UserBase(BaseModel):
    username: str
    email: Optional[EmailStr] = None


class UserCreate(UserBase):
    password: Optional[str] = None
    role: str
    client_id: Optional[int] = None
    technician_id: Optional[int] = None
    is_active: bool = True


class ClientWithUserCreate(BaseModel):
    full_name: NameStr
    phone: PhoneStr
    email: Optional[str] = None
    address: Optional[str] = None
    create_user: bool = False
    username: Optional[str] = None
    password: Optional[str] = None


class User(UserBase):
    id: int
    role: str
    client_id: Optional[int] = None
    technician_id: Optional[int] = None
    is_active: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class UsePartsItem(BaseModel):
    part_id: int
    quantity: int


class UsePartsInTaskRequest(BaseModel):
    task_id: int
    parts: list[UsePartsItem]


class ClientContactsUpdate(BaseModel):
    phone: Optional[PhoneStr] = None
    email: Optional[str] = None
    address: Optional[str] = None


class InstrumentRegisterRequest(BaseModel):
    instrument_type: str
    brand: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    condition_status: Optional[str] = None
    materials: Optional[str] = None
    notes: Optional[str] = None


class RepairOrderCreateRequest(BaseModel):
    instrument_id: int
    problem_description: str
    priority: Optional[RepairOrderPriority] = RepairOrderPriority.normal


class AssignTechnicianRequest(BaseModel):
    technician_id: Optional[int] = None  # если не задано — автоназначение


class RepairTaskCreateRequest(BaseModel):
    task_name: str
    task_type: Optional[str] = None
    description: Optional[str] = None
    labor_cost: Optional[Decimal] = None


class InspectionCreateRequest(BaseModel):
    defects_found: str
    recommendations: Optional[str] = None
    estimated_repair_time: Optional[int] = None
    severity: Optional[InspectionSeverity] = None


class UsePartsRequest(BaseModel):
    parts: list[UsePartsItem]


