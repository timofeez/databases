from __future__ import annotations

from typing import List
import hashlib

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

import crud
import models
import schemas
from database import get_db

router = APIRouter(prefix="/clients", tags=["clients"])


@router.get("", response_model=List[schemas.Client])
def list_clients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_clients(db, skip=skip, limit=limit)


@router.get("/{client_id}", response_model=schemas.Client)
def get_client(client_id: int, db: Session = Depends(get_db)):
    obj = crud.get_client(db, client_id=client_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Client not found")
    return obj


@router.get("/{client_id}/instruments", response_model=List[schemas.Instrument])
def list_client_instruments(client_id: int, db: Session = Depends(get_db)):
    if not crud.get_client(db, client_id=client_id):
        raise HTTPException(status_code=404, detail="Client not found")
    return crud.get_instruments_by_client(db, client_id=client_id)

@router.post("/{client_id}/instruments", response_model=schemas.Instrument, status_code=status.HTTP_201_CREATED)
def register_instrument(client_id: int, payload: schemas.InstrumentRegisterRequest, db: Session = Depends(get_db)):
    if not crud.get_client(db, client_id=client_id):
        raise HTTPException(status_code=404, detail="Client not found")
    obj = schemas.InstrumentCreate(client_id=client_id, **payload.model_dump())
    return crud.create_instrument(db, obj)


@router.post("", response_model=schemas.Client, status_code=status.HTTP_201_CREATED)
def create_client(payload: schemas.ClientCreate, db: Session = Depends(get_db)):
    return crud.create_client(db, payload)


@router.patch("/{client_id}/contacts", response_model=schemas.Client)
def update_client_contacts(client_id: int, payload: schemas.ClientContactsUpdate, db: Session = Depends(get_db)):
    obj = crud.update_client(db, client_id=client_id, client=schemas.ClientUpdate(**payload.model_dump(exclude_unset=True)))
    if not obj:
        raise HTTPException(status_code=404, detail="Client not found")
    return obj


@router.post("/{client_id}/create-user", response_model=schemas.User, status_code=status.HTTP_201_CREATED)
def create_user_for_client(
    client_id: int,
    username: str,
    password: str,
    email: str = None,
    db: Session = Depends(get_db)
):
    """Создать учётную запись для существующего клиента (удобный метод)"""
    client = crud.get_client(db, client_id=client_id)
    if not client:
        raise HTTPException(status_code=404, detail="Client not found")
    
    if crud.get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="username already exists")
    
    password_hash = hashlib.sha256(password.encode()).hexdigest()
    
    user = models.AppUser(
        username=username,
        email=email,
        password_hash=password_hash,
        role="client",
        client_id=client_id,
        is_active=True,
    )
    return crud.create_user(db, user)


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_client(client_id: int, db: Session = Depends(get_db)):
    if not crud.delete_client(db, client_id=client_id):
        raise HTTPException(status_code=404, detail="Client not found")
    return None


