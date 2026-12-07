
import os
import requests
import streamlit as st


def get_ocr_api_key():
    # First check Streamlit Cloud Secrets
    try:
        api_key = st.secrets.get("OCR_SPACE_API_KEY")
        if api_key:
            return api_key
    except Exception:
        pass

    # Then check local .env environment variable
    return os.getenv("OCR_SPACE_API_KEY")


def extract_text_from_image(image_file):
    api_key = get_ocr_api_key()

    if not api_key:
        raise ValueError(
            "OCR API key is missing. Add OCR_SPACE_API_KEY "
            "to Streamlit Cloud Secrets or your local .env file."
        )

    response = requests.post(
        "https://api.ocr.space/parse/image",
        data={
            "apikey": api_key,
            "language": "eng",
            "isOverlayRequired": False,
        },
        files={
            "file": (
                image_file.name,
                image_file.getvalue(),
                image_file.type,
            )
        },
        timeout=60,
    )

    response.raise_for_status()
    result = response.json()

    if result.get("IsErroredOnProcessing"):
        raise RuntimeError(
            str(result.get("ErrorMessage", "OCR processing failed"))
        )

    parsed_results = result.get("ParsedResults", [])

    text = "\n".join(
        item.get("ParsedText", "")
        for item in parsed_results
    ).strip()

    if not text:
        raise ValueError(
            "No text found. Try a clearer image."
        )

    return text
