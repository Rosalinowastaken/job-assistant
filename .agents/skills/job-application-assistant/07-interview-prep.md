# Interview Preparation Guide

<!-- SETUP: STAR examples are personalized by running /setup based on your actual experience -->

## STAR Format

Structure answers as: **Situation** (context), **Task** (your responsibility), **Action** (what you did), **Result** (outcome).

Keep answers to 1-2 minutes. Be specific. End with what you learned or would do differently.

## Ready-Made STAR Examples

<!-- These are populated by /setup from your actual experience. Below are templates showing the format. -->

### 1. Valhalla SOC (Security Architecture & Automation)
**S:** During my Master's, my team and I needed to build a comprehensive security operations center from scratch to capture, analyze, and respond to threats efficiently while maintaining data privacy.
**T:** I was responsible for the architecture, backend/frontend migration, SOC integrations, defensive automation, and stabilizing the full stack.
**A:** I built an end-to-end local SOC integrating Cowrie honeypots for attack capture and Wazuh for ingestion and alerting. I migrated the backend to FastAPI and frontend to React, implemented JWT/RBAC, and integrated local LLMs (Ollama) for triage and playbooks.
**R:** We successfully delivered a privacy-first, zero-cost SOC running locally via Docker Compose that captures real attacks, maps them to MITRE ATT&CK, and automates defensive responses like IP blocking.
**Use for:** "Tell me about a complex project", "How do you approach secure architecture", "Experience with SOC tools"

### 2. Essencer (Multimodal AI & Full Stack Desktop)
**S:** There was a need for a tool that could summarize video content without relying on expensive or privacy-invasive cloud APIs.
**T:** I needed to build a pipeline that could process both audio transcription and video frames locally, and package it as a standalone application.
**A:** I developed a client-server architecture using Electron/React for the frontend and a decoupled FastAPI backend. I integrated OpenAI Whisper (STT) and Llama 3.2 Vision (analysis), handling IPC communication and automatic free-port detection.
**R:** The result was a standalone desktop app (packaged with PyInstaller) that synchronizes audio-visual analysis to generate structured summaries without hallucinations.
**Use for:** "Tell me about a time you worked with AI/LLMs", "How do you handle complex integrations", "Experience with Python and Frontend"

### 3. Instituto Villablanca ERP (Full Stack Development & Data Handling)
**S:** The institution needed a comprehensive academic management platform to handle grades, absences, and large amounts of data securely.
**T:** I was tasked with designing and developing the full-stack solution from the ground up.
**A:** I built the system using Angular and Spring Boot. I implemented a robust bulk CSV import engine, secured the platform with JWT and multi-role RBAC, and created a dynamic PDF reporting module using JFreeChart.
**R:** The platform provided a secure, efficient way for teachers and administrators to manage data and generate official reports, adhering to GDPR standards.
**Use for:** "Experience with Java/Spring Boot", "How do you handle data security in applications", "Tell me about a time you built an application from scratch"

## Common Tough Questions

### "Why did you leave [previous company]?"
> [PREPARE YOUR ANSWER - be honest, forward-looking, no negativity about former employer]

### "You don't have [specific skill/experience]."
> [PREPARE YOUR ANSWER - acknowledge the gap, bridge to adjacent experience, show willingness to learn]

### "Where do you see yourself in 5 years?"
> [PREPARE YOUR ANSWER - show ambition aligned with the role's growth path]

### "What's your biggest weakness?"
> [PREPARE YOUR ANSWER - genuine weakness with concrete mitigation strategy]

### "Why this company specifically?"
> Customize per company. Must reference: specific projects, company values, market position, or team structure. Never give a generic answer.

## Questions You Should Ask Interviewers

### About the Role
- "What does a typical week look like in this role?"
- "What would success look like in the first 6 months?"
- "What's the biggest challenge the team is facing right now?"

### About the Team
- "How big is the team, and how do you divide work?"
- "What does the development/project lifecycle look like, from idea to production?"
- "How do you onboard new team members?"

### About Tech & Growth
- "What's your current tech stack for [relevant area]?"
- "Is there room to grow into more architectural or strategic decisions?"
- "How does the team stay current with new tools and methods?"

### About Culture (use these to prevent disappointment)
- "How would you describe the team culture?"
- "What does professional development look like here?"
- "Is there flexibility for remote/hybrid work?"
- "What's the balance between development/new projects and maintenance work?"
- "How would you describe the leadership style in this team?"
- "What do people who thrive here have in common?"

## Phone/Video Interview Tips
- Have STAR examples written out (use this file)
- Keep a glass of water nearby
- Smile when speaking (it changes your tone)
- Ask for clarification if a question is vague
- It's OK to take 5 seconds to think before answering
- End with: "Is there anything else you'd like to know about my background?"

## After the Application (Best Practice)

### Follow-Up Etiquette
- **Don't call to "stand out"** or to learn more about the role post-submission - this risks a negative impression
- If the employer specified a timeline, respect it and wait
- If no timeline was given and significant time has passed (2+ weeks), a brief call to ask about status is acceptable
- If you have genuinely new, relevant information to share, a short follow-up is fine

### Thank-You Notes
- When you receive any update (interview invitation, rejection, or status update), send a brief thank-you message
- Express appreciation for their time and the process
- Keep it short (2-3 sentences)

## Roleplay Guidelines
When the user asks for interview practice:
1. Ask which role/company to simulate
2. Start with easy warm-up questions ("Tell me about yourself")
3. Progress to role-specific technical questions
4. Include 1-2 behavioral questions using the competencies from the job posting
5. End with a tough question or curveball
6. After each answer, give brief feedback: what worked, what to sharpen
7. Suggest which STAR example would work best for each question
