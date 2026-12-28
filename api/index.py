from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Annotated, Literal, Optional
import json
import os

app = FastAPI(
    title="Student Directory API",
    description="A fun directory to store and browse friends' details.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Uses Upstash Redis on Vercel; falls back to local students.json on your laptop
redis_url = os.getenv("KV_REST_API_URL") or os.getenv("UPSTASH_REDIS_REST_URL")
redis_token = os.getenv("KV_REST_API_TOKEN") or os.getenv("UPSTASH_REDIS_REST_TOKEN")

redis_client = None
if redis_url and redis_token:
    from upstash_redis import Redis
    redis_client = Redis(url=redis_url, token=redis_token)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "students.json")


class Student(BaseModel):
    name: Annotated[str, Field(description="Name of the student")]
    roll_number: Annotated[str, Field(description="Student IITJ roll number", examples=["B25CM1075"])]
    city: Annotated[str, Field(description="City where the student lives")]
    age: Annotated[int, Field(gt=0, lt=120, description="Age of the student")]
    gender: Annotated[Literal["male", "female", "others"], Field(description="Gender of the student")]
    branch: Annotated[str, Field(description="IITJ branch")]
    hostel: Annotated[Optional[str], Field(description="Hostel in which student lives")] = None
    cgpa: Annotated[Optional[float], Field(gt=0, le=10, description="CGPA obtained till last semester")] = None
    room: Annotated[Optional[int], Field(description="Room number of student")] = None
    fun_fact: Annotated[Optional[str], Field(description="Hobbies or a fun fact about the student")] = None


class StudentUpdate(BaseModel):
    name: Annotated[Optional[str], Field(description="Name of the student")] = None
    city: Annotated[Optional[str], Field(description="City where the student lives")] = None
    age: Annotated[Optional[int], Field(gt=0, lt=120, description="Age of the student")] = None
    gender: Annotated[Optional[Literal["male", "female", "others"]], Field(description="Gender of the student")] = None
    branch: Annotated[Optional[str], Field(description="IITJ branch")] = None
    hostel: Annotated[Optional[str], Field(description="Hostel in which student lives")] = None
    cgpa: Annotated[Optional[float], Field(gt=0, le=10, description="CGPA obtained till last semester")] = None
    room: Annotated[Optional[int], Field(description="Room number of student")] = None
    fun_fact: Annotated[Optional[str], Field(description="Hobbies or a fun fact about the student")] = None


def load_data() -> dict:
    if redis_client:
        raw = redis_client.get("students")
        if not raw:
            return {}
        return json.loads(raw) if isinstance(raw, str) else raw

    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return {}


def save_data(data: dict):
    if redis_client:
        redis_client.set("students", json.dumps(data))
        return

    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(os.path.join(BASE_DIR, "_index.html"))


@app.get("/about")
def about():
    return {"message": "I created this just for fun to store students detail in our college."}


@app.get("/view")
def view():
    return load_data()


@app.get("/student/{student_id}")
def view_student(student_id: str = Path(..., description="Roll Number of the student at IITJ", examples=["B25CM1075"])):
    data = load_data()
    if student_id in data:
        return data[student_id]
    # Case-insensitive fallback
    for key, val in data.items():
        if key.lower() == student_id.lower():
            return val
    raise HTTPException(status_code=404, detail="Student not found")


@app.get("/branches")
def view_by_branch():
    data = load_data()
    grouped: dict[str, list] = {}
    for student in data.values():
        branch = (student.get("branch") or "Other").strip()
        grouped.setdefault(branch, []).append(student)
    return dict(sorted(grouped.items(), key=lambda item: item[0].lower()))


@app.get("/sort")
def sort_students(
    sort_by: str = Query(..., description="Sort by roll_number, age, cgpa, or name"),
    order: str = Query("asc", description="Sort in asc or desc order"),
):
    valid_fields = ["roll_number", "age", "cgpa", "name"]

    if sort_by not in valid_fields:
        raise HTTPException(status_code=400, detail=f"Invalid field, select from {valid_fields}")

    if order not in ["asc", "desc"]:
        raise HTTPException(status_code=400, detail="Invalid order, select between asc and desc")

    data = load_data()
    reverse = order == "desc"

    with_val = [s for s in data.values() if s.get(sort_by) is not None]
    without_val = [s for s in data.values() if s.get(sort_by) is None]

    def sort_key(item):
        val = item[sort_by]
        return val.lower() if isinstance(val, str) else val

    return sorted(with_val, key=sort_key, reverse=reverse) + without_val


@app.post("/create")
def add_student(student: Student):
    data = load_data()
    roll = student.roll_number.strip()

    if roll in data:
        raise HTTPException(status_code=400, detail="This roll number already exists")

    student_dict = student.model_dump()
    student_dict["roll_number"] = roll
    data[roll] = student_dict
    save_data(data)

    return JSONResponse(status_code=201, content={"message": "Saved! Student added successfully."})


@app.put("/edit/{student_id}")
def update_student(student_id: str, student_update: StudentUpdate):
    data = load_data()

    if student_id not in data:
        raise HTTPException(status_code=404, detail="Student not found")

    existing_info = data[student_id]
    updated_info = student_update.model_dump(exclude_unset=True)

    for key, value in updated_info.items():
        existing_info[key] = value

    existing_info["roll_number"] = student_id

    student_obj = Student(**existing_info)
    data[student_id] = student_obj.model_dump()
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Saved! Student details updated."})


@app.delete("/delete/{student_id}")
def delete_student(student_id: str):
    data = load_data()

    if student_id not in data:
        raise HTTPException(status_code=404, detail="Student not found")

    del data[student_id]
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Deleted! Student removed."})