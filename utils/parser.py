import pdfplumber
import spacy
from spacy.matcher import PhraseMatcher
import re
import os

def load_skills(file_path):
    """Load skills from a text file and include variations."""
    # Get absolute path to skills.txt
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    skills_path = os.path.join(base_dir, file_path)
    
    try:
        with open(skills_path, 'r', encoding='utf-8') as f:
            skills = [line.strip().lower() for line in f if line.strip()]
    except FileNotFoundError:
        print(f"Skills file not found at: {skills_path}")
        return []
    
    # Add variations and common soft skills
    variations = set()
    soft_skills = ["communication", "teamwork", "problem solving", "leadership", "adaptability", 
                  "collaboration", "time management", "creativity", "critical thinking"]
    
    for skill in skills + soft_skills:
        variations.add(skill.lower())
        variations.add(skill.capitalize())
        variations.add(skill.upper())
        variations.add(f"{skill} skills")
        variations.add(f"{skill} skill")
        if ' ' in skill:
            variations.add(skill.replace(' ', '').lower())
        if '-' in skill:
            variations.add(skill.replace('-', ' ').lower())
    
    return list(variations)

def extract_text_from_pdf(pdf_path):
    """Extract text from PDF using pdfplumber."""
    text = ""
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    text += page_text + "\n"
    except Exception as e:
        print(f"PDF extraction failed: {e}")
        raise Exception("Could not extract text from PDF. Ensure it's a text-based PDF.")
    
    return text

