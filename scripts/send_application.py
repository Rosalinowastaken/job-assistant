#!/usr/bin/env python3
"""
Script de automatizacion de envio de emails para postulaciones.
Abre la ventana de composicion de Outlook con el CV y la carta de presentacion adjuntos.
Tu solo haces clic en Enviar, no hace falta password.

Uso:
    python scripts/send_application.py --company Aubay --email "hr@aubay.com"
    python scripts/send_application.py --company Deloitte --email "cyber@deloitte.es"
    python scripts/send_application.py --list
    python scripts/send_application.py --dry-run --company Globant --email "jobs@globant.com"
"""

import csv
import sys
import argparse
import json
import os
import subprocess
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).parent.parent
TRACKER_FILE = PROJECT_ROOT / "job_search_tracker.csv"
CV_DIR = PROJECT_ROOT / "cv"
CL_DIR = PROJECT_ROOT / "cover_letters"
CONFIG_FILE = PROJECT_ROOT / "scripts" / "email_config.json"

# Config de cada postulacion
# he probado con un json externo pero es mas comodo tenerlo aqui
APPLICATIONS = {
    "Aubay": {
        "role": "GRC Junior - Seguridad de la Informacion y Ciberseguridad",
        "company": "Aubay",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - GRC Junior - Rosalino Martinez Alban",
        "cv_file": "cv/main_Aubay.pdf",
        "cl_file": "cover_letters/cover_Aubay_GRC_Junior.pdf",
        "source": "infojobs.net",
        "url": "https://www.infojobs.net/madrid-comunidad-de-madrid-espana/grc-junior-seguridad-la-informacion-ciberseguridad/of-ib60870757f4421a9c748bb4e0aac5b",
    },
    "Deloitte": {
        "role": "Cybersecurity & Tech Talent Track",
        "company": "Deloitte",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - Cybersecurity Talent Track - Rosalino Martinez Alban",
        "cv_file": "cv/main_Deloitte.pdf",
        "cl_file": "cover_letters/cover_Deloitte_Cyber_Talent.pdf",
        "source": "infojobs.net",
        "url": "https://www.infojobs.net/madrid/cybersecurity-tech-talent-track-empieza-tu-carrera-con-impacto-septiembre-2026/of-icd1fb7955e41f2acc851476db04113",
    },
    "Globant": {
        "role": "Junior Java Developer",
        "company": "Globant",
        "sector": "Software Engineering",
        "email_to": "",
        "email_subject": "Candidatura - Junior Java Developer - Rosalino Martinez Alban",
        "cv_file": "cv/main_Globant.pdf",
        "cl_file": "cover_letters/cover_Globant_Java_Junior.pdf",
        "source": "career.globant.com",
        "url": "https://career.globant.com/job/Madrid-Junior-Java-Developer-Madr/576929017",
    },
    "Grupo Digital": {
        "role": "Tecnico Ciberseguridad + IA Junior",
        "company": "Grupo Digital",
        "sector": "Cybersecurity",
        "email_to": "info@grupodigital.net",
        "email_subject": "Candidatura - Tecnico Ciberseguridad + IA Junior - Rosalino Martinez Alban",
        "cv_file": "cv/main_Grupo_Digital.pdf",
        "cl_file": "cover_letters/cover_Grupo_Digital_Ciberseguridad_IA.pdf",
        "source": "indeed.com",
        "url": "https://grupodigital.eu/soy-candidato/",
    },
    "Second Window": {
        "role": "Analista Ciberseguridad Junior",
        "company": "Second Window",
        "sector": "Cybersecurity",
        "email_to": "contacto@secondwindow.es",
        "email_subject": "Candidatura - Analista Ciberseguridad Junior - Rosalino Martinez Alban",
        "cv_file": "cv/main_Second_Window.pdf",
        "cl_file": "cover_letters/cover_Second_Window_Analista_Ciberseguridad.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.tecnoempleo.com/analista-ciberseguridad-junior-second-window/ciberseguridad/rf-b6231de8a27fe382d848",
    },
    "GMV": {
        "role": "Consultor junior de Ciberseguridad",
        "company": "GMV",
        "sector": "Cybersecurity",
        "email_to": "marketing@gmv.com",
        "email_subject": "Candidatura - Consultor junior de Ciberseguridad - Rosalino Martinez Alban",
        "cv_file": "cv/main_GMV.pdf",
        "cl_file": "cover_letters/cover_GMV_Consultor_Ciberseguridad.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.gmv.com/es/contacto",
    },
    "PwC": {
        "role": "Consultor Junior de Ciberseguridad",
        "company": "PwC",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - Consultor Junior Ciberseguridad - Rosalino Martinez Alban",
        "cv_file": "cv/main_PwC.pdf",
        "cl_file": "cover_letters/cover_PwC_Consultor_Ciberseguridad.pdf",
        "source": "indeed.com",
        "url": "https://pwc.wd3.myworkdayjobs.com/es/Global_Campus_Careers",
    },
    "EY": {
        "role": "Consultor/a Junior Ciberseguridad",
        "company": "EY",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - Consultor Junior Ciberseguridad - Rosalino Martinez Alban",
        "cv_file": "cv/main_EY.pdf",
        "cl_file": "cover_letters/cover_EY_Consultor_Ciberseguridad.pdf",
        "source": "indeed.com",
        "url": "https://careers.ey.com/ey",
    },
    "KPMG": {
        "role": "Consultor/a Junior de Ciberseguridad",
        "company": "KPMG",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - Consultor Junior Ciberseguridad - Rosalino Martinez Alban",
        "cv_file": "cv/main_KPMG.pdf",
        "cl_file": "cover_letters/cover_KPMG_Consultor_Ciberseguridad.pdf",
        "source": "indeed.com",
        "url": "https://carreras.kpmg.es/",
    },
    "Babel": {
        "role": "Consultor Junior GRC Ciberseguridad",
        "company": "Babel",
        "sector": "Cybersecurity",
        "email_to": "",
        "email_subject": "Candidatura - Consultor Junior GRC Ciberseguridad - Rosalino Martinez Alban",
        "cv_file": "cv/main_Babel.pdf",
        "cl_file": "cover_letters/cover_Babel_Consultor_GRC.pdf",
        "source": "indeed.com",
        "url": "https://babelgroup.wd103.myworkdayjobs.com/es/REC_External_Career_Site",
    },
    "Grupo Digital Fullstack": {
        "role": "Desarrollador Fullstack Java/Angular",
        "company": "Grupo Digital",
        "sector": "Software Engineering",
        "email_to": "info@grupodigital.net",
        "email_subject": "Candidatura - Desarrollador Fullstack Java/Angular - Rosalino Martinez Alban",
        "cv_file": "cv/main_Grupo_Digital_Fullstack.pdf",
        "cl_file": "cover_letters/cover_Grupo_Digital_Fullstack.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.tecnoempleo.com",
    },
    "GMV Fullstack": {
        "role": "Ingeniero Software Full Stack React/TypeScript",
        "company": "GMV",
        "sector": "Software Engineering",
        "email_to": "marketing@gmv.com",
        "email_subject": "Candidatura - Ingeniero Software Full Stack - Rosalino Martinez Alban",
        "cv_file": "cv/main_GMV_Fullstack.pdf",
        "cl_file": "cover_letters/cover_GMV_Fullstack.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.gmv.com/es/contacto",
    },
    "PANEL": {
        "role": "FullStack Developer Angular/Ionic/Java",
        "company": "PANEL Sistemas",
        "sector": "Software Engineering",
        "email_to": "panel@panel.es",
        "email_subject": "Candidatura - FullStack Developer Angular/Ionic/Java - Rosalino Martinez Alban",
        "cv_file": "cv/main_PANEL.pdf",
        "cl_file": "cover_letters/cover_PANEL_Fullstack.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.tecnoempleo.com",
    },
    "Second Window Fullstack": {
        "role": "Fullstack React/Node/MongoDB",
        "company": "Second Window",
        "sector": "Software Engineering",
        "email_to": "contacto@secondwindow.es",
        "email_subject": "Candidatura - Fullstack React/Node/MongoDB - Rosalino Martinez Alban",
        "cv_file": "cv/main_Second_Window_Fullstack.pdf",
        "cl_file": "cover_letters/cover_Second_Window_Fullstack.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.tecnoempleo.com",
    },
    "CIB Labs": {
        "role": "Desarrollador Full Stack Java",
        "company": "CIB Labs",
        "sector": "Software Engineering",
        "email_to": "ciblaspalmasverwaltung@cib.de",
        "email_subject": "Candidatura - Desarrollador Full Stack Java - Rosalino Martinez Alban",
        "cv_file": "cv/main_CIB_Labs.pdf",
        "cl_file": "cover_letters/cover_CIB_Labs_Fullstack.pdf",
        "source": "tecnoempleo.com",
        "url": "https://www.tecnoempleo.com",
    },
    "TMC": {
        "role": "Fullstack Developer React/Java Spring",
        "company": "TMC",
        "sector": "Software Engineering",
        "email_to": "agustin.etcheverry@tmc.nl",
        "email_subject": "Candidatura - Fullstack Developer React/Java Spring - Rosalino Martinez Alban",
        "cv_file": "cv/main_TMC.pdf",
        "cl_file": "cover_letters/cover_TMC_Fullstack.pdf",
        "source": "glassdoor.com",
        "url": "https://www.glassdoor.com",
    },
    "PayMark Fast": {
        "role": "Programador Junior Full Stack",
        "company": "PayMark Fast",
        "sector": "Software Engineering",
        "email_to": "info@paymarkfast.com",
        "email_subject": "Candidatura - Programador Junior Full Stack - Rosalino Martinez Alban",
        "cv_file": "cv/main_PayMark_Fast.pdf",
        "cl_file": "cover_letters/cover_PayMark_Fast_Fullstack.pdf",
        "source": "glassdoor.com",
        "url": "https://www.glassdoor.com",
    },
}


