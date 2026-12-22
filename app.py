import re
import streamlit as st
from pypdf import PdfReader
from docx import Document

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

SKILLS = [
    "python", "java", "javascript", "typescript", "react",
    "node.js", "html", "css", "sql", "mysql", "mongodb",
    "machine learning", "deep learning", "data analysis",
    "excel", "power bi", "tableau", "aws", "azure",
    "docker", "git", "communication", "leadership",
    "project management", "marketing", "sales",
    "accounting", "financial analysis", "problem solving",
    "customer service", "teamwork", "fastapi", "django",
    "flask", "api", "testing", "cybersecurity"
]


def extract_text(uploaded_file):
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        return "\n".join(
            page.extract_text() or "" for page in reader.pages
        )

    if file_name.endswith(".docx"):
        document = Document(uploaded_file)
        return "\n".join(
            paragraph.text for paragraph in document.paragraphs
        )

    if file_name.endswith(".txt"):
        return uploaded_file.getvalue().decode("utf-8", errors="ignore")

    raise ValueError("Unsupported file format.")


def clean_text(text):
    return re.sub(r"\s+", " ", text.lower()).strip()


def find_skills(text):
    cleaned = clean_text(text)
    found = []

    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, cleaned):
            found.append(skill)

    return sorted(set(found))


def analyze_resume(resume_text, job_text):
    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_text)

    if not job_skills:
        return None

    matched = [skill for skill in job_skills if skill in resume_skills]
    missing = [skill for skill in job_skills if skill not in resume_skills]

    score = round((len(matched) / len(job_skills)) * 100)

    suggestions = []

    if missing:
        suggestions.append(
            "Consider adding relevant experience or evidence for: "
            + ", ".join(missing)
            + ". Only include skills you genuinely have."
        )

    if len(resume_text.split()) < 100:
        suggestions.append(
            "Your resume text appears short. Consider adding more detail "
            "about your experience, education and achievements."
        )

    if not re.search(r"\b(experience|work history|employment)\b",
                     resume_text.lower()):
        suggestions.append(
            "Consider including a clear work experience section."
        )

    if not re.search(r"\b(education|degree|university|college)\b",
                     resume_text.lower()):
        suggestions.append(
            "Consider adding your education details."
        )

    if not suggestions:
        suggestions.append(
            "Good keyword alignment. Review the resume for clarity, "
            "accuracy and measurable achievements."
        )

    return {
        "score": score,
        "matched": matched,
        "missing": missing,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "suggestions": suggestions
    }


# ---------- DESIGN ----------

st.markdown("""
<style>
.stApp {
    background: #f5f7fb;
}
.main .block-container {
    max-width: 1100px;
    padding-top: 2rem;
}
.hero {
    background: linear-gradient(120deg, #172554, #2563eb);
    padding: 35px;
    border-radius: 18px;
    color: white;
    margin-bottom: 25px;
}
.hero h1 {
    color: white;
    font-size: 38px;
    margin-bottom: 8px;
}
.hero p {
    color: #dbeafe;
    font-size: 16px;
}
.metric-card {
    background: white;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
    padding: 20px;
    text-align: center;
}
.metric-number {
    font-size: 30px;
    font-weight: 700;
    color: #1d4ed8;
}
.metric-label {
    color: #64748b;
    font-size: 14px;
}
.section-card {
    background: white;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #e5e7eb;
    margin-bottom: 18px;
}
.small-note {
    color: #64748b;
    font-size: 13px;
}
</style>
""", unsafe_allow_html=True)


# ---------- HEADER ----------

st.markdown("""
<div class="hero">
    <h1>📄 AI Resume Analyzer</h1>
    <p>Understand your resume. Discover skill gaps. Improve your job match.</p>
</div>
""", unsafe_allow_html=True)


# ---------- INPUTS ----------

left, right = st.columns(2)

with left:
    st.markdown("### 01. Upload your resume")
    uploaded_file = st.file_uploader(
        "Choose PDF, DOCX or TXT",
        type=["pdf", "docx", "txt"]
    )

with right:
    st.markdown("### 02. Job description")
    job_description = st.text_area(
        "Paste the job description here",
        height=190,
        placeholder="Paste the job requirements and responsibilities..."
    )

st.write("")

analyze_button = st.button(
    "Analyze My Resume →",
    type="primary",
    use_container_width=True
)


# ---------- ANALYSIS ----------

if analyze_button:

    if uploaded_file is None:
        st.error("Please upload your resume first.")

    elif not job_description.strip():
        st.error("Please enter a job description.")

    else:
        try:
            resume_text = extract_text(uploaded_file)

            if not resume_text.strip():
                st.error(
                    "No readable text found. Please upload a text-based "
                    "PDF or DOCX file."
                )
                st.stop()

            result = analyze_resume(resume_text, job_description)

            if result is None:
                st.warning(
                    "No supported skills were detected in the job description. "
                    "Try including specific technical or professional skills."
                )
                st.stop()

            st.divider()
            st.markdown("## Your Analysis Results")

            score = result["score"]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-number">{score}%</div>
                    <div class="metric-label">Keyword Match</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-number">{len(result["matched"])}</div>
                    <div class="metric-label">Matched Skills</div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-number">{len(result["missing"])}</div>
                    <div class="metric-label">Missing Skills</div>
                </div>
                """, unsafe_allow_html=True)

            st.write("")
            st.markdown("### Resume Match Score")
            st.progress(score)
            st.caption(
                "This score measures detected keyword overlap, "
                "not your actual probability of getting hired."
            )

            matched_col, missing_col = st.columns(2)

            with matched_col:
                st.markdown('<div class="section-card">',
                            unsafe_allow_html=True)
                st.markdown("### ✅ Matched Skills")

                if result["matched"]:
                    for skill in result["matched"]:
                        st.success(skill.title())
                else:
                    st.write("No matching skills detected.")

                st.markdown("</div>", unsafe_allow_html=True)

            with missing_col:
                st.markdown('<div class="section-card">',
                            unsafe_allow_html=True)
                st.markdown("### ⚠️ Skills to Review")

                if result["missing"]:
                    for skill in result["missing"]:
                        st.warning(skill.title())
                else:
                    st.write("No missing skills detected.")

                st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("### 💡 Improvement Suggestions")

            for suggestion in result["suggestions"]:
                st.info(suggestion)

            st.markdown("### Skills Detected in Your Resume")
            if result["resume_skills"]:
                st.write(", ".join(
                    skill.title() for skill in result["resume_skills"]
                ))
            else:
                st.write("No supported skills detected.")

            report = f"""RESUME ANALYSIS REPORT

Keyword Match: {score}%

Matched Skills:
{", ".join(result["matched"]) or "None"}

Skills to Review:
{", ".join(result["missing"]) or "None"}

Suggestions:
""" + "\n".join(
                "- " + item for item in result["suggestions"]
            )

            st.download_button(
                "Download Analysis Report",
                data=report,
                file_name="resume_analysis.txt",
                mime="text/plain",
                use_container_width=True
            )

        except Exception as error:
            st.error(f"Could not analyze the file: {error}")


st.divider()
st.markdown(
    '<p class="small-note">Built as an open-source project. '
    'Your resume is processed in this app session and is not intentionally '
    'saved to a database.</p>',
    unsafe_allow_html=True
)
