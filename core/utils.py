import PyPDF2
import io

from core.models import JobPosting

def parse_resume(resume_file):
    # The file is a Django UploadedFile object
    reader = PyPDF2.PdfReader(resume_file)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    
    # Simple keyword extraction (can be improved with NLP)
    skills = []
    # A simple list of skills to match
    skill_keywords = ['Python', 'Django', 'React', 'JavaScript', 'MySQL', 'SQL']
    for keyword in skill_keywords:
        if keyword.lower() in text.lower():
            skills.append(keyword)
            
    return {"raw_text": text, "skills": skills}

def get_job_recommendations(applicant_skills):
    # Example: Simple keyword-based matching
    recommended_jobs = []
    all_jobs = JobPosting.objects.filter(is_approved=True)
    
    for job in all_jobs:
        job_skills = [s.strip().lower() for s in job.skills_required.split(',')]
        match_score = len(set(applicant_skills) & set(job_skills))
        if match_score > 0:
            recommended_jobs.append((job, match_score))
            
    # Sort by match score
    return sorted(recommended_jobs, key=lambda x: x[1], reverse=True)