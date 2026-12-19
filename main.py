
from fastapi import FastAPI, Depends,HTTPException
from pydantic import BaseModel, Field
from typing import Annotated,Optional
from sqlalchemy.orm import Session
import json
from fastapi.responses import JSONResponse
import model
from model import Todos
from database import engine,SessionLocal
from router import auth,admin
from router.auth import get_logged_user


app = FastAPI()

model.Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(admin.router)
class Todo(BaseModel):
    id:int
    title:str
    description:str = Field(max_length=100)
    priotirty:int = Field(gt=0,lt=6)
    completed:bool

class TodoUpdate(BaseModel):
    title:Optional[str] = Field(default=None)
    description:Optional[str] = Field(default=None,max_length=100)
    priotirty:Optional[int] = Field(default=None,gt=0,lt=6)
    completed:Optional[bool]= Field(default=None)



def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()

db_dependency=Annotated[Session,Depends(get_db)]
user_dependency=Annotated[dict,Depends(get_logged_user)]

@app.get('/')
def getTodos(user:user_dependency,db:db_dependency):
    if user is None:
        raise HTTPException(status_code=401,details='Authentication Failed')
    owner_id=user.get('id')
    return db.query(Todos).filter(Todos.owner_id==owner_id).all()


@app.get('/todo/{todos_id}')
def getTodosById(user:user_dependency,db:db_dependency,todos_id:int):
    if user is None:
        raise HTTPException(status_code=401,details='Authentication Failed')
    owner_id=user.get('id')
    todo= db.query(Todos).filter(Todos.owner_id==owner_id).filter(Todos.id==todos_id).first()
    if todo is not None:
        return todo
    else:
        raise HTTPException(
        status_code=404,
        detail="Todo Not Found"
    )


@app.post('/create_todo')
def createTodo(user:user_dependency,db:db_dependency,new_todo:Todo):
    if user is None:
        raise HTTPException(status_code=401,details='Authentication Failed')

    todo_model= Todos(**new_todo.model_dump(),owner_id=user.get('id'))
    db.add(todo_model)
    db.commit()

    return JSONResponse(status_code=201,content={"message":"Todo Created successfully"})


@app.put('/update/{todo_id}')
def updateTodo(user:user_dependency,db:db_dependency,todo_id:int,update_todo:TodoUpdate):
    if user is None:
        raise HTTPException(status_code=401,details='Authentication Failed')
    owner_id=user.get('id')
    todo= db.query(Todos).filter(Todos.owner_id==owner_id).filter(Todos.id==todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    updated_data = update_todo.model_dump(exclude_unset=True)
    for key,value in updated_data.items():
        setattr(todo,key,value)
    db.commit()
    return JSONResponse(status_code=200,content={"message":"Todo Updated successfully"})



@app.delete('/delete/{todo_id}')
def deleteTodo(user:user_dependency,db:db_dependency,todo_id:int):
    if user is None:
        raise HTTPException(status_code=401,details='Authentication Failed')
    owner_id=user.get('id')
    todo= db.query(Todos).filter(Todos.id==todo_id).first()
    if todo is None:
        raise HTTPException(status_code=404,detail="Todo not found")
    
    db.query(todos).filter(Todos.owner_id==owner_id).filter(Todos.id==todo_id).delete()
    db.commit()
    return JSONResponse(status_code=200,content={"message":"Todo Deleted successfully"})
    






# def load_data():
#     with open('students.json', 'r') as file:
#         data = json.load(file)
#     return data

# def save_data(new_data):
#     data= load_data()

    
#     for student in data:
#         if new_data.id == student['id']:
    #         raise HTTPException(
    #     status_code=400,
    #     detail="Student ID already exists"
    # )
#     data.append(new_data.model_dump())
    
#     print(new_data)
#     with open('students.json', 'w') as file:
#         json.dump(data,file,indent=4)


# def update_data(data):
#     with open('students.json', 'w') as file:
#         json.dump(data, file, indent=4)


# @app.get('/')
# def getStudentsData():
#     data = load_data()
#     return data


# @app.get('/sort')
# def getSortedStudents(
#     sorted_by: str = Query(
#         ...,
#         description="Sort by age, std_class, roll or marks"
#     ),
#     order: str = Query('asc',
#         description="Sort by ASC or DESC"
#     )
# ):
#     valid_fields = [
#         'age',
#         'roll',
#         'science_marks',
#         'math_marks',
#         'english_marks',
#         'std_class'
#     ]

#     if sorted_by not in valid_fields:
#         raise HTTPException(
#             status_code=400,
#             detail=f"Invalid field. Select from {valid_fields}"
#         )
#     if order not in ['asc','desc']:
#         raise HTTPException(
#             status_code=400,
#             detail="Invalid order."
#         )
#     sort_order= True if order =='desc' else False
            

#     data = load_data()

    

#     sorted_data = data.copy()

#     sorted_data.sort(key=lambda x: x[sorted_by],reverse=sort_order)

#     return sorted_data


# @app.get('/{student_id}')
# def getStudentDataById(
#     student_id: int = Path(..., description="Student ID", example=1)
# ):
#     data = load_data()

#     for student in data:
#         if student["id"] == student_id:
#             return student

#     raise HTTPException(
#         status_code=404,
#         detail="Student not found"
#     )

# @app.post('/create')
# def createStudent(student: Student):
#     data = load_data()
#     save_data(student)

#     return {
#         "message": "Student created successfully",
#         "student": student
#     }



# @app.put('/update/{student_id}')
# def updateStudent(student_id: int, updated_data: UpdateStudent):

#     data = load_data()

#     for student in data:
#         if student_id == student['id']:

#             student.update(
#                 updated_data.model_dump(exclude_unset=True)
#             )

#             update_data(data)

#             return {
#                 "message": "Student updated successfully",
#                 "student": student
#             }

#     raise HTTPException(
#         status_code=404,
#         detail="Student not found"
#     )


# @app.delete('/delete/{student_id}')
# def deleteStudent(student_id: int):

#     data = load_data()

#     for student in data:
#         if student_id == student['id']:

#             data.remove(student)

#             with open('students.json', 'w') as file:
#                 json.dump(data, file, indent=4)

#             return {
#                 "message": "Student deleted successfully"
#             }

#     raise HTTPException(
#         status_code=404,
#         detail="Student not found"
#     )

            
         
           
    
           
   

    

 
    
    




# source venv/Scripts/activate
# uvicorn main:app --reload