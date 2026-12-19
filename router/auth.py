from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel, Field
from typing import Annotated,Optional
from sqlalchemy.orm import Session
from database import engine,SessionLocal
import model
from model import Users
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt,JWTError
from datetime import timedelta,datetime,timezone



router=APIRouter()



bcrypt_context=CryptContext(schemes=['bcrypt'],deprecated='auto')
OAuth2_bearer=OAuth2PasswordBearer(tokenUrl='login')
SECRET_KEY='b1a12880576be0ccd2eb98a052c91602cccfbde6fe4371b5a23b7bbcd8550f99'
ALGORITHM="HS256"

class User(BaseModel):
    email:str
    username:str = Field(max_length=100)
    firstName:str
    LastName:str
    hashedPassword:str
    is_Active:bool
    role:str

   

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]


def authenticate_user(db:db_dependency,username,password):
    existing_user = db.query(Users).filter(
        Users.username == username
    ).first()


    if not existing_user:
        raise HTTPException(
            status_code=400,
            detail="Wrong Username"
        )
    if not bcrypt_context.verify(
        password,
        existing_user.hashedPassword
    ):
        raise HTTPException(
            status_code=400,
            detail="Wrong Password"
        )
    return existing_user

def createAccessToken(username:str,user_id:int,role:str,expires_delta:timedelta):
    encode={"sub":username,'id':user_id,'role':role}
    expires=datetime.now(timezone.utc)+expires_delta
    encode.update({"exp":expires})
    return jwt.encode(encode,SECRET_KEY,algorithm=ALGORITHM)

def get_logged_user(token:Annotated[str,Depends(OAuth2_bearer)]):

    try:
        payload=jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
        username:str=payload.get('sub')
        user_id:int=payload.get('id')
        role:int=payload.get('role')
        if username is None or user_id is None:
            raise HTTPException(status_code=404,details="User not found")
        return {'username':username,'id':user_id,'role':role}
    except JWTError:
        raise HTTPException(status_code=404,details="User not found")

    

@router.get('/auth')
def authentication():
    return {"user":"User Authenticated"}

@router.get('/users')
def getUsers(db:db_dependency):
    return db.query(Users).all()


@router.post('/createUser')
def createUser(db: db_dependency, new_user: User):

    existing_user = db.query(Users).filter(
        Users.email == new_user.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    user = Users(
        email=new_user.email,
        username=new_user.username,
        firstName=new_user.firstName,
        LastName=new_user.LastName,
        hashedPassword=bcrypt_context.hash(new_user.hashedPassword),
        is_Active=new_user.is_Active,
        role=new_user.role
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return JSONResponse(
        status_code=201,
        content={
            "message": "User Created successfully",
            "user_id": user.id
        }
    )

@router.post('/login')
def login_user(db:db_dependency,form_data:Annotated[OAuth2PasswordRequestForm,Depends()]):
    username=form_data.username
    password=form_data.password
    loggedInUser=authenticate_user(db,username,password)

    if not loggedInUser:
        return "Authentication Failed"
    
    token=createAccessToken(loggedInUser.username,loggedInUser.id,loggedInUser.role,timedelta(minutes=30))
    return {'access_token':token,"token_type":'bearer'}

        
  
     
