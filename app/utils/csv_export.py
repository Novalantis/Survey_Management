"""CSV export utility."""

import csv
import io
from typing import Any


def generate_csv(responses: list[Any]) -> io.BytesIO:
    stream = io.StringIO()
    writer = csv.writer(stream)
    
    headers = [
        "Response ID", "Survey ID", "Survey Title", "Surveyor Name", 
        "Status", "Captured At", "Latitude", "Longitude"
    ]
    
    question_headers = {}
    col_idx = len(headers)
    
    for r in responses:
        for ans in r.answers:
            if ans.question and ans.question.question_text not in question_headers:
                question_headers[ans.question.question_text] = col_idx
                headers.append(ans.question.question_text)
                col_idx += 1
                
    writer.writerow(headers)
    
    for r in responses:
        row = [
            str(r.id),
            str(r.survey_id),
            r.survey.title if r.survey else "",
            r.user.name if r.user else "",
            r.status,
            r.captured_at.strftime("%Y-%m-%d %H:%M:%S") if r.captured_at else "",
            str(float(r.latitude)) if r.latitude else "",
            str(float(r.longitude)) if r.longitude else ""
        ]
        
        # Pad row to match headers length
        row.extend([""] * (len(headers) - len(row)))
        
        for ans in r.answers:
            if ans.question and ans.question.question_text in question_headers:
                q_pos = question_headers[ans.question.question_text]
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
                row[q_pos] = val
                
        writer.writerow(row)
        
    binary_stream = io.BytesIO(stream.getvalue().encode("utf-8"))
    binary_stream.seek(0)
    return binary_stream
