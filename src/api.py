# src/api.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from src.pipeline import run_full_pipeline
from src.summary_generator import generate_markdown_summary
import os

app = FastAPI(title="GeneWeaver API")

class PipelineRequest(BaseModel):
    guide_rna: str
    slice_limit: int = 50000

@app.post("/run-pipeline")
def execute_pipeline(request: PipelineRequest):
    try:
        results = run_full_pipeline(request.guide_rna, slice_limit=request.slice_limit)
        return {"status": "success", "data": results}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate-summary")
def create_summary(request: PipelineRequest):
    try:
        results = run_full_pipeline(request.guide_rna, slice_limit=request.slice_limit)
        summary_path = generate_markdown_summary(results, output_file="analysis_summary.md")
        return {
            "status": "success",
            "message": "Summary generated successfully",
            "summary_file": os.path.basename(summary_path),
            "data": results
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/download-summary")
def download_summary():
    """Serves the generated summary markdown file for download."""
    file_path = "analysis_summary.md"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Summary file not found. Generate it first.")
    return FileResponse(
        path=file_path,
        media_type="text/markdown",
        filename="GeneWeaver_Summary.md"
    )

@app.get("/")
def health_check():
    return {"status": "GeneWeaver API is running"}