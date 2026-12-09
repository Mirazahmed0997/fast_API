
from fastapi import FastAPI, Path, HTTPException, Query,Body
from pydantic import BaseModel, Field
from typing import Annotated
import json

app = FastAPI()

class Student(BaseModel):
    id:int
    name:str
    age:int
    std_class: int
    roll: int
    math_marks: int
    english_marks: int
    science_marks: int
    phone:str

class UpdateStudent(BaseModel):
    id: int | None = None
    name: str | None = None
    age: int | None = None
    std_class: int | None = None
    roll: int | None = None
    math_marks: int | None = None
    english_marks: int | None = None
    science_marks: int | None = None
    phone: str | None = None



def load_data():
    with open('students.json', 'r') as file:
        data = json.load(file)
    return data

def save_data(new_data):
    data= load_data()

    
    for student in data:
        if new_data.id == student['id']:
            raise HTTPException(
        status_code=400,
        detail="Student ID already exists"
    )
    data.append(new_data.model_dump())
    
    print(new_data)
    with open('students.json', 'w') as file:
        json.dump(data,file,indent=4)


def update_data(data):
    with open('students.json', 'w') as file:
        json.dump(data, file, indent=4)


@app.get('/')
def getStudentsData():
    data = load_data()
    return data


@app.get('/sort')
def getSortedStudents(
    sorted_by: str = Query(
        ...,
        description="Sort by age, std_class, roll or marks"
    ),
    order: str = Query('asc',
        description="Sort by ASC or DESC"
    )
):
    valid_fields = [
        'age',
        'roll',
        'science_marks',
        'math_marks',
        'english_marks',
        'std_class'
    ]

    if sorted_by not in valid_fields:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid field. Select from {valid_fields}"
        )
    if order not in ['asc','desc']:
        raise HTTPException(
            status_code=400,
            detail="Invalid order."
        )
    sort_order= True if order =='desc' else False
            

    data = load_data()

    

    sorted_data = data.copy()

    sorted_data.sort(key=lambda x: x[sorted_by],reverse=sort_order)

    return sorted_data


@app.get('/{student_id}')
def getStudentDataById(
    student_id: int = Path(..., description="Student ID", example=1)
):
    data = load_data()

    for student in data:
        if student["id"] == student_id:
            return student

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

@app.post('/create')
def createStudent(student: Student):
    data = load_data()
    save_data(student)

    return {
        "message": "Student created successfully",
        "student": student
    }



@app.put('/update/{student_id}')
def updateStudent(student_id: int, updated_data: UpdateStudent):

    data = load_data()

    for student in data:
        if student_id == student['id']:

            student.update(
                updated_data.model_dump(exclude_unset=True)
            )

            update_data(data)

            return {
                "message": "Student updated successfully",
                "student": student
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )


@app.delete('/delete/{student_id}')
def deleteStudent(student_id: int):

    data = load_data()

    for student in data:
        if student_id == student['id']:

            data.remove(student)

            with open('students.json', 'w') as file:
                json.dump(data, file, indent=4)

            return {
                "message": "Student deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Student not found"
    )

            
         
           
    
           
   

    

 
    
    




# source venv/Scripts/activate
# uvicorn main:app --reload