# AI Resume Analyser

An AI-powered resume analyser that parses PDF or plain-text resumes against a target job description using **Fresher**, **Intermediate**, and **Professional** recruiter lenses to return structured feedback in seconds.

## Live Demo
- **Frontend (Netlify):** https://ai-resume-analyser-and-helper.netlify.app
- **Backend API (Render):**https://ai-resume-analyser-8ep3.onrender.com
 **Health Check:** https://ai-resume-analyser-8ep3.onrender.com/heath
> **Note on Render Free Tier:** The backend runs on Render's free plan and spins down after 15 minutes of inactivity. The first request after idle time may take ~50–60 seconds to wake up.

## Key Features
- **Recruiter Lenses:** Tailors evaluation criteria for **Fresher**, **Intermediate**, or **Professional** roles.
- **PDF & Text Parsing:** Upload a `.pdf` resume (`pypdf`) or paste resume text directly alongside a job description.
- **Structured AI Feedback:** Returns a match score, matching skills, missing keywords, rewritten bullet points, and actionable recruiter tips.
- **Decoupled Architecture:** Static frontend hosted on Netlify communicating with a FastAPI REST backend on Render.

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn, `pypdf`, `google-genai`
- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Deployment:** Render (Backend Web Service), Netlify (Frontend Static Hosting)

## How It Works
`Frontend (Netlify)` → sends resume & job description → `FastAPI Backend (Render)` → extracts text & prompts `Gemini API` → returns structured JSON analysis to the browser.

## Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/navodita2006/AI-Resume-Analyser.git
   cd ai-resume-analyser