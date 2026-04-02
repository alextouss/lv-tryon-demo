import os
import base64
import traceback

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse, RedirectResponse

from tryon_agent.tools import generate_tryon

app = FastAPI()


@app.get("/")
async def root():
    return RedirectResponse("/index.html")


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
