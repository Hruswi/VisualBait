from __future__ import annotations

from src.preprocessing import clean_text, combine_email_text, is_valid_message


def prepare_message(message: str, subject: str | None = None) -> str:
    """Return the exact project preprocessing input format."""
    if not isinstance(message, str):
        raise ValueError("message must be a string")

    text = combine_email_text(subject, message) if subject is not None else message
    if not isinstance(text, str) or not is_valid_message(text):
        raise ValueError("The message is empty.")
    return text


def clean_for_inference(message: str) -> str:
    """Apply the same clean_text function embedded in the saved pipeline."""
    if not isinstance(message, str):
        raise ValueError("message must be a string")
    cleaned = clean_text(message)
    if not cleaned:
        raise ValueError("The message is empty after preprocessing.")
    return cleaned
