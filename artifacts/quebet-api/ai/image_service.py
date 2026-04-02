"""
Image-Based Circuit Analysis service.

Accepts a base64 image data URL, optionally resizes it with Pillow to keep
payload size reasonable, then calls the AI vision model.
"""

import base64
import io
import logging

from .ai_service import call_ai_with_image
from .image_prompt import build_image_analysis_prompt

logger = logging.getLogger("quebet.image")

# Max long-edge for images sent to the vision model (pixels).
# Larger images are scaled down while preserving aspect ratio.
MAX_EDGE_PX = 1280

# Maximum allowed base64 payload before we reject (≈ 10MB raw image)
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def _resize_image(image_data_url: str) -> str:
    """
    Resize the image to at most MAX_EDGE_PX on the longest edge using Pillow.
    Returns the (possibly re-encoded) data URL.
    Falls back to the original if Pillow is unavailable or the image is already small.
    """
    try:
        from PIL import Image  # type: ignore

        # Decode base64 section
        header, b64data = image_data_url.split(",", 1)
        raw_bytes = base64.b64decode(b64data)

        img = Image.open(io.BytesIO(raw_bytes))
        w, h = img.size
        long_edge = max(w, h)

        if long_edge <= MAX_EDGE_PX:
            logger.info("Image %dx%d — no resize needed", w, h)
            return image_data_url  # already small enough

        scale = MAX_EDGE_PX / long_edge
        new_w, new_h = int(w * scale), int(h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        logger.info("Resized image %dx%d → %dx%d", w, h, new_w, new_h)

        # Determine output format from header ("data:image/jpeg;base64" → "jpeg")
        mime = header.split(";")[0].split("/")[-1].upper()
        if mime not in ("JPEG", "PNG", "WEBP"):
            mime = "JPEG"
        if mime == "JPG":
            mime = "JPEG"

        buf = io.BytesIO()
        img.save(buf, format=mime, quality=85, optimize=True)
        new_b64 = base64.b64encode(buf.getvalue()).decode()
        new_header = f"data:image/{mime.lower()};base64"
        return f"{new_header},{new_b64}"

    except Exception as exc:
        logger.warning("Resize failed (%s) — using original image", exc)
        return image_data_url


def prepare_image(image_data_url: str) -> str:
    """
    Validate and resize an image data URL for AI submission.

    Validates the mime type (jpeg/png/webp only) and size (<10MB),
    then resizes to at most MAX_EDGE_PX. Returns the processed data URL.

    Raises ValueError for invalid/unsupported input.
    """
    if not image_data_url.startswith("data:image/"):
        raise ValueError("Invalid image data URL — must start with data:image/")

    mime_part = image_data_url.split(";")[0]
    allowed_mimes = {"data:image/jpeg", "data:image/jpg", "data:image/png", "data:image/webp"}
    if mime_part not in allowed_mimes:
        raise ValueError(
            f"Unsupported image type '{mime_part}'. "
            "Please upload a JPEG, PNG, or WebP image."
        )

    try:
        b64_data = image_data_url.split(",", 1)[1]
        approx_bytes = len(b64_data) * 3 // 4
    except IndexError:
        raise ValueError("Malformed image data URL — missing base64 content")

    if approx_bytes > MAX_IMAGE_BYTES:
        raise ValueError(
            f"Image is too large ({approx_bytes // (1024*1024):.1f} MB). "
            "Please upload an image smaller than 10 MB."
        )

    logger.info("Preparing image | mime: %s | approx size: %.1f KB", mime_part, approx_bytes / 1024)
    return _resize_image(image_data_url)


def analyse_circuit_image(image_data_url: str) -> dict:
    """
    Run AI vision analysis on a circuit/PCB image.

    Args:
        image_data_url: Full data URL, e.g. "data:image/jpeg;base64,..."

    Returns:
        dict with keys: components_detected, issues, observations

    Raises:
        ValueError  — invalid or unsupported image / bad AI response
        TimeoutError, RuntimeError  — propagated from call_ai_with_image
    """
    # Basic validation
    if not image_data_url.startswith("data:image/"):
        raise ValueError("Invalid image data URL — must start with data:image/")

    mime_part = image_data_url.split(";")[0]
    allowed_mimes = {"data:image/jpeg", "data:image/jpg", "data:image/png", "data:image/webp"}
    if mime_part not in allowed_mimes:
        raise ValueError(
            f"Unsupported image type '{mime_part}'. "
            "Please upload a JPEG, PNG, or WebP image."
        )

    # Check raw size
    try:
        b64_data = image_data_url.split(",", 1)[1]
        approx_bytes = len(b64_data) * 3 // 4
    except IndexError:
        raise ValueError("Malformed image data URL — missing base64 content")

    if approx_bytes > MAX_IMAGE_BYTES:
        raise ValueError(
            f"Image is too large ({approx_bytes // (1024*1024):.1f} MB). "
            "Please upload an image smaller than 10 MB."
        )

    logger.info(
        "Received image for analysis | mime: %s | approx size: %.1f KB",
        mime_part, approx_bytes / 1024,
    )

    # Resize if needed
    processed_url = _resize_image(image_data_url)

    # Build prompt and call vision AI
    prompt = build_image_analysis_prompt()
    result = call_ai_with_image(processed_url, prompt)

    # Normalise — ensure expected keys are present
    return {
        "components_detected": result.get("components_detected", []),
        "issues": result.get("issues", []),
        "observations": result.get("observations", []),
    }
