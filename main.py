from typing import Literal,Annotated, Optional

from fastapi import FastAPI, HTTPException,Path,Query
from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,computed_field

app = FastAPI()
import json
import pandas as pd

class Patient(BaseModel):
    id:Annotated[str,Field(...,description="patient id", examples=["P001"])]
    name:Annotated[str,Field(...,description="Patient Name",examples=["John kumar"])]
    city:Annotated[str,Field(...,description="Patient City",examples=["New York"])]
    age:Annotated[int,Field(...,gt=0,lt=120,description="Patient Age",examples=[30])]
    gender:Annotated[Literal["male","female","other"],Field(...,description="Patient Gender",examples=["male"])]
    weight:Annotated[float,Field(...,gt=0,description="Patient Weight",examples=[70.5])]
    height:Annotated[float,Field(...,gt=0,description="Patient Height",examples=[175.0])]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi

    @computed_field
    @property
    def veridct(self)->str:
        if self.bmi<18.5:
            return "underweight"
        elif 18.5 <= self.bmi < 25:
            return "normal"
        elif 25 <= self.bmi < 30:
            return "overweight"
        else:
            return "obese"


#data Load

def get_load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
    return data

def save_data(data):
    with open("patients.json", "w") as f:
        json.dump(data, f)

@app.get("/")
def home():
    return {"Hello": "World"}

@app.get("/about")
def about():
    return {"Message": "API to Manage Patient"}

@app.get("/view")
def view():
    data=get_load_data()
    return data


@app.get("/patient/{patient_id}")
def get_patient_by_id(patient_id: str=Path(..., description="this is patient id for get patients details",example="P001")):
    data=get_load_data()
    if patient_id in data:
         return data.get(patient_id)
    raise  HTTPException(status_code=404, detail="Record not found")


@app.get("/sort")
def sort_patients(
    sort_by: Literal["city", "weight", "bmi"] = Query(
        ...,
        description="Sort by height, weight, or bmi"
    ),
    order: Literal["asc", "desc"] = Query( "asc",
        description="Sort order" )):
    data = get_load_data()

    sorted_data = sorted(
        data.values(),
        key=lambda x: x[sort_by],
        reverse=(order == "desc")
    )

    return sorted_data

@app.post("/create")
def create_patient(patient: Patient):
    data=get_load_data()
    if patient.id in data:
        raise HTTPException(status_code=400,detail="Patient is already exists")

    data[patient.id]=patient.model_dump(exclude=["id"])   

    #save object
    save_data(data)

    return JSONResponse(status_code=201,content={"message":"Patient created successfully","patient":patient.model_dump()})

class PatientUpdate(BaseModel):
    name: Annotated[Optional[str], Field(default=None)]
    city: Annotated[Optional[str], Field(default=None)]
    age: Annotated[Optional[int], Field(default=None, gt=0)]
    gender: Annotated[Optional[Literal['male', 'female']], Field(default=None)]
    height: Annotated[Optional[float], Field(default=None, gt=0)]
    weight: Annotated[Optional[float], Field(default=None, gt=0)]


@app.put("/update/{patient_id}")
def update_patient(patient_id: str, patient_update: PatientUpdate):
    data = get_load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    existing_patient_info = data[patient_id]
    updated_patient_info = patient_update.model_dump(exclude_unset=True)
    # Save the updated data

    for key,value in updated_patient_info.items():
        existing_patient_info[key]=value

    existing_patient_info["id"]=patient_id
    patient_pydandic_obj = Patient(**existing_patient_info)
    existing_patient_info = patient_pydandic_obj.model_dump(exclude='id')

    data[patient_id]=existing_patient_info
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient updated successfully"})

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = get_load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient not found")

    del data[patient_id]
    save_data(data)

    return JSONResponse(status_code=200, content={"message": "Patient deleted successfully"})