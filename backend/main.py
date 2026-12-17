import io
import json
import os
from typing import Literal

from dotenv import load_dotenv
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from pypdf import PdfReader

load_dotenv()

app = FastAPI(title="AI Resume Analyser API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CandidateLevel = Literal["Fresher", "Intermediate", "Professional"]


class HumanizedBullet(BaseModel):
    original: str
    humanized: str
    note: str


class ScoreBreakdown(BaseModel):
    matched_must_haves: list[str]
    adjacent_skills_found: list[str]
    key_gaps: list[str]
    reasoning: str


class ResumeAnalysis(BaseModel):
    ats_score: int = Field(ge=0, le=100, description="ATS alignment score from 0 to 100")
    level_fit_summary: str = Field(description="Recruiter-style summary tailored to the chosen candidate level")
    score_breakdown: ScoreBreakdown
    matching_skills: list[str] = Field(description="Skills and strengths already present and relevant")
    missing_keywords: list[str] = Field(description="Important keywords, tools, or competencies missing for this role")
    bullet_rewrites: list[str] = Field(description="3 to 5 concrete bullet-point improvements suited to the candidate level")
    humanized_bullets: list[HumanizedBullet] = Field(
        default_factory=list,
        description="Original -> humanized bullet rewrites when humanize mode is on; empty list when off",
    )
    metric_prompts: list[str] = Field(
        description="Targeted questions asking for real numbers/scope without inventing stats"
    )
    interview_questions: list[str] = Field(
        description="3 to 5 tough interview questions based on gaps or claims"
    )
    recruiter_red_flags_or_tips: list[str] = Field(description="Practical recruiter tips or gaps to fix before applying")
    extracted_text_preview: str = Field(
        default="",
        description="First ~1500 chars of extracted resume text for ATS inspection",
    )


LEVEL_GUIDANCE = {
    "Fresher": (
        "Evaluate like a technical/entry-level recruiter reviewing a Fresher. "
        "Prioritize clear project scope, core fundamentals, internships/coursework, "
        "honest framing (no fake senior claims), and action-oriented bullets."
    ),
    "Intermediate": (
        "Evaluate like a hiring manager reviewing an Intermediate candidate. "
        "Prioritize end-to-end feature ownership, quantifiable outcomes, debugging/testing "
        "discipline, API/system integration details, and practical trade-offs."
    ),
    "Professional": (
        "Evaluate like a senior recruiter/engineering manager reviewing a Professional. "
        "Prioritize architecture/scale decisions, business or operational impact, "
        "cross-team collaboration, reliability/performance metrics, and leadership."
    ),
}


def extract_pdf_text(file_bytes: bytes) -> str:
    reader = PdfReader(io.BytesIO(file_bytes))
    pages = [page.extract_text() or "" for page in reader.pages]
    return "\n".join(pages).strip()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/analyze", response_model=ResumeAnalysis)
async def analyze_resume(
    job_description: str = Form(...),
    candidate_level: CandidateLevel = Form("Fresher"),
    humanize_rewrites: bool = Form(False),
    resume_text: str = Form(""),
    resume_file: UploadFile | None = File(None),
):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")

    extracted_text = resume_text.strip()

    if resume_file is not None and resume_file.filename:
        raw_bytes = await resume_file.read()
        if not resume_file.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Please upload a PDF resume or paste resume text.")
        pdf_text = extract_pdf_text(raw_bytes)
        if pdf_text:
            extracted_text = f"{extracted_text}\n\n{pdf_text}".strip()

    if not extracted_text:
        raise HTTPException(status_code=400, detail="Provide resume text or upload a non-empty PDF resume.")

    if not job_description.strip():
        raise HTTPException(status_code=400, detail="Job description cannot be empty.")

    humanize_block = (
        """
HUMANIZE MODE IS ON:
- Populate `humanized_bullets` with 3 to 5 items containing `original`, `humanized`, and a short `note` explaining what AI-sounding phrasing was removed.
- Make `humanized` sound like a real person wrote it naturally with minimal AI polish.
- Avoid robotic AI clichés and overused buzzwords (such as "spearheaded", "leveraged", "synergized", "seamlessly", "fostered", "orchestrated", "testament to", "cutting-edge", "delve").
- Vary sentence length and structure naturally; use plain, direct action verbs.
- NEVER invent numbers, percentages, user counts, or metrics. Use bracket placeholders like [X%] or [N users] and ask for the real numbers in `metric_prompts`.
"""
        if humanize_rewrites
        else """
HUMANIZE MODE IS OFF:
- Return an empty list `[]` for `humanized_bullets`.
- Still NEVER invent fake numbers or metrics; use bracket placeholders like [X%] only when needed and put real fact-finding questions in `metric_prompts`.
"""
    )

    client = genai.Client(api_key=api_key)

    prompt = f"""
You are an experienced recruiter and ATS evaluation assistant.
Candidate Level Selected: {candidate_level}
Level-Specific Recruiter Lens: {LEVEL_GUIDANCE[candidate_level]}

Explain `score_breakdown` clearly so the user sees why the score happened.
Generate 3 to 5 targeted `interview_questions` probing gaps or claims in the resume.
{humanize_block}

Job Description:
{job_description.strip()}

Resume Content:
{extracted_text[:15000]}
""".strip()

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=ResumeAnalysis,
                temperature=0.3,
            ),
        )
        data = json.loads(response.text)
        data["extracted_text_preview"] = extracted_text[:1500]
        if not humanize_rewrites:
            data["humanized_bullets"] = []
        return data
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"AI analysis failed: {exc}") from exc
