"""Auth router — Firebase OTP verification."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.worker import Worker
from app.schemas.auth import OTPVerifyRequest, OTPVerifyResponse
from app.config import get_settings

router = APIRouter(prefix="/api/auth", tags=["Auth"])
settings = get_settings()


@router.post("/verify-otp", response_model=OTPVerifyResponse)
async def verify_otp(request: OTPVerifyRequest, db: Session = Depends(get_db)):
    """Verify Firebase OTP token and return access token.
    
    In development mode, accepts any token and creates/finds worker by phone.
    In production, verifies the Firebase ID token.
    """
    phone = request.phone
    firebase_uid = None

    if settings.APP_ENV == "production" and settings.FIREBASE_PROJECT_ID:
        try:
            import firebase_admin
            from firebase_admin import auth as firebase_auth

            
            if not firebase_admin._apps:
                cred = firebase_admin.credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
                firebase_admin.initialize_app(cred)

            
            decoded_token = firebase_auth.verify_id_token(request.firebase_token)
            firebase_uid = decoded_token["uid"]
            phone = decoded_token.get("phone_number", phone)
        except Exception as e:
            raise HTTPException(status_code=401, detail=f"Invalid Firebase token: {str(e)}")
    else:
        
        firebase_uid = f"dev_{phone}"

    
    worker = db.query(Worker).filter(Worker.phone == phone).first()

    if worker:
        
        if not worker.firebase_uid:
            worker.firebase_uid = firebase_uid
            db.commit()

        return OTPVerifyResponse(
            access_token=f"token_{worker.id}_{firebase_uid}",
            worker_id=worker.id,
            is_new_user=False,
            message="Login successful",
        )
    else:
        return OTPVerifyResponse(
            access_token=f"token_new_{firebase_uid}",
            worker_id=None,
            is_new_user=True,
            message="New user — please complete profile setup",
        )
