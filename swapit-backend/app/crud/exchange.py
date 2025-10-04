from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from datetime import datetime, date
from typing import List, Optional

from app.db.models import Exchange, ExchangeProposalLimit, Item, User
from app.db.schemas import ExchangeCreate, ExchangeUpdate

class ExchangeCRUD:
    
    def create_exchange(self, db: Session, exchange: ExchangeCreate, proposer_id: str) -> Exchange:
        """Crear una nueva propuesta de intercambio"""
        db_exchange = Exchange(
            proposer_id=proposer_id,
            receiver_id=exchange.receiver_id,
            proposed_item_id=exchange.proposed_item_id,
            requested_item_id=exchange.requested_item_id,
            message=exchange.message,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        db.add(db_exchange)
        db.commit()
        db.refresh(db_exchange)
        return db_exchange
    
    def get_exchange(self, db: Session, exchange_id: str) -> Optional[Exchange]:
        """Obtener un intercambio por ID"""
        return db.query(Exchange).filter(Exchange.id == exchange_id).first()
    
    def get_user_sent_exchanges(self, db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Exchange]:
        """Obtener intercambios enviados por un usuario"""
        return db.query(Exchange).filter(Exchange.proposer_id == user_id).offset(skip).limit(limit).all()
    
    def get_user_received_exchanges(self, db: Session, user_id: str, skip: int = 0, limit: int = 100) -> List[Exchange]:
        """Obtener intercambios recibidos por un usuario"""
        return db.query(Exchange).filter(Exchange.receiver_id == user_id).offset(skip).limit(limit).all()
    
    def update_exchange_status(self, db: Session, exchange_id: str, status: str, user_id: str) -> Optional[Exchange]:
        """Actualizar el estado de un intercambio"""
        exchange = db.query(Exchange).filter(Exchange.id == exchange_id).first()
        if not exchange:
            return None
        
        # Verificar que el usuario tiene permisos para actualizar este intercambio
        if exchange.proposer_id != user_id and exchange.receiver_id != user_id:
            return None
        
        exchange.status = status
        exchange.updated_at = datetime.utcnow()
        
        # Si se acepta el intercambio, marcar los artículos como reservados
        if status == "accepted":
            proposed_item = db.query(Item).filter(Item.id == exchange.proposed_item_id).first()
            requested_item = db.query(Item).filter(Item.id == exchange.requested_item_id).first()
            if proposed_item:
                proposed_item.status = "reserved"
            if requested_item:
                requested_item.status = "reserved"
        
        # Si se completa el intercambio, marcar los artículos como intercambiados
        elif status == "completed":
            exchange.completed_at = datetime.utcnow()
            proposed_item = db.query(Item).filter(Item.id == exchange.proposed_item_id).first()
            requested_item = db.query(Item).filter(Item.id == exchange.requested_item_id).first()
            if proposed_item:
                proposed_item.status = "exchanged"
            if requested_item:
                requested_item.status = "exchanged"
        
        db.commit()
        db.refresh(exchange)
        return exchange
    
    def rate_exchange(self, db: Session, exchange_id: str, user_id: str, rating: int, comment: str = None) -> Optional[Exchange]:
        """Calificar un intercambio"""
        exchange = db.query(Exchange).filter(Exchange.id == exchange_id).first()
        if not exchange:
            return None
        
        if exchange.proposer_id == user_id:
            exchange.proposer_rating = rating
            exchange.proposer_comment = comment
        elif exchange.receiver_id == user_id:
            exchange.receiver_rating = rating
            exchange.receiver_comment = comment
        else:
            return None
        
        exchange.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(exchange)
        return exchange
    
    def check_proposal_limit(self, db: Session, user_id: str, item_id: str) -> bool:
        """Verificar si el usuario puede hacer más propuestas para este artículo hoy"""
        today = date.today()
        limit_record = db.query(ExchangeProposalLimit).filter(
            and_(
                ExchangeProposalLimit.user_id == user_id,
                ExchangeProposalLimit.item_id == item_id,
                func.date(ExchangeProposalLimit.date) == today
            )
        ).first()
        
        if not limit_record:
            return True  # No hay registro, puede hacer propuestas
        
        return limit_record.proposal_count < 5  # Límite de 5 propuestas por día
    
    def increment_proposal_count(self, db: Session, user_id: str, item_id: str):
        """Incrementar el contador de propuestas para un artículo hoy"""
        today = date.today()
        limit_record = db.query(ExchangeProposalLimit).filter(
            and_(
                ExchangeProposalLimit.user_id == user_id,
                ExchangeProposalLimit.item_id == item_id,
                func.date(ExchangeProposalLimit.date) == today
            )
        ).first()
        
        if limit_record:
            limit_record.proposal_count += 1
        else:
            limit_record = ExchangeProposalLimit(
                user_id=user_id,
                item_id=item_id,
                proposal_count=1,
                date=datetime.utcnow(),
                created_at=datetime.utcnow()
            )
            db.add(limit_record)
        
        db.commit()
    
    def get_exchange_with_contact_info(self, db: Session, exchange_id: str, user_id: str) -> Optional[dict]:
        """Obtener información de intercambio con datos de contacto si está aceptado"""
        exchange = db.query(Exchange).filter(Exchange.id == exchange_id).first()
        if not exchange:
            return None
        
        # Verificar que el usuario es parte del intercambio
        if exchange.proposer_id != user_id and exchange.receiver_id != user_id:
            return None
        
        result = {
            "exchange": exchange,
            "contact_info": None
        }
        
        # Solo mostrar información de contacto si el intercambio está aceptado
        if exchange.status == "accepted":
            if exchange.proposer_id == user_id:
                # El usuario es el proponente, mostrar info del receptor
                receiver = db.query(User).filter(User.id == exchange.receiver_id).first()
                if receiver:
                    result["contact_info"] = {
                        "email": receiver.email,
                        "phone_number": receiver.phone_number,
                        "location": receiver.location
                    }
            else:
                # El usuario es el receptor, mostrar info del proponente
                proposer = db.query(User).filter(User.id == exchange.proposer_id).first()
                if proposer:
                    result["contact_info"] = {
                        "email": proposer.email,
                        "phone_number": proposer.phone_number,
                        "location": proposer.location
                    }
        
        return result

exchange_crud = ExchangeCRUD()

