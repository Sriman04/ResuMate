import streamlit as st
from utils.parser import parse_resume
from utils.question_generator import generate_questions
import os
import tempfile

st.set_page_config(page_title="Resume Parser & Question Generator", layout="wide")

st.title("Resume Parser and Interview Question Generator")
st.write("Upload a PDF resume to extract skills and projects, and generate relevant interview questions.")

# Debug mode toggle
debug_mode = st.checkbox("Enable debug mode (shows extracted text)")

uploaded_file = st.file_uploader("Choose a PDF resume", type="pdf")

if uploaded_file is not None:
    try:
        with st.spinner("Parsing resume and generating questions..."):
            # Use tempfile for safer temporary file handling
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getbuffer())
                tmp_path = tmp_file.name
            
            # Parse resume
            skills, projects = parse_resume(tmp_path)
            
            # Generate questions
            questions = generate_questions(skills, projects)
            
            # Clean up
            os.unlink(tmp_path)
            
            # Display results
            st.subheader("Extracted Skills")
            if skills:
                st.success(f"Found {len(skills)} skills:")
                for skill in skills:
                    st.write(f"• {skill}")
            else:
                st.warning("No skills identified.")
                st.info("This could be because:")
                st.write("- The PDF is scanned (image-based) and OCR didn't work well")
                st.write("- Skills are not in our database")
                st.write("- The resume format is unconventional")
            
            st.subheader("Extracted Projects")
            if projects:
                st.success(f"Found {len(projects)} projects:")
                for i, proj in enumerate(projects, 1):
                    st.write(f"{i}. {proj}")
            else:
                st.warning("No projects identified.")
                st.info("Projects should be clearly marked in a 'Projects' section")
            
            st.subheader("Generated Interview Questions")
            if questions:
                st.success(f"Generated {len(questions)} questions:")
                for i, q in enumerate(questions, 1):
                    st.write(f"{i}. {q}")
            else:
                st.warning("No questions generated because no skills/projects were found.")
                
    except Exception as e:
        st.error(f"Error processing resume: {str(e)}")
        st.info("""
        Common issues:
        1. Scanned PDF (image-based) - try a PDF with selectable text
        2. Unusual resume format
        3. Missing Tesseract OCR installation
        4. Very complex layout that's hard to parse
        """)
        
        if debug_mode:
            st.subheader("Debug Information")
            try:
                # Try to extract raw text for debugging
                from utils.parser import extract_text_from_pdf
                debug_text = extract_text_from_pdf(tmp_path)
                st.text_area("Extracted Text (first 1000 chars):", debug_text[:1000], height=200)
                st.write(f"Total text length: {len(debug_text)} characters")
            except:
                st.write("Could not extract debug text")
else:
    st.info("Please upload a PDF resume to begin.")