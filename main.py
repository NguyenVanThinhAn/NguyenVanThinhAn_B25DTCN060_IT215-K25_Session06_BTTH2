from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]

class AddData(BaseModel):
    code: str
    name: str
    email: str
    age: int

class UpdateData(BaseModel):
    name: str|None
    email: str|None
    age: int|None

def get_data_index(data_in, code_in):
    if isinstance(code_in, str):
        for i, v in enumerate(data_in):
            if v["code"] == code_in:
                return i
    else:
        for i, v in enumerate(data_in):
            if v["id"] == code_in:
                return i
    return -1

@app.post("/students")
def add_data(new_data: AddData):
    if get_data_index(students, new_data.code) >= 0:
        return HTTPException(status_code=409, detail="code đã tồn tại")
    
    if new_data.name == "" or new_data.email == "" or new_data.age <= 0:
        return HTTPException(status_code=400, detail="Dữ liệu không hợp lệ")

    student = {"id": students[-1]["id"] + 1, **new_data.model_dump()}
    students.append(student)
    return {"message": "Thêm thành công", "data": students[-1]}

@app.get("/students")
def view_data(keyword: str|None = None, min_age: int|None = None, max_age: int|None = None):
    result = []
    for v in students:
        match_keyword = False
        if keyword is None:
            match_keyword = True
        else:
            if keyword.lower() in v["name"].lower() or keyword.lower() in v["code"].lower() or keyword.lower() in v["email"].lower():
                match_keyword = True
        
        match_min_age = False
        if min_age is None:
            match_min_age = True
        else:
            if v["age"] >= min_age:
                match_min_age = True
                
        match_max_age = False
        if max_age is None:
            match_max_age = True
        else:
            if v["age"] <= max_age:
                match_max_age = True
                
        if match_keyword and match_min_age and match_max_age:
            result.append(v)
            
    return {"message": "Hiển thị thành công", "data": result}

@app.get("/students/{student_id}")
def view_signal_data(student_id: int):
    data_index = get_data_index(students, student_id)
    if data_index == -1:
        return HTTPException(status_code=404, detail="Student not found")
    
    return {"message": "Lấy dữ liệu thành công", "data": students[data_index]}

@app.put("/students/{student_id}")
def update_data(student_id: int, new_data: UpdateData):
    data_index = get_data_index(students, student_id)
    if data_index == -1:
        return HTTPException(status_code=404, detail="Student not found")
    
    if new_data.name == "" or new_data.email == "" or (new_data.age is not None and new_data.age <= 0):
        return HTTPException(status_code=400, detail="Dữ liệu không hợp lệ")
    
    student_update = new_data.model_dump()
    students[data_index].update(student_update)
    return {"message": "Cập nhật thành công", "data": students[data_index]}

@app.delete("/students/{student_id}")
def delete_data(student_id: int):
    data_index = get_data_index(students, student_id)
    if data_index == -1:
        return HTTPException(status_code=404, detail="Student not found")
    
    students.pop(data_index)
    return {"message": f"Xóa học viên với id: '{student_id}' thành công"}