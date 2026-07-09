import json
import os
import shutil

from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from backend.db import get_connection
from backend.parser import parse_resume
from backend.prompt import build_match_prompt
from backend.llm_client import call_llm

app = FastAPI(title="AI Resume JD Matcher")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze")
def analyze_resume(
    resume_file: UploadFile = File(...),
    jd_text: str = Form(...),
    job_title: str = Form("未填写岗位"),
    company_name: str = Form("未填写公司")
):
    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join("uploads", resume_file.filename)

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(resume_file.file, buffer)

    resume_text = parse_resume(file_path)

    prompt = build_match_prompt(resume_text, jd_text)
    result = call_llm(prompt)

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO resumes (file_name, resume_text)
        OUTPUT INSERTED.id
        VALUES (?, ?)
        """,
        resume_file.filename,
        resume_text
    )
    resume_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT INTO jobs (job_title, company_name, jd_text)
        OUTPUT INSERTED.id
        VALUES (?, ?, ?)
        """,
        job_title,
        company_name,
        jd_text
    )
    job_id = cursor.fetchone()[0]

    cursor.execute(
        """
        INSERT INTO analysis_records (
            resume_id, job_id,
            overall_score, skill_score, project_score, education_score, experience_score,
            matched_skills, missing_skills, risk_points, suggestions, interview_questions,
            raw_result
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        resume_id,
        job_id,
        result.get("overall_score", 0),
        result.get("skill_score", 0),
        result.get("project_score", 0),
        result.get("education_score", 0),
        result.get("experience_score", 0),
        json.dumps(result.get("matched_skills", []), ensure_ascii=False),
        json.dumps(result.get("missing_skills", []), ensure_ascii=False),
        json.dumps(result.get("risk_points", []), ensure_ascii=False),
        json.dumps(result.get("suggestions", []), ensure_ascii=False),
        json.dumps(result.get("interview_questions", []), ensure_ascii=False),
        json.dumps(result, ensure_ascii=False)
    )

    conn.commit()

    cursor.close()
    conn.close()

    return result


@app.get("/history")
def get_history():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT TOP 20
            ar.id,
            j.job_title,
            j.company_name,
            ar.overall_score,
            ar.created_at
        FROM analysis_records ar
        JOIN jobs j ON ar.job_id = j.id
        ORDER BY ar.created_at DESC
        """
    )

    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    return [
        {
            "id": row[0],
            "job_title": row[1],
            "company_name": row[2],
            "overall_score": row[3],
            "created_at": str(row[4])
        }
        for row in rows
    ]