# src/api.py
from fastapi import FastAPI
from pydantic import BaseModel
from src.pipeline import run_full_pipeline
import os

app = FastAPI(title="GeneWeaver API")

class PipelineRequest(BaseModel):
    guide_rna: str

@app.post("/run-pipeline")
def execute_pipeline(request: PipelineRequest):
    fasta_path = "src/chr21.fasta"
    
    if not os.path.exists(fasta_path):
        return {"error": "FASTA file not found"}
        
    try:
        # Run your master pipeline
        results = run_full_pipeline(fasta_path, request.guide_rna)
        return {"status": "success", "data": results}
    except Exception as e:
        return {"status": "error", "message": str(e)}

@app.get("/")
def health_check():
    return {"status": "GeneWeaver API is running"}