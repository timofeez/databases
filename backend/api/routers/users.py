from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=List[schemas.User])
def list_users(role: Optional[str] = Query(default=None), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_users(db, skip=skip, limit=limit, role=role)


@router.get("/{user_id}", response_model=schemas.User)
def get_user(user_id: int, db: Session = Depends(get_db)):
    obj = crud.get_user(db, user_id=user_id)
    if not obj:
        raise HTTPException(status_code=404, detail="User not found")
    return obj


@router.post("", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user(payload: schemas.UserCreate, db: Session = Depends(get_db)):
    if crud.get_user_by_username(db, payload.username):
        raise HTTPException(status_code=400, detail="username already exists")

    if payload.role == "client":
        if not payload.client_id:
            raise HTTPException(status_code=400, detail="client_id is required for role=client")
        if payload.technician_id is not None:
            raise HTTPException(status_code=400, detail="technician_id must be null for role=client")
        if not crud.get_client(db, client_id=payload.client_id):
            raise HTTPException(status_code=400, detail="client_id not found")
    elif payload.role == "technician":
        if not payload.technician_id:
            raise HTTPException(status_code=400, detail="technician_id is required for role=technician")
        if payload.client_id is not None:
            raise HTTPException(status_code=400, detail="client_id must be null for role=technician")
        if not crud.get_technician(db, technician_id=payload.technician_id):
            raise HTTPException(status_code=400, detail="technician_id not found")
    elif payload.role == "admin":
        if payload.client_id is not None or payload.technician_id is not None:
            raise HTTPException(status_code=400, detail="client_id/technician_id must be null for role=admin")
    else:
        raise HTTPException(status_code=400, detail="role must be one of: admin, technician, client")

    password_hash = None
    if payload.password:
        import hashlib
        password_hash = hashlib.sha256(payload.password.encode()).hexdigest()
    
    obj = models.AppUser(
        username=payload.username,
        email=str(payload.email) if payload.email else None,
        password_hash=password_hash,
        role=payload.role,
        client_id=payload.client_id,
        technician_id=payload.technician_id,
        is_active=payload.is_active,
    )
    return crud.create_user(db, obj)


@router.patch("/{user_id}", response_model=schemas.User)
def update_user(user_id: int, is_active: bool = Query(...), db: Session = Depends(get_db)):
    obj = crud.set_user_active(db, user_id=user_id, is_active=is_active)
    if not obj:
        raise HTTPException(status_code=404, detail="User not found")
    return obj


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db)):
    if not crud.delete_user(db, user_id=user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return None


