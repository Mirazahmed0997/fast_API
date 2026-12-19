from fastapi import APIRouter,Depends,HTTPException
from pydantic import BaseModel, Field
from typing import Annotated,Optional
from sqlalchemy.orm import Session
from database import engine,SessionLocal
import model
from model import Users,Todos
from fastapi.responses import JSONResponse
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt,JWTError
from datetime import timedelta,datetime,timezone
from router.auth import get_logged_user




router=APIRouter()

   

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_logged_user)]


@router.get('/admin/todos')
def getTodos(user:user_dependency,db:db_dependency):
    if user is None or user.get('role') !='admin':
        raise HTTPException(status_code=401,details='Authentication Failed')
    return db.query(Todos).all()

@router.delete('/admin/deleteTodo/{todo_id}')
def deleteTodo(user:user_dependency,db:db_dependency,todo_id:int):
    if user is None or user.get('role') !='admin':
        raise HTTPException(status_code=401,details='Authentication Failed')
    owner_id=user.get('id')
    todo= db.query(Todos).filter(Todos.id==todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    
    db.query(Todos).filter(Todos.id==todo_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={"message":"Todo Deleted successfully"})

