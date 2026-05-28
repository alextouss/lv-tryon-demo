import os
import base64
import tempfile


def _setup_credentials():
    """Write credentials JSON from env var to a temp file if needed."""
    creds_json = os.environ.get("GCP_CREDENTIALS_JSON")
    if creds_json and not os.environ.get("GOOGLE_APPLICATION_CREDENTIALS"):
        fd, path = tempfile.mkstemp(suffix=".json")
        with os.fdopen(fd, "w") as f:
            f.write(creds_json)
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = path


def generate_tryon(person_bytes: bytes, person_mime: str,
                   garment_bytes: bytes, garment_mime: str) -> dict:
    """Call Vertex AI virtual-try-on-001 directly with raw image bytes.

    Returns:
        dict with 'status' and either 'image_base64'/'mime_type' or 'error'.
    """
    try:
        from google import genai
        from google.genai import types

        _setup_credentials()
        client = genai.Client(
            vertexai=True,
            project=os.environ["GOOGLE_CLOUD_PROJECT"],
            location=os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1"),
        )

        result = client.models.recontext_image(
            model="virtual-try-on-001",
            source=types.RecontextImageSource(
                person_image=types.Image(image_bytes=person_bytes, mime_type=person_mime),
                product_images=[
                    types.ProductImage(
                        product_image=types.Image(image_bytes=garment_bytes, mime_type=garment_mime)
                    )
                ],
            ),
        )

        generated = result.generated_images[0].image
        img_b64 = base64.b64encode(generated.image_bytes).decode("utf-8")
        mime = generated.mime_type or "image/png"

        return {
            "status": "success",
            "image_base64": img_b64,
            "mime_type": mime,
        }

    except Exception as e:
        return {"status": "error", "error": str(e)}
