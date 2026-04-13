"""Custom Pydantic validators if needed."""

import re

def validate_phone(phone: str) -> str:
    # Basic cleanup
    clean = re.sub(r"[^\d+]", "", phone)
    if len(clean) < 5 or len(clean) > 20:
        raise ValueError("Invalid phone number length")
    return clean


def validate_answer_for_question(
    question: Any, 
    answer_data: dict, 
    db: Any | None = None,
    all_answers: list[dict] | None = None
) -> None:
    """
    Validates an answer against the question's type and rules.
    Raises ValueError if invalid.
    """
    q_type = question.type
    options = {opt.value for opt in question.options}
    
    # 1. Conditional Visibility / Trigger Logic
    is_hidden = False
    if question.linked_question_id and all_answers:
        # Find the parent answer
        parent_ans = next(
            (a for a in all_answers if str(a.get("question_id")) == str(question.linked_question_id)), 
            None
        )
        if parent_ans:
            p_val = parent_ans.get("answer_text") or parent_ans.get("answer_options")
            # If trigger value is set, and user didn't pick it, this question is effectively hidden
            if question.trigger_value and p_val != question.trigger_value:
                is_hidden = True

    is_empty = (
        not answer_data.get("answer_text") and 
        not answer_data.get("answer_options") and 
        answer_data.get("answer_numeric") is None and
        not answer_data.get("answer_json")
    )
    
    # If hidden, it shouldn't be required and shouldn't have data
    if is_hidden:
        if not is_empty:
             # Depending on policy, we might allow it or strip it. 
             # For hardening, we reject data for hidden questions to prevent payload bloat.
             raise ValueError(f"Question '{question.question_text}' is hidden by logic and should not have an answer")
        return

    if question.required and is_empty:
        raise ValueError(f"Question '{question.question_text}' is required")

    if is_empty:
        return

    # 2. Type specific validation
    if q_type in ("mcq", "mcq_single", "dichotomous"):
        val = answer_data.get("answer_text")
        if val not in options:
            raise ValueError(f"Invalid option '{val}' for {q_type} question")
            
    elif q_type in ("multi_select", "mcq_multi"):
        vals = answer_data.get("answer_options") or []
        if not isinstance(vals, list):
            raise ValueError(f"Multi-select question requires a list of options")
        if len(vals) == 0 and question.required:
            raise ValueError(f"At least one option must be selected for '{question.question_text}'")
        for v in vals:
            if v not in options:
                raise ValueError(f"Invalid option '{v}' for {q_type} question")
                
    elif q_type == "likert":
        val = answer_data.get("answer_text")
        # Likert options must be strictly within predefined set
        if val not in options:
            raise ValueError(f"Invalid Likert scale value '{val}'. Must be one of: {', '.join(options)}")
            
    elif q_type == "matrix":
        val_json = answer_data.get("answer_json")
        if not val_json or not isinstance(val_json, dict):
            raise ValueError(f"Matrix question requires a JSON object mapping rows to columns")
        
        # Matrix validation: check if metadata defines allowed rows/cols
        meta = question.metadata_json or {}
        allowed_rows = set(meta.get("rows", []))
        allowed_cols = set(meta.get("columns", []))
        
        if allowed_rows or allowed_cols:
            for row, col in val_json.items():
                if allowed_rows and row not in allowed_rows:
                    raise ValueError(f"Invalid row '{row}' in matrix answer")
                if allowed_cols and col not in allowed_cols:
                    raise ValueError(f"Invalid column value '{col}' for row '{row}'")
            
    elif q_type == "numeric":
        try:
            val = float(answer_data.get("answer_numeric"))
        except (TypeError, ValueError):
            raise ValueError(f"Numeric answer required for '{question.question_text}'")
            
        meta = question.metadata_json or {}
        if "min" in meta and val < meta["min"]:
            raise ValueError(f"Value {val} is below minimum {meta['min']}")
        if "max" in meta and val > meta["max"]:
            raise ValueError(f"Value {val} is above maximum {meta['max']}")
            
    elif q_type in ("text", "long_text", "text_short", "text_long"):
        val = answer_data.get("answer_text")
        if not val or len(str(val).strip()) == 0:
            raise ValueError(f"Text answer cannot be empty")
        
        meta = question.metadata_json or {}
        if "max_length" in meta and len(str(val)) > meta["max_length"]:
            raise ValueError(f"Text length exceeds maximum of {meta['max_length']} characters")
            
    elif q_type in ("photo", "video", "document"):
        val = answer_data.get("answer_text")
        if not val:
            raise ValueError(f"Media reference required for {q_type} question")
        
        # Verify media exists if DB is provided
        if db:
            from app.models.media import Media
            media = db.query(Media).filter(Media.id == val).first()
            if not media:
                # Also try by filename/path if val isn't a direct ID
                media = db.query(Media).filter(Media.file_path.contains(val)).first()
            
            if not media:
                raise ValueError(f"Media file '{val}' not found in system. Please upload first.")
            
    elif q_type == "geo_auto":
        val_json = answer_data.get("answer_json")
        if not val_json or "latitude" not in val_json or "longitude" not in val_json:
            raise ValueError(f"Geo-location (latitude/longitude) required for {q_type}")
        try:
            lat = float(val_json["latitude"])
            lng = float(val_json["longitude"])
            if not (-90 <= lat <= 90) or not (-180 <= lng <= 180):
                raise ValueError("Invalid GPS coordinates")
        except (TypeError, ValueError):
            raise ValueError("GPS coordinates must be numeric")
