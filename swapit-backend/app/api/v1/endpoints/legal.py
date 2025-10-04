from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session
from datetime import datetime
import json
import zipfile
import os
import hashlib
from cryptography.fernet import Fernet

from app.db.session import get_db
from app.db.models import User, DataRequest, ModerationLog, Appeal
from app.core.security import get_current_user
from app.crud.user import user_crud

router = APIRouter()

# Versión actual de términos y condiciones
CURRENT_TC_VERSION = "1.0"

@router.get("/terms")
def get_terms():
    """Obtener términos y condiciones actuales"""
    terms_text = """TÉRMINOS Y CONDICIONES – SWAPIT
Última actualización: Septiembre 2024
Titular/Responsable: SWAPIT — Contacto: legal@swapit.com

1. Objeto y aceptación
Estos Términos y Condiciones regulan el acceso y uso de la plataforma SWAPIT (app móvil y web) destinada a facilitar el intercambio (trueque) de bienes entre usuarios. Al registrarse y utilizar SWAPIT, el Usuario acepta estos Términos y la Política de Privacidad. Si no está de acuerdo, no debe utilizar la Plataforma.

2. Naturaleza de la plataforma
SWAPIT actúa únicamente como plataforma de encuentro entre particulares que desean intercambiar bienes. SWAPIT no mediará ni gestionará pagos, envíos, logística ni actuará como garante de las operaciones.

3. Registro y verificación
El usuario proporcionará información veraz. SWAPIT podrá solicitar verificación (email, TOTP 2FA, teléfono) y denegar o suspender cuentas en caso de fraude o incumplimiento.

4. Uso permitido y prohibiciones
La Plataforma se destina exclusivamente al intercambio de bienes lícitos. Está prohibido publicar, ofrecer o negociar:
- Productos ilegales (drogas, armas no autorizadas, material robado).
- Servicios ilegales o trabajo remunerado.
- Artículos sujetos a normativa especial sin la debida autorización.
No se permite eludir la moderación usando eufemismos o símbolos para ofrecer dinero.

5. Moderación y monitorización
El usuario acepta que SWAPIT puede monitorizar, almacenar y analizar las comunicaciones y el contenido (mensajes, imágenes) con fines de seguridad, prevención de fraude y cumplimiento legal. La moderación puede ser automática y humana.

6. Responsabilidad
SWAPIT no garantiza la veracidad, calidad o legalidad de los artículos. No se responsabiliza por daños derivados de intercambios entre usuarios.

7. Fiscalidad
Los trueques pueden tener implicaciones fiscales. El usuario es responsable de declarar las operaciones ante la Agencia Tributaria. SWAPIT puede ofrecer recordatorios, pero no presta asesoramiento fiscal.

8. Datos personales
El tratamiento de datos se regirá por la Política de Privacidad. El usuario consiente la monitorización de comunicaciones para moderación y seguridad.

9. Propiedad intelectual
El contenido subido permanece en propiedad del usuario pero se concede a SWAPIT una licencia no exclusiva para su uso en la plataforma.

10. Suspensión y cancelación
SWAPIT puede suspender o cancelar cuentas por incumplimiento. El usuario puede eliminar su cuenta en cualquier momento.

11. Denuncias y recursos
Existe un procedimiento para denunciar contenidos y solicitar revisión. Las decisiones de moderación podrán ser recurridas con límites razonables.

12. Modificaciones
SWAPIT podrá modificar estos Términos; los cambios se comunicarán con antelación razonable.

13. Legislación y jurisdicción
Estos Términos se rigen por la legislación española."""
    
    return {
        "version": CURRENT_TC_VERSION,
        "content": terms_text,
        "last_updated": "2024-09-19"
    }

