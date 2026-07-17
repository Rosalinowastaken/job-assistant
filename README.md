# Job Application Assistant

Herramienta propia para automatizar el proceso de busqueda y postulacion de empleo en ciberseguridad y desarrollo full stack en Madrid.

## Descripcion

Un asistente personal que gestiona todo el proceso de busqueda y postulacion:

- Busca ofertas en LinkedIn, Indeed, Tecnoempleo e InfoJobs, eliminando duplicados automaticamente.
- Genera CVs y cartas de presentacion personalizados con LaTeX, adaptando el contenido al perfil que pide cada empresa.
- Verifica que cada PDF sea legible por los sistemas de seleccion automatizada (ATS).
- Prepara los emails con los documentos adjuntos, listos para enviar desde Outlook.
- Incluye un panel de control web donde puedo ver el estado de todas las postulaciones y buscar nuevas ofertas por perfil.

## Tecnologias utilizadas

- **Backend:** Python, Flask, API REST
- **Frontend:** HTML, CSS, JavaScript puro
- **Documentos:** LaTeX (LuaLaTeX, XeLaTeX), moderncv
- **Automatizacion:** PowerShell, win32com
- **Verificacion:** PyMuPDF (para ATS)

## Estructura del proyecto

```
ai-job-search/
├── dashboard.html              # Panel de control web
├── scripts/
│   ├── api_server.py           # Backend Flask con API REST
│   ├── search_multiplatform.py # Buscador multiplataforma
│   ├── send_application.py     # Automatizacion de envio de emails
│   ├── test_ats.py             # Verificador de cumplimiento ATS
│   └── pipeline.sh             # Pipeline de automatizacion
├── cv/                         # CVs en LaTeX (moderncv)
├── cover_letters/              # Cartas de presentacion en LaTeX
├── static/                     # Archivos estaticos del dashboard
├── config.json                 # Configuracion del asistente
└── job_search_tracker.csv      # Seguimiento de postulaciones
```

## Como funciona

1. **Busqueda:** El sistema busca ofertas en multiples plataformas y elimina duplicados automaticamente.
2. **Generacion:** Crea CVs y cartas de presentacion personalizados para cada empresa.
3. **Verificacion:** Comprueba que cada PDF sea legible por sistemas ATS y que las palabras clave aparezcan.
4. **Envio:** Prepara los emails con los documentos adjuntos, listos para enviar.
5. **Seguimiento:** Gestiona el estado de cada postulacion desde el panel de control.

## Instalacion

### Requisitos

- Python 3.10+
- LaTeX distribution (MiKTeX o TeX Live)
- Microsoft Outlook (para envio de emails)

### Pasos

1. Clonar el repositorio:
```bash
git clone https://github.com/Rosalinowastaken/ai-job-search.git
cd ai-job-search
```

2. Instalar dependencias:
```bash
pip install flask flask-cors pymupdf pywin32
```

3. Iniciar el servidor:
```bash
python scripts/api_server.py --port 5000
```

4. Abrir el panel de control:
```
http://localhost:5000
```

## Uso

1. Abrir el panel de control en el navegador.
2. Usar "Buscar por Mi Perfil" para encontrar ofertas relevantes.
3. Seleccionar ofertas y generar paquetes de postulacion.
4. Revisar los documentos generados antes de enviar.
5. Usar "Enviar Emails" para abrir Outlook con los documentos adjuntos.

## Resultados

- 21 paquetes completos (CV + carta) generados.
- 42 documentos verificados como aptos para sistemas ATS.
- 14 postulaciones enviadas, 7 pendientes.
- Integracion con multiples plataformas de busqueda de empleo.

## Aprendizajes

- La IA es una herramienta util, pero no un sustituto del esfuerzo propio.
- Tanto el diseno como el codigo han sido revisados y corregidos manualmente.
- Entender como funcionan los sistemas de seleccion desde dentro cambia la forma de disenar documentos.
- Personalizar cada postulacion marca la diferencia, aunque se haga de forma automatica.

## Licencia

MIT
