import os
import json
from pathlib import Path
import time 

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel

from schema import JobD, Resume, MatchResult

from pypdf import PdfReader
from docx import Document


# API SETUP

load_dotenv()

my_api_key = os.getenv("GROQ_API_KEY")

if not my_api_key:
    raise ValueError("GROQ_API_KEY is not set.")

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"


# JOB DESCRIPTION EXTRACTION

with open("job_description.txt", "r", encoding="utf-8") as file:
    job_description = file.read()

jobd_schema = JobD.model_json_schema()

with open("prompts/job_extraction.txt", "r", encoding="utf-8") as file:
    system_prompt = file.read()

system_prompt = system_prompt.replace(
    "{schema}", json.dumps(jobd_schema, indent=2)
)

user_prompt = f"""
Analyze the following job description:

{job_description}
"""

messages = [
    {"role": "system", "content": system_prompt},
    {"role": "user", "content": user_prompt}
]

response_format = {"type": "json_object"}

response = client.chat.completions.create(
    model=model,
    messages=messages,
    response_format=response_format
)

answer = response.choices[0].message.content

job_data = json.loads(answer)

job = JobD(**job_data)

print("Job Requirements:")
print(job.minimum_experience)
print(job.education_requirements)


# RESUME EXTRACTION

resume_schema = Resume.model_json_schema()


def parse_resume(resume_text):

    with open("prompts/resume_extraction.txt", "r", encoding="utf-8") as file:
        system_prompt = file.read()

    system_prompt = system_prompt.replace(
        "{schema}", json.dumps(resume_schema, indent=2)
    )

    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    parsed_resume = Resume(**data)

    return parsed_resume


# PDF EXTRACTION

def read_pdf(file_path):

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"

    return text


# DOCX EXTRACTION

def read_docx(file_path):

    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text += paragraph.text + "\n"

    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# READ RESUME

def read_resume(file_path):

    if file_path.suffix.lower() == ".pdf":
        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":
        return read_docx(file_path)

    else:
        return None


# SCORE RESUME
match_schema = MatchResult.model_json_schema()

def final_score(job: JobD, resume: Resume):

    with open("prompts/resume_scoring.txt", "r", encoding="utf-8") as file:
        system_prompt = file.read()

    system_prompt = system_prompt.replace(
        "{schema}", json.dumps(match_schema, indent=2)
    )

    user_prompt = f"""
    JOB DESCRIPTION:
    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:
    {resume.model_dump_json(indent=2)}
    """

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format={"type": "json_object"}
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    result = MatchResult(**data)

    return result

    

# PROCESS ALL RESUMES

resume_folder = Path("resumes")

all_results = []

for filepath in resume_folder.iterdir():

    if filepath.is_file() and filepath.suffix.lower() in [".pdf", ".docx"]:

        print(f"Processing: {filepath.name}")

        resume_text = read_resume(filepath)

        if not resume_text or not resume_text.strip():
            print("No text extracted. Skipping.")
            continue

        parsed_resume = parse_resume(resume_text)

        print("Candidate:", parsed_resume.name)

        time.sleep(5)
        result = final_score(job,parsed_resume)
        time.sleep(5)
        print("Score:", result.score)
        all_results.append({
            "name": parsed_resume.name,
            "score": result.score,
            "details": result.details
        })

all_results.sort(key=lambda x: x["score"], reverse=True)