@router.post("/terms/accept")
def accept_terms(
    request: Request,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Registrar aceptación de términos y condiciones"""
    user = user_crud.get_user_by_email(db, current_user["email"])
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Obtener IP del cliente
    client_ip = request.client.host
    
    # Actualizar campos de consentimiento
    user.consent = True
    user.consent_timestamp = datetime.utcnow()
    user.tc_version = CURRENT_TC_VERSION
    user.consent_ip = client_ip
    
    db.commit()
    
    return {"message": "Términos y condiciones aceptados", "version": CURRENT_TC_VERSION}

@router.get("/privacy")
def get_privacy_policy():
    """Obtener política de privacidad"""
    privacy_text = """POLÍTICA DE PRIVACIDAD – SWAPIT
Última actualización: Septiembre 2024
Responsable: SWAPIT — Contacto: privacy@swapit.com

1. Finalidades
- Gestión de cuentas y prestación del servicio.
- Moderación y seguridad (detección de ofertas de dinero/servicios ilegales).
- Mejora del producto y análisis estadístico.

2. Datos tratados
- Identificativos: nombre, email, avatar.
- Contacto: email, teléfono (si se facilita).
- Contenido: mensajes privados, fotos subidas, descripciones de artículos.
- Localización: ciudad y, opcionalmente, coordenadas.

3. Bases legales
- Ejecución de contrato para la prestación del servicio.
- Consentimiento para monitorización de chats y tratamiento descrito.
- Interés legítimo para prevención de fraude y seguridad.

4. Conservación
- Mensajes: 12 meses (sugerido).
- Logs de moderación/auditoría: 36 meses (sugerido).
- Datos de usuarios activos: mientras exista la cuenta.
- Se aplicarán medidas de minimización y cifrado de datos sensibles.

5. Derechos
Acceso, rectificación, supresión, oposición, limitación, portabilidad y retirada del consentimiento. Para ejercerlos: privacy@swapit.com.

6. Transferencias
Si hay transferencias fuera de la UE, se indicará con las garantías adecuadas.

7. Automatizaciones
Sistema de moderación automatizado; derecho a solicitar revisión humana."""
    
    return {
        "content": privacy_text,
        "last_updated": "2024-09-19"
    }

@router.post("/data-request")
def request_data_export(
    request_type: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Solicitar exportación o eliminación de datos"""
    if request_type not in ["export", "delete"]:
        raise HTTPException(status_code=400, detail="Tipo de solicitud inválido")
    
    user = user_crud.get_user_by_email(db, current_user["email"])
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Crear solicitud de datos
    data_request = DataRequest(
        user_id=user.id,
        request_type=request_type,
        created_at=datetime.utcnow()
    )
    db.add(data_request)
    db.commit()
    
    return {
        "message": f"Solicitud de {request_type} de datos creada",
        "request_id": data_request.id,
        "status": "pending"
    }

@router.post("/data-delete")
def request_data_deletion(
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Solicitar eliminación de datos (alias para data-request)"""
    return request_data_export("delete", db, current_user)

@router.post("/moderation/report")
def create_moderation_log(
    content: str,
    action: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Crear log de moderación"""
    # Generar hash del contenido
    content_hash = hashlib.sha256(content.encode()).hexdigest()
    
    # Cifrar el contenido para auditoría (en producción usar clave segura)
    key = Fernet.generate_key()
    f = Fernet(key)
    encrypted_content = f.encrypt(content.encode())
    
    moderation_log = ModerationLog(
        user_id=current_user["id"],
        content_hash=content_hash,
        encrypted_payload=encrypted_content.decode(),
        action_taken=action,
        is_automated=True,
        created_at=datetime.utcnow()
    )
    
    db.add(moderation_log)
    db.commit()
    
    return {"message": "Log de moderación creado", "log_id": moderation_log.id}

@router.post("/appeal")
def create_appeal(
    reason: str,
    moderation_log_id: str = None,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Crear apelación"""
    appeal = Appeal(
        user_id=current_user["id"],
        moderation_log_id=moderation_log_id,
        reason=reason,
        created_at=datetime.utcnow()
    )
    
    db.add(appeal)
    db.commit()
    
    return {
        "message": "Apelación creada exitosamente",
        "appeal_id": appeal.id,
        "status": "pending"
    }

@router.get("/audit/user/{user_id}")
def get_user_audit_trail(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Obtener audit trail de un usuario (solo admin)"""
    # En producción, verificar permisos de admin
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    return {
        "user_id": user.id,
        "email": user.email,
        "consent": user.consent,
        "consent_timestamp": user.consent_timestamp,
        "tc_version": user.tc_version,
        "consent_ip": user.consent_ip,
        "created_at": user.created_at
    }

