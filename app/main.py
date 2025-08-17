from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from processor import SheetMusicProcessor
import os
from pathlib import Path
from app.schemas import ConversionResponse

app = FastAPI(
    title="Sheet Music Converter API",
    description="Backend for converting sheet music to playable MIDI with annotations",
    version="1.0.0"
)

# Setup CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

processor = SheetMusicProcessor()

@app.post("/convert", response_model=ConversionResponse)
async def convert_sheet_music(file: UploadFile = File(...)):
    """Convert uploaded sheet music to playable MIDI with annotations"""
    try:
        content = await file.read()
        result = await processor.process_upload(content)
        return {
            "process_id": result["process_id"],
            "formats": {
                "midi": f"/results/{result['process_id']}/output.mid",
                "annotated_score": f"/results/{result['process_id']}/annotated.png",
                "musicxml": f"/results/{result['process_id']}/{Path(result['musicxml']).name}"
            }
        }
    except Exception as e:
        raise HTTPException(500, detail=str(e))

@app.get("/results/{process_id}/{filename}")
async def get_result(process_id: str, filename: str):
    """Retrieve processed files"""
    result_dir = processor.get_results(process_id)
    file_path = result_dir / filename
    
    if not file_path.exists():
        raise HTTPException(404, "File not found")
    
    return FileResponse(
        file_path,
        media_type=_get_media_type(file_path.suffix),
        filename=filename
    )

def _get_media_type(extension: str) -> str:
    """Map file extensions to media types"""
    return {
        ".mid": "audio/midi",
        ".midi": "audio/midi",
        ".png": "image/png",
        ".xml": "application/xml",
        ".mxl": "application/vnd.recordare.musicxml"
    }.get(extension.lower(), "application/octet-stream")
