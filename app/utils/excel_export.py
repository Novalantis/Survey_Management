"""Excel export utility."""

import io
from typing import Any
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill


def generate_excel(responses: list[Any]) -> io.BytesIO:
    wb = Workbook()
    
    # ── Sheet 1: Raw Responses ──────────────────────────────────────────────
    ws_raw = wb.active
    if ws_raw is not None:
        ws_raw.title = "Raw Responses"
        
        headers = [
            "Response ID", "Survey ID", "Survey Title", "Surveyor Name", 
            "Status", "Captured At", "Latitude", "Longitude"
        ]
        
        # Determine dynamic question columns
        # In a real heavy-duty scale we'd fetch the survey question list, 
        # but here we build it from the answers provided in the result set to handle dynamic exports
        question_headers = {} # header_text -> col_index
        col_idx = len(headers) + 1
        
        for r in responses:
            for ans in r.answers:
                if ans.question and ans.question.question_text not in question_headers:
                    question_headers[ans.question.question_text] = col_idx
                    headers.append(ans.question.question_text)
                    col_idx += 1
                    
        # Write headers
        for col_num, header_title in enumerate(headers, 1):
            cell = ws_raw.cell(row=1, column=col_num, value=header_title)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="D3D3D3", end_color="D3D3D3", fill_type="solid")
            
        # Write data
        for row_idx, r in enumerate(responses, 2):
            ws_raw.cell(row=row_idx, column=1, value=str(r.id))
            ws_raw.cell(row=row_idx, column=2, value=str(r.survey_id))
            ws_raw.cell(row=row_idx, column=3, value=r.survey.title if r.survey else "")
            ws_raw.cell(row=row_idx, column=4, value=r.user.name if r.user else "")
            ws_raw.cell(row=row_idx, column=5, value=r.status)
            ws_raw.cell(row=row_idx, column=6, value=r.captured_at.strftime("%Y-%m-%d %H:%M:%S") if r.captured_at else "")
            ws_raw.cell(row=row_idx, column=7, value=float(r.latitude) if r.latitude else "")
            ws_raw.cell(row=row_idx, column=8, value=float(r.longitude) if r.longitude else "")
            
            for ans in r.answers:
                if ans.question and ans.question.question_text in question_headers:
                    q_col = question_headers[ans.question.question_text]
                    val = ""
                    if ans.answer_text:
                        val = ans.answer_text
                    elif ans.answer_options:
                        val = ", ".join(ans.answer_options)
                    elif ans.answer_numeric is not None:
                        val = str(ans.answer_numeric)
                    elif ans.answer_json:
                        val = str(ans.answer_json)
                    elif ans.answer_file_url:
                        val = "File Uploaded"
                        
                    ws_raw.cell(row=row_idx, column=q_col, value=val)

    stream = io.BytesIO()
    wb.save(stream)
    stream.seek(0)
    return stream