EMAIL_BODIES = {
    "Aubay": """Buenas,

Me dirijo a ustedes porque me he encontrado con la posicion de GRC Junior en InfoJobs y creo que encaja bastante con lo que estoy buscando.

Estoy terminando un Master en Ciberseguridad e IA en Evolve y, durante el proceso, he estado trabajando en un proyecto personal que me ha dado una vision bastante practica de como funcionan los marcos de seguridad: he montado un SOC local con Wazuh y Cowrie, con reglas de deteccion propias y documentacion de procedimientos alineada con NIST. Tambien tengo experiencia desarrollando aplicaciones web con Spring Boot y Angular, lo cual me ha dado nociones de como se implementan controles de seguridad a nivel de codigo (JWT, RBAC, auditoria).

Me llama la atencion Aubay porque trabajo con varios clientes en transformacion digital y me interesa aprender de ese entorno multinacional. Creo que mi perfil tecnico puede aportar valor desde el primer dia en tareas de analisis de riesgos y documentacion normativa.

Les dejo mi CV y carta de presentacion adjuntos. Estoy disponible para lo que necesiten.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Deloitte": """Buenas,

Les escribo porque he visto la convocatoria del Cybersecurity & Tech Talent Track para septiembre de 2026 y me parece una oportunidad muy interesante para empezar mi carrera en ciberseguridad.

Actualmente estoy culminando mi Master en Ciberseguridad e IA en Evolve, donde he estado trabajando en un SOC local que he construido desde cero, integrando Wazuh como SIEM y modelos de IA locales para el triaje automatizado de alertas. Esto me ha dado una vision bastante completa de como funciona un equipo de seguridad en el dia a dia: desde la monitorizacion de logs hasta la respuesta a incidentes.

Antes de la ciberseguridad, trabaje como desarrollador Full Stack (Spring Boot, Angular) y tambien en atencion al cliente bilingue en DHL, lo cual me ha servido para desarrollar capacidad de comunicacion y trabajo bajo presion.

La verdad es que el programa de Deloitte me atrae mucho porque permite explorar distintas areas de la ciberseguridad, y eso es justo lo que necesito para enfocar mi especializacion.

Adjunto CV y carta de presentacion. Quedo a su disposicion.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Globant": """Hola,

Les escribo porque me ha llamado la atencion la posicion de Junior Java Developer en Globant. Tengo experiencia previa desarrollando con Spring Boot y Angular, y me gustaria seguir creciendo como desarrollador en un entorno como el de ustedes.

En mi ultimo proyecto profesional, desenvolvi una plataforma de gestion academica con Angular y Spring Boot, implementando JWT, RBAC y un motor de importacion masiva de CSVs. Antes de eso, trabajaba como tecnico de desarrollo web en una empresa donde hacia sitios con WordPress y gestionaba migraciones a produccion.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una perspectiva diferente sobre como disenar aplicaciones seguras desde el inicio. Creo que esa combinacion de desarrollo y seguridad puede ser util en proyectos donde la seguridad no sea un add-on sino parte del diseno.

Adjunto mi CV para que lo revisen. Estoy disponible para cualquier entrevista.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Grupo Digital": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Tecnico de Ciberseguridad + IA Junior y me parece perfecta para mi perfil. Estoy terminando un Master en Ciberseguridad e IA, y lo que mas me ha gustado del programa es precisamente la parte de integrar inteligencia artificial en procesos de seguridad.

He estado trabajando en un proyecto donde he construido un SOC local con Wazuh y he integrado modelos de LLM via Ollama para el analisis automatico de alertas. Basicamente, automatice parte del triaje de incidentes usando IA, lo cual encaja bastante con lo que buscan.

Antes de la ciberseguridad, mi Background es de desarrollador Full Stack (Java, Spring Boot, Angular, Python), lo cual me ha dado una base solida para entender como funcionan los sistemas por dentro.

Me interesa mucho Grupo Digital por su enfoque en ciberseguridad e innovacion, y porque veo que tienen proyectos de I+D que me parecen muy interesantes.

Adjunto mi CV y carta de presentacion. Estoy a su disposicion para lo que necesiten.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Second Window": """Buenas,

Me pongo en contacto con ustedes porque he visto la oferta de Analista de Ciberseguridad Junior en Tecnoempleo y me parece muy interesante, especialmente lo de trabajar con herramientas de IA aplicada a la seguridad.

Durante mi Master en Ciberseguridad he estado trabajando en un SOC donde he tenido contacto directo con Wazuh, Splunk y Elastic para analisis de logs y deteccion de amenazas. He configurado reglas de correlacion, mapeado alertas al framework MITRE ATT&CK y desarrollado procedimientos de respuesta a incidentes.

Tambien tengo experiencia previa gestionando incidencias en un entorno de atencion al cliente bilingue (DHL), lo cual me ha dado agilidad para priorizar y comunicar de forma clara, incluso en situaciones de presion.

Creo que mi perfil encaja bien con lo que buscan y me motivaria mucho participar en un proyecto de envergadura global como el que describen.

Adjunto CV y carta de presentacion. Quedo a su disposicion.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "GMV": """Buenas,

Me dirijo a ustedes porque me interesa la posicion de Consultor junior de Ciberseguridad que tienen publicada. GMV es una referencia en el sector de la ciberseguridad en Espana y me gustaria tener la oportunidad de aprender de su equipo.

Actualmente estoy terminando un Master en Ciberseguridad e IA, donde he estado trabajando en un SOC local que he construido desde cero con Wazuh, Cowrie y Docker. He configurado reglas de deteccion, implementado controles de seguridad alineados con NIST y documentado procedimientos de respuesta a incidentes. Todo ello con un enfoque practico que creo que puede ser util en entornos de consultoria.

Mi background anterior es de desarrollador Full Stack (Java, Spring Boot, Angular), lo cual me ha dado una base tecnica solida para entender infraestructuras y analizar vulnerabilidades desde una perspectiva de desarrollo.

Estoy muy interesado en la linea de ciberseguridad de GMV y en la posibilidad de contribuir en proyectos reales desde el primer dia.

Adjunto mi CV y carta de presentacion. Quedo a su disposicion para cualquier aclaracion.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "PwC": """Buenas,

Les escribo porque me he encontrado con la posicion de Consultor Junior de Ciberseguridad en la pagina de careers de PwC, y me parece una oportunidad muy interesante para empezar mi carrera profesional.

Estoy terminando un Master en Ciberseguridad e IA en Evolve, y durante el proceso he adquirido experiencia practica en operaciones de seguridad: he construido un SOC local con Wazuh, he trabajado con modelos de IA para automatizar el triaje de alertas y he implementado controles de seguridad alineados con marcos como NIST e ISO 27001.

Antes de la ciberseguridad, trabajaba como desarrollador Full Stack y tambien en atencion al cliente en un entorno internacional (DHL), lo cual me ha dado capacidad de comunicacion y exposicion a procesos corporativos.

Me atrae especialmente PwC porque creo que la combinacion de consultoria y ciberseguridad puede ser un entorno ideal para crecer profesionalmente, y quiero aportar mi conocimiento tecnico mientras aprendo de un equipo con tanta experiencia.

Adjunto CV y carta de presentacion. Estoy disponible para lo que necesiten.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "EY": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Consultor/a Junior de Ciberseguridad en EY y me parece una posicion muy alineada con lo que estoy buscando.

Estoy culminando un Master en Ciberseguridad e IA, donde he estado trabajando en proyectos que combinan operaciones de seguridad con desarrollo de software. En concreto, he construido un SOC con Wazuh y he integrado modelos de IA para el analisis automatico de amenazas, lo cual me ha dado una vision bastante completa de como funciona un equipo de seguridad.

Mi background es de desarrollador Full Stack (Java, Angular, Python), y antes de dedicarme a la ciberseguridad trabaje en atencion al cliente en un entorno bilingue, lo cual me ha servido para desarrollar habilidades de comunicacion y trabajo en equipo.

Me interesa EY porque su enfoque de consultoria tecnologica y ciberseguridad me parece ideal para crecer como profesional, y quiero aportar mi conocimiento tecnico en proyectos de transformacion digital segura.

Adjunto mi CV y carta de presentacion para su consideracion.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "KPMG": """Buenas,

Les escribo porque me ha llamado la atencion la posicion de Consultor/a Junior de Ciberseguridad en KPMG. Estoy terminando un Master en Ciberseguridad e IA y busco exactamente este tipo de oportunidad para empezar mi carrera.

Durante el master he estado trabajando en un proyecto de SOC local donde he tenido experiencia practica con Wazuh, deteccion de amenazas y respuesta a incidentes. Tambien he trabajado con modelos de IA para automatizar el analisis de alertas, algo que me parece cada vez mas relevante en el sector.

Mi Background anterior es de desarrollador Full Stack (Java, Spring Boot, Angular) y tambien he trabajado en atencion al cliente, lo cual me ha dado capacidad de comunicacion y gestion de prioridades.

La verdad es que KPMG me atrae mucho por su reputacion y por la posibilidad de trabajar con clientes de primer nivel en proyectos de ciberseguridad. Estoy motivado por aprender y contribuir desde el primer dia.

Adjunto CV y carta de presentacion. Quedo a su disposicion.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Babel": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Consultor Junior GRC de Ciberseguridad y me parece muy interesante, especialmente por el enfoque en gobernanza y cumplimiento normativo.

Estoy terminando un Master en Ciberseguridad e IA, y una de las partes que mas me ha gustado ha sido la parte de GRC. He trabajado en proyectos donde he implementado controles de seguridad alineados con ISO 27001, NIST y RGPD, incluyendo politicas de acceso, registros de auditoria y procedimientos de respuesta a incidentes. Todo ello de forma practica, no solo teorica.

Tambien tengo experiencia como desarrollador Full Stack (Java, Spring Boot, Angular), lo cual me da una base tecnica para entender como se traducen los requisitos normativos a configuraciones reales en sistemas.

Me atrae Babel porque su enfoque integral en ciberseguridad y su presencia internacional me parecen un entorno ideal para crecer. Estoy dispuesto a aprender mucho y a aportar mi conocimiento tecnico y documental.

Adjunto CV y carta de presentacion. Estoy disponible para lo que necesiten.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Grupo Digital Fullstack": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Desarrollador Fullstack y me parece perfecta para mi perfil. Tengo experiencia previa desarrollando con Java, Spring Boot y Angular, y me gustaria seguir creciendo como desarrollador en un entorno como el de ustedes.

En mi ultimo proyecto profesional, desenvolvi una plataforma de gestion academica con Angular y Spring Boot, implementando JWT, RBAC y un motor de importacion masiva de CSVs. Antes de eso, trabajaba como tecnico de desarrollo web en una empresa donde hacia sitios con WordPress y gestionaba migraciones a produccion.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una perspectiva diferente sobre como disenar aplicaciones seguras desde el inicio. Creo que esa combinacion de desarrollo y seguridad puede ser util en proyectos donde la seguridad no sea un add-on sino parte del diseno.

Adjunto mi CV y carta de presentacion. Estoy disponible para cualquier entrevista.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "GMV Fullstack": """Buenas,

Me dirijo a ustedes porque me interesa la posicion de Ingeniero de Software Full Stack que tienen publicada. GMV es una referencia tecnologica en Espana y me gustaria tener la oportunidad de formar parte de su equipo de desarrollo.

Mi experiencia principal es en Java y Spring Boot, donde he desarrollado una plataforma de gestion academica completa con JWT, RBAC y APIs RESTful. Tambien tengo experiencia con React y TypeScript en el proyecto Valhalla SOC, donde migre el frontend para mejorar la arquitectura y la seguridad.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una vision de como disenar aplicaciones seguras desde el codigo. Creo que esta combinacion de desarrollo y seguridad puede ser valiosa en proyectos de alto nivel como los de GMV.

Adjunto mi CV y carta de presentacion. Quedo a su disposicion para cualquier aclaracion.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "PANEL": """Buenas,

Me dirijo a ustedes porque he visto la oferta de FullStack Developer y me parece muy interesante, especialmente por el stack tecnologico que manejan (Angular, Ionic, Java).

Tengo experiencia desarrollando con Angular y Spring Boot, donde he creado una plataforma de gestion academica completa. Tambien conozco Ionic para desarrollo movil cross-platform, lo cual puede ser util para proyectos que requieren despliegue en multiples plataformas.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una perspectiva diferente sobre como disenar aplicaciones seguras. Creo que esa combinacion de desarrollo y seguridad puede ser util en proyectos de software a medida como los que hacen en PANEL.

Adjunto mi CV y carta de presentacion. Estoy disponible para lo que necesiten.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "Second Window Fullstack": """Buenas,

Me pongo en contacto con ustedes porque he visto la oferta de Fullstack Developer y me parece muy interesante, especialmente por el stack tecnologico (React, Node.js, MongoDB) y el enfoque en ciberseguridad.

Durante mi Master en Ciberseguridad he estado trabajando en un proyecto donde utilize React para el frontend y Node.js/FastAPI para el backend, con MongoDB como base de datos. He implementado JWT, RBAC y practicas seguras de desarrollo.

La combinacion de desarrollo de software y ciberseguridad que ofrece Second Window es exactamente la trayectoria profesional que busco. Estoy preparado para aportar mi capacidad analica y seguir creciendo en un entorno que valora tanto la seguridad como la innovacion.

Adjunto CV y carta de presentacion. Quedo a su disposicion.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "CIB Labs": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Desarrollador Full Stack y me parece perfecta para mi perfil. Tengo experiencia en Java y Spring Boot, y me gustaria seguir creciendo como desarrollador en un entorno profesional.

En mi ultimo proyecto, desenvolvi una plataforma de gestion academica con Java, Spring Boot y Angular, implementando JWT, RBAC y APIs RESTful. Tambien tengo experiencia con HTML5, CSS3 y Bootstrap para el frontend.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una perspectiva diferente sobre como disenar aplicaciones seguras desde el inicio. Creo que esa combinacion de desarrollo y seguridad puede ser util en proyectos de software a medida.

Adjunto mi CV y carta de presentacion. Estoy disponible para lo que necesiten.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "TMC": """Buenas,

Les escribio porque me ha llamado la atencion la posicion de Fullstack Developer en TMC. Tengo experiencia en React y Java Spring Boot, y me gustaria formar parte de su equipo de desarrollo.

Mi experiencia principal es en Java y Spring Boot, donde he desarrollado una plataforma de gestion academica completa con JWT, RBAC y APIs RESTful. Tambien tengo experiencia con React en el proyecto Valhalla SOC, donde migre el frontend para mejorar la arquitectura.

Actualmente estoy terminando un Master en Ciberseguridad e IA, lo cual me ha dado una vision de como disenar aplicaciones seguras desde el codigo. Creo que esta combinacion de desarrollo y seguridad puede ser valiosa en proyectos que requieren robustez y seguridad.

Adjunto CV y carta de presentacion. Quedo a su disposicion.

Un saludo,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",

    "PayMark Fast": """Buenas,

Me dirijo a ustedes porque he visto la oferta de Programador Junior Full Stack y me parece una oportunidad muy interesante, especialmente por el enfoque de PayMark Fast en Big Data, IA e IoT.

Tengo experiencia desarrollando con Java, Spring Boot, Angular y React, y actualmente estoy terminando un Master en Ciberseguridad e IA donde he trabajado con modelos de IA locales (Ollama) y procesamiento de datos con Python.

El enfoque innovador de PayMark Fast en tecnologias emergentes me motiva mucho. Estoy preparado para aportar mi capacidad analica, ganas de aprender y adaptabilidad a un entorno startup donde la innovacion es clave.

Adjunto mi CV y carta de presentacion. Estoy disponible para lo que necesiten.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""",
}


def generate_email_body(company, role):
    """genera el cuerpo del email para cada empresa"""
    return EMAIL_BODIES.get(company, f"""Buenas,

Les escribo para presentar mi candidatura al puesto de {role}. Estoy terminando un Master en Ciberseguridad e IA con experiencia practica en operaciones de seguridad y desarrollo Full Stack.

Adjunto mi CV y carta de presentacion para su revision. Quedo a su disposicion.

Saludos,
Rosalino Martinez Alban
+34 685 387 917
rosalino.ma@outlook.com""")


def open_in_outlook(email_destino, asunto, cuerpo, adjuntos):
    """abre el email en outlook, tu revisas y haces clic en enviar"""
    try:
        import win32com.client
        
        outlook = win32com.client.Dispatch("outlook.application")
        mail = outlook.CreateItem(0)
        
        mail.To = email_destino
        mail.Subject = asunto
        mail.Body = cuerpo
        
        for adjunto in adjuntos:
            if Path(adjunto).exists():
                mail.Attachments.Add(str(Path(adjunto).resolve()))
            else:
                # esto no deberia pasar pero por si acaso
                print(f"  aviso: no se encontro el adjunto: {adjunto}")
        
        mail.Display()
        print(f"  ventana de Outlook abierta")
        print(f"  para: {email_destino}")
        print(f"  asunto: {asunto}")
        print(f"  adjuntos: {len(adjuntos)}")
        print(f"  -> revisa y haz clic en enviar cuando quieras")
        return True
        
    except ImportError:
        print("  error: pywin32 no esta instalado")
        # TODO: meter instrucciones de como instalar pywin32
        return False
    except Exception as e:
        print(f"  error al abrir Outlook: {e}")
        print(f"  asegurate de tener Outlook instalado y configurado")
        return False


def open_in_default_email_client(email_destino, asunto, cuerpo, adjuntos):
    """fallback: abrir el cliente de email por defecto con mailto
    nota: mailto no soporta adjuntos, asi que tendras que adjuntarlos manualmente"""
    try:
        import urllib.parse
        
        params = urllib.parse.urlencode({
            "subject": asunto,
            "body": cuerpo,
            "to": email_destino,
        })
        
        mailto_url = f"mailto:?{params}"
        os.startfile(mailto_url)
        print(f"  cliente de email abierto")
        print(f"  nota: tendras que adjuntar los PDFs manualmente:")
        for adj in adjuntos:
            print(f"    - {adj}")
        return True
        
    except Exception as e:
        print(f"  error al abrir el cliente de email: {e}")
        return False


def list_applications():
    """lista todas las postulaciones disponibles"""
    print("\npostulaciones disponibles:")
    print("-" * 60)
    for nombre, app in APPLICATIONS.items():
        ruta_cv = PROJECT_ROOT / app["cv_file"]
        ruta_cl = PROJECT_ROOT / app["cl_file"]
        cv_listo = "PDF listo" if ruta_cv.with_suffix(".pdf").exists() else "falta compilar"
        cl_listo = "PDF listo" if ruta_cl.with_suffix(".pdf").exists() else "falta compilar"
        email = app.get("email_to", "")
        estado_email = f"Email: {email}" if email else "Email: portal (sin email directo)"
        
        print(f"\n  {nombre}")
        print(f"    Puesto: {app['role']}")
        print(f"    Sector: {app['sector']}")
        print(f"    CV: {cv_listo}")
        print(f"    Carta: {cl_listo}")
        print(f"    {estado_email}")
        print(f"    URL: {app['url']}")


def update_tracker(empresa, puesto, sector, estado="applied", fuente=""):
    """actualiza el tracker de postulaciones"""
    apps = []
    if TRACKER_FILE.exists():
        with open(TRACKER_FILE, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            apps = list(reader)
    
    # comprobar si ya existe
    for app in apps:
        if app.get("company", "").lower() == empresa.lower() and app.get("role", "").lower() == puesto.lower():
            print(f"  postulacion ya registrada: {empresa} - {puesto} (estado: {app.get('status', 'desconocido')})")
            return
    
    nueva_app = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "company": empresa,
        "sector": sector,
        "role": puesto,
        "role_type": "",
        "channel": "email",
        "status": estado,
        "contact_person": "",
        "fit_rating": "high",
        "notes": "postulacion enviada via email",
        "cv_file": "",
        "cover_letter_file": "",
        "source": fuente,
    }
    
    apps.append(nueva_app)
    
    campos = [
        "date", "company", "sector", "role", "role_type",
        "channel", "status", "contact_person", "fit_rating",
        "notes", "cv_file", "cover_letter_file", "source"
    ]
    
    with open(TRACKER_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=campos)
        writer.writeheader()
        for app in apps:
            writer.writerow(app)
    
    print(f"  tracker actualizado: {empresa} - {puesto}")


def main():
    parser = argparse.ArgumentParser(description="automatizacion de envio de emails para postulaciones (Outlook Desktop)")
    parser.add_argument("--company", type=str, help="nombre de la empresa (Aubay, Deloitte, Globant)")
    parser.add_argument("--role", type=str, help="titulo del puesto")
    parser.add_argument("--email", type=str, help="email del destinatario")
    parser.add_argument("--list", action="store_true", help="listar todas las postulaciones")
    parser.add_argument("--dry-run", action="store_true", help="mostrar que se enviaria sin abrir Outlook")
    parser.add_argument("--mailto", action="store_true", help="usar mailto: en vez de Outlook COM")
    args = parser.parse_args()
    
    if args.list:
        list_applications()
        return
    
    if not args.company:
        parser.print_help()
        print("\nejemplos:")
        print("  python scripts/send_application.py --company Aubay --email hr@aubay.com")
        print("  python scripts/send_application.py --company Deloitte --email cyber@deloitte.es")
        print("  python scripts/send_application.py --list")
        sys.exit(1)
    
    # buscar la empresa, primero match exacto, luego la mas larga
    # no he encontrado una forma mejor de hacer esto sin instalar fuzzywuzzy
    config_app = None
    mejor_longitud = 0
    for nombre, config in APPLICATIONS.items():
        if nombre.lower() == args.company.lower():
            config_app = config
            break
        elif nombre.lower() in args.company.lower() and len(nombre) > mejor_longitud:
            config_app = config
            mejor_longitud = len(nombre)
    
    if not config_app:
        print(f"error: empresa '{args.company}' no encontrada")
        print("empresas disponibles: " + ", ".join(APPLICATIONS.keys()))
        sys.exit(1)
    
    # obtener email
    email_destino = args.email or config_app.get("email_to", "")
    if not email_destino:
        email_destino = input(f"introduce el email de {config_app['company']}: ").strip()
        if not email_destino:
            print("error: hace falta un email")
            sys.exit(1)
    
    # generar email
    cuerpo = generate_email_body(config_app["company"], config_app["role"])
    asunto = config_app["email_subject"]
    
    # comprobar adjuntos
    ruta_cv = PROJECT_ROOT / config_app["cv_file"]
    ruta_cl = PROJECT_ROOT / config_app["cl_file"]
    
    adjuntos = []
    if ruta_cv.exists():
        adjuntos.append(str(ruta_cv))
    else:
        print(f"aviso: no se encontro el CV: {ruta_cv}")
        print("  compilar con: lualatex cv/main_{}.tex".format(args.company))
    
    if ruta_cl.exists():
        adjuntos.append(str(ruta_cl))
    else:
        print(f"aviso: no se encontro la carta: {ruta_cl}")
        print("  compilar con: xelatex cover_letters/cover_{}_*.tex".format(args.company))
    
    # print(f"DEBUG: adjuntos = {adjuntos}")  # lo dejo por si necesito depurar
    print(f"\n{'='*50}")
    print(f"postulacion: {config_app['company']}")
    print(f"puesto: {config_app['role']}")
    print(f"para: {email_destino}")
    print(f"asunto: {asunto}")
    print(f"adjuntos: {len(adjuntos)}")
    for adj in adjuntos:
        print(f"  - {Path(adj).name}")
    print(f"{'='*50}")
    
    if args.dry_run:
        print(f"\ncuerpo del email:\n{cuerpo}\n")
        print("dry run - no se abre Outlook")
        return
    
    # abrir en Outlook
    exito = False
    if args.mailto:
        exito = open_in_default_email_client(email_destino, asunto, cuerpo, adjuntos)
    else:
        exito = open_in_outlook(email_destino, asunto, cuerpo, adjuntos)
    
    if exito:
        update_tracker(
            empresa=config_app["company"],
            puesto=config_app["role"],
            sector=config_app["sector"],
            fuente=config_app.get("source", ""),
        )
        print(f"\nlisto! la ventana de Outlook esta abierta, haz clic en enviar cuando quieras")
        print(f"postular aqui: {config_app['url']}")
    else:
        print("\nno se pudo abrir el email")
        print("asegurate de tener Outlook instalado y configurado")


if __name__ == "__main__":
    main()
