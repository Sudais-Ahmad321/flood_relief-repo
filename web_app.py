from pathlib import Path
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from src.config import get_settings
from src.engine import ReliefOpsEngine

app = FastAPI(title="ReliefOps Mission Control", version="2026.1")
OUTPUT_DIR = Path("output")
STATIC_DIR = Path("static")

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", response_class=HTMLResponse)
def index():
    return (STATIC_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/api/state")
def get_state():
    engine = ReliefOpsEngine(output_dir=OUTPUT_DIR)
    settings = get_settings()
    session = engine.load_session()
    return {
        "has_state": session is not None,
        "provider": settings.provider,
        "model": settings.active_model,
        "session": session,
    }


@app.post("/api/ingest")
async def ingest_message(
    file: UploadFile = File(default=None),
    text: str = Form(default=""),
):
    raw_text = ""
    if file is not None:
        raw_bytes = await file.read()
        raw_text = raw_bytes.decode("utf-8", errors="replace")
    elif text and text.strip():
        raw_text = text.strip()
    else:
        raise HTTPException(status_code=400, detail="Provide a .txt file or message text.")

    try:
        engine = ReliefOpsEngine(output_dir=OUTPUT_DIR)
        result = engine.ingest_text(raw_text)
        return JSONResponse(result)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/reset")
def reset_session():
    engine = ReliefOpsEngine(output_dir=OUTPUT_DIR)
    engine.reset_session()
    return {"status": "reset_ok"}


@app.get("/api/export")
def download_export():
    export_path = OUTPUT_DIR / "final_plan_and_trace.txt"
    if not export_path.exists():
        raise HTTPException(status_code=404, detail="No plan generated yet.")
    return FileResponse(
        path=str(export_path),
        filename="final_plan_and_trace.txt",
        media_type="text/plain",
    )
