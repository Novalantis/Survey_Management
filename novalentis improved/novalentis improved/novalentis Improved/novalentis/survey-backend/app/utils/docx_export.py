"""Word (.docx) export utility."""

import io
from typing import Any
from docx import Document
from docx.shared import Pt, Inches


def generate_docx(responses: list[Any]) -> io.BytesIO:
    doc = Document()
    doc.add_heading("Survey Export Report", level=1)
    
    for r in responses:
        doc.add_heading(f"Response ID: {r.id}", level=2)
        doc.add_paragraph(f"Survey: {r.survey.title if r.survey else 'Unknown'} (ID: {r.survey_id})")
        doc.add_paragraph(f"Surveyor: {r.user.name if r.user else 'Unknown'}")
        doc.add_paragraph(f"Status: {r.status}")
        captured = r.captured_at.strftime("%Y-%m-%d %H:%M:%S") if r.captured_at else "N/A"
        doc.add_paragraph(f"Captured At: {captured}")
        
        doc.add_heading("Answers:", level=3)
        for ans in r.answers:
            q_text = ans.question.question_text if ans.question else "Unknown Question"
            
            val = "No Answer"
            if ans.answer_text:
                val = ans.answer_text
            elif ans.answer_options:
                val = ", ".join(ans.answer_options)
            elif ans.answer_numeric is not None:
                val = str(ans.answer_numeric)
            elif ans.answer_json:
                val = str(ans.answer_json)
            elif ans.answer_file_url:
                val = ans.answer_file_url

            p = doc.add_paragraph()
            p.add_run(f"Q: {q_text}").bold = True
            p.add_run(f"\nA: {val}")

        if r.media:
            doc.add_heading("Media Links:", level=3)
            for m in r.media:
                doc.add_paragraph(f"- {m.file_type}: {m.file_url}")
                
        doc.add_page_break()

    stream = io.BytesIO()
    doc.save(stream)
    stream.seek(0)
    return stream
