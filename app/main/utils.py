import re
import spacy

# Load small English model for text analysis
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    from spacy.cli import download
    download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")


def parse_resume(text):
    """Extract basic information like skills, experience, and education from resume text."""
    doc = nlp(text)

    skills = []
    experience = []
    education = []

    # Very simple keyword-based extraction (can be expanded)
    skill_keywords = ["python", "java", "sql", "machine learning", "data analysis", "excel", "communication"]
    edu_keywords = ["bachelor", "master", "phd", "university", "college"]
    exp_keywords = ["experience", "intern", "developer", "manager", "engineer"]

    for token in doc:
        token_text = token.text.lower()
        if any(word in token_text for word in skill_keywords):
            skills.append(token_text)
        if any(word in token_text for word in edu_keywords):
            education.append(token_text)
        if any(word in token_text for word in exp_keywords):
            experience.append(token_text)

    return {
        "skills": list(set(skills)),
        "experience": list(set(experience)),
        "education": list(set(education)),
    }


def parse_job_description(description, responsibilities, experience, skills, education):
    """Combine job inputs into one structured dictionary."""
    job_text = " ".join([description, responsibilities, experience, skills, education]).lower()

    return {
        "skills": re.findall(r"\b[a-zA-Z]+\b", skills.lower()),
        "experience": re.findall(r"\b[a-zA-Z]+\b", experience.lower()),
        "education": re.findall(r"\b[a-zA-Z]+\b", education.lower()),
        "text": job_text
    }


def score_resume(resume_data, job_data):
    """Compute simple overlap-based matching scores between resume and job description."""
    def overlap(list1, list2):
        if not list1 or not list2:
            return 0
        return len(set(list1) & set(list2)) / len(set(list2)) * 100

    skills_score = overlap(resume_data["skills"], job_data["skills"])
    experience_score = overlap(resume_data["experience"], job_data["experience"])
    education_score = overlap(resume_data["education"], job_data["education"])

    total_score = round((skills_score + experience_score + education_score) / 3, 2)

    return {
        "total_score": total_score,
        "skills_score": round(skills_score, 2),
        "experience_score": round(experience_score, 2),
        "education_score": round(education_score, 2),
        "entity_score": total_score  # compatibility with routes.py
    }


def generate_feedback(resume_data, job_data):
    """Generate basic feedback comparing resume and job requirements."""
    feedback = []

    if not resume_data["skills"]:
        feedback.append("Add relevant skills to your resume.")
    else:
        missing_skills = set(job_data["skills"]) - set(resume_data["skills"])
        if missing_skills:
            feedback.append(f"Consider adding these skills: {', '.join(missing_skills)}")

    if not resume_data["education"]:
        feedback.append("Include your education details clearly.")
    if not resume_data["experience"]:
        feedback.append("Add professional experience or project details.")

    return " ".join(feedback) if feedback else "Your resume matches the job well!"
