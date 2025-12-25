from __future__ import annotations

from typing import List
import hashlib

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import get_db

router = APIRouter(prefix="/technicians", tags=["technicians"])


@router.get("", response_model=List[schemas.Technician])
def list_technicians(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_technicians(db, skip=skip, limit=limit)


@router.get("/{technician_id}", response_model=schemas.Technician)
def get_technician(technician_id: int, db: Session = Depends(get_db)):
    obj = crud.get_technician(db, technician_id=technician_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Technician not found")
    return obj


@router.post("", response_model=schemas.Technician, status_code=status.HTTP_201_CREATED)
def create_technician(payload: schemas.TechnicianCreate, db: Session = Depends(get_db)):
    return crud.create_technician(db, payload)


@router.patch("/{technician_id}", response_model=schemas.Technician)
def update_technician_profile(technician_id: int, payload: schemas.TechnicianUpdate, db: Session = Depends(get_db)):
    obj = crud.update_technician(db, technician_id=technician_id, technician=payload)
    if not obj:
        raise HTTPException(status_code=404, detail="Technician not found")
    return obj


@router.post("/{technician_id}/create-user", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user_for_technician(
    technician_id: int,
    username: str,
    password: str,
    email: str = None,
    db: Session = Depends(get_db)
):
    """Создать учётную запись для существующего мастера"""
    tech = crud.get_technician(db, technician_id=technician_id)
    if not tech:
        raise HTTPException(status_code=404, detail="Technician not found")
    
    if crud.get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="username already exists")
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    user = models.AppUser(
        username=username,
        email=email,
        password_hash=password_hash,
        role="technician",
        technician_id=technician_id,
        is_active=True,
    )
    return crud.create_user(db, user)


@router.delete("/{technician_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_technician(technician_id: int, db: Session = Depends(get_db)):
    if not crud.delete_technician(db, technician_id=technician_id):
        raise HTTPException(status_code=404, detail="Technician not found")
    return None


