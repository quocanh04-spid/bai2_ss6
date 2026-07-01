from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class Student(BaseModel):
    code: str
    name: str = Field(min_length=1)
    email: str = Field(min_length=1)
    age: int = Field(gt=0)


@app.post("/students")
def create_student(student: Student):
    for s in students:
        if s["code"] == student.code:
            raise HTTPException(status_code=400, detail="Student code already exists")

    new_student = {
        "id": len(students) + 1,
        **student.model_dump()
    }

    students.append(new_student)
    return new_student


@app.get("/students")
def get_students(
    keyword: str | None = Query(None),
    min_age: int | None = Query(None),
    max_age: int | None = Query(None)
):
    result = students

    if keyword:
        result = [
            s for s in result
            if keyword.lower() in s["name"].lower()
            or keyword.lower() in s["code"].lower()
            or keyword.lower() in s["email"].lower()
        ]

    if min_age is not None:
        result = [s for s in result if s["age"] >= min_age]

    if max_age is not None:
        result = [s for s in result if s["age"] <= max_age]

    return result


@app.get("/students/{student_id}")
def get_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return student

    raise HTTPException(status_code=404, detail="Student not found")


@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    for s in students:
        if s["id"] != student_id and s["code"] == student.code:
            raise HTTPException(status_code=400, detail="Student code already exists")

    for index, s in enumerate(students):
        if s["id"] == student_id:
            students[index] = {
                "id": student_id,
                **student.model_dump()
            }
            return students[index]

    raise HTTPException(status_code=404, detail="Student not found")


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            del students[index]
            return {"message": "Student deleted successfully"}

    raise HTTPException(status_code=404, detail="Student not found")