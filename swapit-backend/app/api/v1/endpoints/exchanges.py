from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.schemas import ExchangeCreate, ExchangeUpdate, ExchangeRating, Exchange, ExchangeWithItems, ExchangeWithContactInfo
from app.crud.exchange import exchange_crud
from app.crud.user import user_crud
from app.crud.item import item_crud
from app.core.security import get_current_user

router = APIRouter()

@router.post("/", response_model=Exchange)
def create_exchange(
    exchange: ExchangeCreate,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Crear una nueva propuesta de intercambio"""
    
    # Verificar que el usuario puede hacer más propuestas para este artículo hoy
    if not exchange_crud.check_proposal_limit(db, current_user["id"], exchange.requested_item_id):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Has alcanzado el límite de 5 propuestas por día para este artículo"
        )
    
    # Verificar que el artículo solicitado existe y está disponible
    requested_item = item_crud.get_item(db, exchange.requested_item_id)
    if not requested_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artículo solicitado no encontrado"
        )
    
    if requested_item.status != "available":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="El artículo solicitado no está disponible"
        )
    
    # Verificar que el artículo propuesto existe y pertenece al usuario actual
    proposed_item = item_crud.get_item(db, exchange.proposed_item_id)
    if not proposed_item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Artículo propuesto no encontrado"
        )
    
    if proposed_item.user_id != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No puedes proponer un artículo que no te pertenece"
        )
    
    if proposed_item.status != "available":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tu artículo no está disponible para intercambio"
        )
    
    # Verificar que no se está intentando intercambiar con uno mismo
    if requested_item.user_id == current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No puedes intercambiar contigo mismo"
        )
    
    # Crear el intercambio
    db_exchange = exchange_crud.create_exchange(db, exchange, current_user["id"])
    
    # Incrementar el contador de propuestas
    exchange_crud.increment_proposal_count(db, current_user["id"], exchange.requested_item_id)
    
    return db_exchange

@router.get("/sent", response_model=List[ExchangeWithItems])
def get_sent_exchanges(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtener intercambios enviados por el usuario actual"""
    exchanges = exchange_crud.get_user_sent_exchanges(db, current_user["id"], skip, limit)
    return exchanges

@router.get("/received", response_model=List[ExchangeWithItems])
def get_received_exchanges(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtener intercambios recibidos por el usuario actual"""
    exchanges = exchange_crud.get_user_received_exchanges(db, current_user["id"], skip, limit)
    return exchanges

@router.put("/{exchange_id}/status", response_model=Exchange)
def update_exchange_status(
    exchange_id: str,
    status: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Actualizar el estado de un intercambio (aceptar, rechazar, etc.)"""
    
    valid_statuses = ["accepted", "rejected", "completed", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Estado inválido. Estados válidos: {valid_statuses}"
        )
    
    exchange = exchange_crud.update_exchange_status(db, exchange_id, status, current_user["id"])
    if not exchange:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intercambio no encontrado o no tienes permisos para modificarlo"
        )
    
    return exchange

@router.post("/{exchange_id}/rate", response_model=Exchange)
def rate_exchange(
    exchange_id: str,
    rating_data: ExchangeRating,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Calificar un intercambio"""
    
    if rating_data.rating < 1 or rating_data.rating > 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La calificación debe estar entre 1 y 5"
        )
    
    exchange = exchange_crud.rate_exchange(
        db, exchange_id, current_user["id"], rating_data.rating, rating_data.comment
    )
    if not exchange:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intercambio no encontrado o no tienes permisos para calificarlo"
        )
    
    return exchange

@router.get("/{exchange_id}/contact", response_model=ExchangeWithContactInfo)
def get_exchange_contact_info(
    exchange_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtener información de contacto del intercambio (solo si está aceptado)"""
    
    result = exchange_crud.get_exchange_with_contact_info(db, exchange_id, current_user["id"])
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intercambio no encontrado o no tienes permisos para verlo"
        )
    
    return result

@router.get("/{exchange_id}", response_model=ExchangeWithItems)
def get_exchange(
    exchange_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtener detalles de un intercambio específico"""
    
    exchange = exchange_crud.get_exchange(db, exchange_id)
    if not exchange:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Intercambio no encontrado"
        )
    
    # Verificar que el usuario es parte del intercambio
    if exchange.proposer_id != current_user["id"] and exchange.receiver_id != current_user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permisos para ver este intercambio"
        )
    
    return exchange

