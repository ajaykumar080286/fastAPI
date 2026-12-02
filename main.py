from typing import Literal

from fastapi import FastAPI, HTTPException,Path,Query

app = FastAPI()
import json
import pandas as pd

#data Load

def get_load_data():
    with open("patients.json", "r") as f:
        data = json.load(f)
    return data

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