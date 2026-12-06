from schema.user_input import UserInput
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from schema.prediction_response import PredictionResponse

from model.predict import predict_output,model,MODEL_VERSION

app=FastAPI()

#human redable

@app.get("/")
def root():
    return {"message": "Welcome to the Insurance Premium Prediction API!"}

#Machine Readable
@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "version": MODEL_VERSION,
        "model_loaded": model is not None
        }


@app.post("/predict",response_model=PredictionResponse)
def predict_premium(data: UserInput):

    user_input = {
        'bmi': data.bmi,
        'age_group': data.age_group,
        'lifestsyle_risk': data.lifestyle_risk,
        'city_tier': data.city_tier,
        'income_lpa': data.income_lpa,
        'occupation': data.occupation
    }
    try:
        prediction =predict_output(user_input)
        return JSONResponse(status_code=200, content={'response': prediction})
    
    except Exception as e:

        return JSONResponse(status_code=500, content=str(e))

