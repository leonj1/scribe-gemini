from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.repositories.mysql_repositories import MySQLUserRepository
from app.repositories.interfaces import UserRepository
from app.core.config import settings
from authlib.integrations.starlette_client import OAuth
import jwt
from datetime import datetime, timedelta

router = APIRouter()

oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={
        'scope': 'openid email profile'
    }
)

@router.get("/google/login")
async def login_via_google(request: Request):
    redirect_uri = request.url_for('auth_via_google')
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/google/callback")
async def auth_via_google(request: Request, db: Session = Depends(get_db)):
    token = await oauth.google.authorize_access_token(request)
    user_info = token['userinfo']
    
    user_repo = MySQLUserRepository(db)
    user = user_repo.get_user_by_google_id(user_info['sub'])
    
    if not user:
        user = user_repo.create_user(
            google_id=user_info['sub'],
            email=user_info['email'],
            display_name=user_info['name'],
            avatar_url=user_info['picture']
        )

    # Create a JWT token
    payload = {
        "sub": str(user.id),
        "exp": datetime.utcnow() + timedelta(days=1)
    }
    jwt_token = jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")
    
    response = RedirectResponse(url=f"/auth/callback?token={jwt_token}")
    return response
