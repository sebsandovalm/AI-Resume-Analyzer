
import streamlit as st
import ollama
import json
from pypdf import PdfReader

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.write("Compare your resume against a job description using AI.")

resume_file = st.file_uploader(
    "Upload your resume (PDF)",
    type=["pdf"]
)

job_description = st.text_area(
    "Paste the job description",
    height=200
)

if st.button("Analyze My Resume"):

    if resume_file and job_description:

        reader = PdfReader(resume_file)

        resume_text = ""

        for page in reader.pages:
            resume_text += page.extract_text() or ""

        with st.spinner("AI is analyzing your resume..."):

            prompt = f"""
            Compare this resume against the job description.

            RESUME:
            {resume_text[:10000]}

            JOB DESCRIPTION:
            {job_description[:10000]}

            Return valid JSON with:
            match_score (integer from 0 to 100),
            matching_skills (list),
            missing_skills (list),
            strengths (list),
            improvements (list),
            summary (string).

            Do not invent qualifications.
            """

            response = ollama.chat(
                model="qwen2.5:3b",
                messages=[
                    {"role": "user", "content": prompt}
                ],
                format="json"
            )

            try:
                result = json.loads(
                    response["message"]["content"]
                )

                score = result["match_score"]

                if not isinstance(score, int) or not 0 <= score <= 100:
                    raise ValueError("Invalid score")

                st.subheader("Resume Match Score")
                st.metric("Job Match", f"{score}%")
                st.progress(score / 100)

                st.subheader("Matching Skills")
                st.write(result["matching_skills"])

                st.subheader("Missing Skills")
                st.write(result["missing_skills"])

                st.subheader("Resume Strengths")
                st.write(result["strengths"])

                st.subheader("Recommended Improvements")
                st.write(result["improvements"])

                st.subheader("Improved Professional Summary")
                st.write(result["summary"])

            except (ValueError, KeyError, TypeError, json.JSONDecodeError):
                st.error("Could not process the AI response.")

    else:
        st.warning("Upload your resume and enter a job description.")
