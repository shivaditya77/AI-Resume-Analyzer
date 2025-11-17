# agent.py
# 3-Agent Resume Analyzer using Camel AI + Groq

from camel.models import ModelFactory
from camel.types import ModelPlatformType
from camel.configs import GroqConfig
from camel.agents import ChatAgent
from dotenv import load_dotenv

load_dotenv("api.env")

import os
import re
import json
from typing import Dict, List, Tuple


# --------------------------------------------
# ✅  Create Groq Model (EXACT Syntax Preserved)
# --------------------------------------------
model = ModelFactory.create(
    model_platform=ModelPlatformType.GROQ,
    model_type="meta-llama/llama-4-maverick-17b-128e-instruct",
    model_config_dict=GroqConfig(temperature=0.2).as_dict(),
)

# --------------------------------------------
# 🎭 AGENT 1 — Resume Extraction Agent
# --------------------------------------------
resume_agent = ChatAgent(
    system_message=(
        "You are a professional Resume Analyzer. "
        "Extract resume into STRICT VALID JSON only."
    ),
    model=model
)

# --------------------------------------------
# 🎭 AGENT 2 — ATS Score Agent
# --------------------------------------------
ats_agent = ChatAgent(
    system_message=(
        "You are an ATS scoring engine. Always return STRICT VALID JSON. "
        "No explanation outside JSON."
    ),
    model=model
)

# --------------------------------------------
# 🎭 AGENT 3 — Resume Rewriter Agent
# --------------------------------------------
rewrite_agent = ChatAgent(
    system_message=(
        "You are a world-class resume writer. "
        "Rewrite resume using ATS rules. Return ONLY resume text."
    ),
    model=model
)

# ------------------------------------------------
# FILE PARSER — PDF / DOCX / TXT
# ------------------------------------------------
def extract_text_from_file(file_path: str) -> str:
    if file_path.lower().endswith(".pdf"):
        try:
            from pdfminer.high_level import extract_text
            return extract_text(file_path)
        except:
            return ""
    elif file_path.lower().endswith(".docx"):
        try:
            import docx
            doc = docx.Document(file_path)
            return "\n".join(p.text for p in doc.paragraphs)
        except:
            return ""
    else:
        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                return f.read()
        except:
            return ""


# ------------------------------------------------
# JSON SAFE EXTRACTOR (improved)
# ------------------------------------------------
def _extract_json_blob(text: str) -> str:
    """
    Extract JSON safely even if model adds text before/after JSON.
    """
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        blob = text[start:end+1]
        return blob.strip()
    return "{}"


# ------------------------------------------------
# Agent 1 — Resume JSON Parser
# ------------------------------------------------
def camel_extract_structured(resume_text: str) -> Dict:
    prompt = (
        "Extract the following fields in STRICT VALID JSON ONLY:\n"
        "name, email, phone, location, summary, skills (list), "
        "experiences (list), education (list), certifications (list).\n\n"
        "Resume:\n" + resume_text
    )

    try:
        resp = resume_agent.step(prompt)
        raw = resp.msgs[0].content
        return json.loads(_extract_json_blob(raw))
    except:
        return {"error": "Failed to parse resume JSON"}


# ------------------------------------------------
# Agent 2 — ATS Score Engine (STRICT JSON)
# ------------------------------------------------
def ats_score_agent(resume_text: str, job_description: str = "") -> Dict:
    prompt = f"""
    You are an ATS scoring specialist.

    RETURN STRICT VALID JSON ONLY.
    FORMAT:
    {{
        "ATS Score": number,
        "JD Match %": number,
        "Missing Skills": [],
        "Summary": ""
    }}

    STRICT RULES:
    - NO text outside JSON
    - NO comments
    - NO extra sentences

    Resume:
    {resume_text}

    Job Description:
    {job_description}
    """

    try:
        resp = ats_agent.step(prompt)
        raw = resp.msgs[0].content
        json_data = json.loads(_extract_json_blob(raw))
        return json_data
    except Exception as e:
        return {
            "ATS Score": 0,
            "JD Match %": 0,
            "Missing Skills": [],
            "Summary": f"ATS Agent Failed: {e}"
        }


# ------------------------------------------------
# Agent 3 — Resume Rewriter
# ------------------------------------------------
def groq_rewrite_resume(parsed_json: Dict, job_description: str = "") -> str:
    prompt = (
        "Rewrite this resume into the BEST ATS-optimized format.\n"
        "Use quantified achievements, strong verbs, and JD keywords.\n"
        "RETURN ONLY RESUME TEXT.\n\n"
        f"Resume JSON:\n{json.dumps(parsed_json, indent=2)}\n\n"
        f"Job Description:\n{job_description}"
    )

    try:
        resp = rewrite_agent.step(prompt)
        return resp.msgs[0].content
    except:
        return "Rewrite Failed"


# ------------------------------------------------
# MAIN PIPELINE — ALL 3 AGENTS
# ------------------------------------------------
def analyze_resume(file_path: str, job_description: str = "") -> Dict:
    raw_resume = extract_text_from_file(file_path)

    # Agent 1 → JSON resume
    structured = camel_extract_structured(raw_resume)

    # Agent 2 → ATS scoring
    ats_report = ats_score_agent(raw_resume, job_description)

    # Agent 3 → Rewritten resume
    rewritten_resume = groq_rewrite_resume(structured, job_description)

    return {
        "structured_resume": structured,
        "ats_report": ats_report,
        "rewritten_resume": rewritten_resume
    }


if __name__ == "__main__":
    print("3-agent system loaded successfully!")
