import os
import traceback
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from tryon_agent.tools import generate_tryon

app = FastAPI()

STATIC_DIR = Path(__file__).parent / "static"


@app.get("/")
async def index():
    return FileResponse(STATIC_DIR / "index.html")


@app.post("/api/try-on")
async def try_on_endpoint(
    person_image: UploadFile = File(...),
    garment_image: UploadFile = File(...),
):
    try:
        person_bytes = await person_image.read()
        garment_bytes = await garment_image.read()

        result = generate_tryon(
            person_bytes=person_bytes,
            person_mime=person_image.content_type or "image/jpeg",
            garment_bytes=garment_bytes,
            garment_mime=garment_image.content_type or "image/jpeg",
        )

        if result["status"] == "success":
            return JSONResponse({
                "status": "success",
                "image_base64": result["image_base64"],
                "mime_type": result["mime_type"],
            })

        return JSONResponse(
            {"status": "error", "error": result.get("error", "Unknown error")},
            status_code=500,
        )

    except Exception as e:
        traceback.print_exc()
        return JSONResponse(
            {"status": "error", "error": str(e)},
            status_code=500,
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
