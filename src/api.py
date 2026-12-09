# src/api.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.pipeline import run_full_pipeline

app = FastAPI(title="GeneWeaver API")

class PipelineRequest(BaseModel):
    guide_rna: str

@app.post("/run-pipeline")
def execute_pipeline(request: PipelineRequest):
    try:
        results = run_full_pipeline(request.guide_rna)
        return {"status": "success", "data": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def health_check():
    return {"status": "GeneWeaver API is running"}