def parse_resume(pdf_path):
    """Parse resume to extract skills and projects - UNIVERSAL VERSION for all resumes."""
    try:
        nlp = spacy.load("en_core_web_sm")
    except OSError:
        raise Exception("spaCy model 'en_core_web_sm' not found. Run: python -m spacy download en_core_web_sm")
    
    # Load skills list
    skills_file = os.path.join("assets", "skills.txt")
    skill_patterns = load_skills(skills_file)
    
    if not skill_patterns:
        raise Exception("No skills loaded from skills.txt file")
    
    # Initialize PhraseMatcher for skills
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    patterns = [nlp.make_doc(skill) for skill in skill_patterns]
    matcher.add("SKILL", patterns)
    
    # Extract text from PDF
    text = extract_text_from_pdf(pdf_path)
    
    if not text or len(text.strip()) < 50:
        raise Exception("Very little or no text could be extracted from the PDF.")
    
    text_lower = text.lower()
    doc = nlp(text_lower)
    
    # Extract skills using multiple methods
    skills = set()
    
    # Method 1: Direct pattern matching
    matches = matcher(doc)
    for match_id, start, end in matches:
        skill_text = doc[start:end].text
        skills.add(skill_text)
    
    # Method 2: Common technologies
    common_tech = [
        'python', 'java', 'javascript', 'sql', 'html', 'css', 'react', 
        'tensorflow', 'machine learning', 'git', 'aws', 'docker', 'kubernetes',
        'node', 'django', 'flask', 'pandas', 'numpy', 'scikit-learn', 'matplotlib',
        'seaborn', 'tableau', 'power bi', 'excel', 'jira', 'confluence', 'linux',
        'ubuntu', 'azure', 'gcp', 'google cloud', 'mongodb', 'mysql', 'postgresql',
        'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift', 'kotlin', 'typescript',
        'angular', 'vue', 'svelte', 'express', 'spring', 'laravel', 'rails'
    ]
    
    for tech in common_tech:
        if tech in text_lower:
            skills.add(tech)
    
    # Method 3: Skills section specific extraction
    skills_section_keywords = ['skills', 'technical skills', 'key skills', 'competencies', 'expertise']
    
    for keyword in skills_section_keywords:
        if keyword in text_lower:
            start_idx = text_lower.find(keyword)
            if start_idx != -1:
                # Extract skills section content
                remaining_text = text_lower[start_idx:]
                
                # Find end of skills section
                end_idx = len(remaining_text)
                for section in ['experience', 'education', 'projects', 'certifications', 'employment']:
                    section_idx = remaining_text.find(section)
                    if section_idx != -1 and section_idx < end_idx:
                        end_idx = section_idx
                
                skills_section = remaining_text[:end_idx]
                doc_skills = nlp(skills_section)
                matches = matcher(doc_skills)
                for match_id, start, end in matches:
                    skill_text = doc_skills[start:end].text
                    skills.add(skill_text)
                break
    
    # EXTRACT PROJECTS - UNIVERSAL APPROACH
    projects = []
    
    # Find projects section using various common names
    project_section_keywords = [
        'projects', 'personal projects', 'project experience', 
        'portfolio', 'key projects', 'selected projects'
    ]
    
    projects_section_text = ""
    
    for keyword in project_section_keywords:
        if keyword in text_lower:
            start_idx = text_lower.find(keyword)
            if start_idx != -1:
                # Extract from project section to next major section
                remaining_text = text[start_idx:]
                
                # Find where the next major section starts
                next_sections = ['experience', 'education', 'skills', 'employment', 
                               'internships', 'certifications', 'achievements']
                end_idx = len(remaining_text)
                
                for section in next_sections:
                    section_idx = remaining_text.lower().find(section)
                    if section_idx != -1 and section_idx < end_idx:
                        end_idx = section_idx
                
                projects_section_text = remaining_text[:end_idx]
                break
    
    # If projects section found, extract projects
    if projects_section_text:
        # Remove the section header
        projects_section_text = re.sub(r'^.*?(projects|portfolio)', '', projects_section_text, flags=re.IGNORECASE)
        
        # Extract projects using bullet points and project patterns
        lines = projects_section_text.split('\n')
        current_project = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_project:
                    project_text = " ".join(current_project).strip()
                    if len(project_text.split()) >= 4:
                        projects.append(project_text)
                    current_project = []
                continue
            
            # Skip section headers and dividers
            if (len(line) < 3 or line in ['---', '___', '==='] or
                any(section in line.lower() for section in ['experience', 'education', 'skills'])):
                continue
            
            # Detect project titles (often don't start with bullets and are shorter)
            is_likely_project_title = (
                not line.startswith(('-', '•', '*')) and
                len(line.split()) <= 8 and
                not any(unwanted in line.lower() for unwanted in [
                    'university', 'college', 'company', 'email', 'phone'
                ])
            )
            
            if is_likely_project_title and current_project:
                # New project found, save the previous one
                project_text = " ".join(current_project).strip()
                if len(project_text.split()) >= 4:
                    projects.append(project_text)
                current_project = [line]
            elif line.startswith(('-', '•', '*')):
                # Bullet point - add to current project
                if current_project:
                    current_project.append(line[1:].strip())
                else:
                    current_project.append(line[1:].strip())
            elif current_project:
                # Continuation line
                current_project.append(line)
            elif len(line.split()) >= 4:
                # Might be a project description
                current_project.append(line)
        
        # Add the last project
        if current_project:
            project_text = " ".join(current_project).strip()
            if len(project_text.split()) >= 4:
                projects.append(project_text)
    
    # Alternative approach: Look for project patterns in entire text
    if not projects:
        project_patterns = [
            r'([A-Z][^.!?]*\b(developed|built|created|designed|implemented)[^.!?]*\.)',
            r'([A-Z][^.!?]*\b(project|system|application|model)[^.!?]*\.)',
            r'([A-Z][^.!?]*\b(using|with)[^.!?]*(python|java|javascript|react|node|tensorflow)[^.!?]*\.)'
        ]
        
        for pattern in project_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    match = match[0]
                match = match.strip()
                if (len(match.split()) >= 5 and len(match) < 150 and
                    not any(unwanted in match.lower() for unwanted in [
                        'education', 'experience', 'certification', 'university'
                    ])):
                    projects.append(match)
    
    # Final filtering and cleaning
    filtered_skills = []
    for skill in skills:
        if (len(skill) > 2 and 
            skill.lower() not in ['skill', 'skills', 'technical'] and
            not any(unwanted in skill.lower() for unwanted in ['email', 'phone', 'address'])):
            filtered_skills.append(skill)
    
    filtered_projects = []
    for project in projects:
        project_lower = project.lower()
        if (len(project.split()) >= 4 and
            not any(unwanted in project_lower for unwanted in [
                'education', 'experience', 'certification', 'university', 'college',
                'email', 'phone', 'linkedin', 'github', 'address', 'objective', 'summary'
            ]) and
            any(keyword in project_lower for keyword in [
                'developed', 'built', 'created', 'designed', 'implemented',
                'project', 'system', 'application', 'model', 'using', 'with'
            ])):
            filtered_projects.append(project)
    
    # Remove duplicates
    filtered_skills = list(set(filtered_skills))
    filtered_projects = list(set(filtered_projects))
    
    return filtered_skills[:15], filtered_projects[:5]