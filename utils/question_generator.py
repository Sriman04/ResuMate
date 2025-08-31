def generate_questions(skills, projects):
    """Generate interview questions based on skills and projects."""
    questions = []
    
    # Skill-specific templates for different skill types
    programming_templates = [
        "Can you describe a project where you used {} extensively?",
        "What's your experience with {} version control and best practices?",
        "How do you handle debugging and troubleshooting in {}?",
        "What {} libraries or frameworks are you most comfortable with?",
        "Can you explain a complex {} concept to a non-technical person?"
    ]
    
    soft_skill_templates = [
        "Can you give an example of how you demonstrated {} in a team setting?",
        "How has {} helped you overcome workplace challenges?",
        "What techniques do you use to improve your {} skills?",
        "Describe a situation where your {} skills made a significant impact.",
        "How do you measure your effectiveness in {}?"
    ]
    
    tool_templates = [
        "Walk me through your typical workflow when using {}.",
        "What are the most advanced features of {} that you've used?",
        "How do you stay updated with new developments in {}?",
        "What integrations have you set up with {}?",
        "What challenges have you faced while implementing {} solutions?"
    ]
    
    # Project templates
    project_templates = [
        "What was your specific role in the '{}' project?",
        "What technologies did you use in '{}' and why did you choose them?",
        "What was the most challenging technical problem you solved in '{}'?",
        "How did you measure the success of '{}'?",
        "What would you do differently if you were to restart '{}' today?"
    ]
    
    # Categorize skills and use appropriate templates
    programming_keywords = ['python', 'java', 'javascript', 'c++', 'c#', 'ruby', 'php', 'go', 'rust']
    tool_keywords = ['aws', 'docker', 'kubernetes', 'jenkins', 'git', 'jira', 'tableau', 'power bi']
    
    for skill in skills[:8]:  # Limit to 8 skills
        skill_lower = skill.lower()
        
        if any(keyword in skill_lower for keyword in programming_keywords):
            for template in programming_templates:
                questions.append(template.format(skill))
        elif any(keyword in skill_lower for keyword in tool_keywords):
            for template in tool_templates:
                questions.append(template.format(skill))
        else:
            for template in soft_skill_templates:
                questions.append(template.format(skill))
    
    # Generate project-based questions
    for project in projects[:3]:
        for template in project_templates:
            # Extract first few words as project title if too long
            project_title = project
            if len(project.split()) > 8:
                project_title = ' '.join(project.split()[:6]) + '...'
            questions.append(template.format(project_title))
    
    # Remove duplicates and limit
    unique_questions = list(dict.fromkeys(questions))
    return unique_questions[:15]  # More manageable number