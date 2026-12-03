# Smart Resume Analyzer
 
Parses PDF and DOCX resumes with AI, extracts structured data, and gives each resume a final score against a job description.
 
## Setup
 
```bash
git clone https://github.com/<your-username>/ai-resume-parser.git
cd resumeparser
uv sync
```
 
Create a `.env` file with your API key:
 
```
GROQ_API_KEY=your_groq_api_key_here
QDRANT_API_KEY=your_qdrant_api_key_here
QDRANT_URL=your_qdrant_url_here
```
 
## Usage
 
1. Put the job description in `job_description.txt`.
2. Add resumes (`.pdf` or `.docx`) to the `resumes/` folder.
3. Run:
 
```bash
uv run python resume_parser.py
```
 
## Sample Resumes
 
`resumes/` has fictional resumes at four levels (fresher to senior) in PDF and DOCX for testing.
 
