#!/usr/bin/env python3
"""
servidor api para el job assistant
flask backend que sirve el dashboard y gestiona busquedas, envio de emails, etc.

uso:
    python scripts/api_server.py
    python scripts/api_server.py --port 8080
"""

import csv
import json
import os
import sys
import argparse
import hashlib
import re
import time
from pathlib import Path
from datetime import datetime
from urllib.parse import quote_plus
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

PROJECT_ROOT = Path(__file__).parent.parent
TRACKER_FILE = PROJECT_ROOT / "job_search_tracker.csv"  # donde guardo el tracker
CV_DIR = PROJECT_ROOT / "cv"
CL_DIR = PROJECT_ROOT / "cover_letters"
OUTPUT_DIR = PROJECT_ROOT / "job_scraper"
SEEN_FILE = OUTPUT_DIR / "seen_jobs.json"
CONFIG_FILE = PROJECT_ROOT / "config.json"

app = Flask(__name__, static_folder=str(PROJECT_ROOT))
CORS(app)  # para que no de errores de cors

# queries por area de especializacion, estas son las que uso normalmente
# si quiero mas despues las anyado aqui
SEARCH_QUERIES = {
    "cybersecurity": [
        {"query": "junior ciberseguridad", "location": "Madrid"},
        {"query": "SOC analyst junior", "location": "Madrid"},
        {"query": "analista seguridad junior", "location": "Madrid"},
        {"query": "beca ciberseguridad", "location": "Madrid"},
        {"query": "junior cybersecurity analyst", "location": "Madrid"},
        {"query": "junior DevSecOps", "location": "Madrid"},
        {"query": "GRC junior ciberseguridad", "location": "Madrid"},
        {"query": "analista SOC", "location": "Madrid"},
        # {"query": "pentester junior", "location": "Madrid"},  # esto no funciona bien en las busquedas
        # {"query": "SOC level 1", "location": "Madrid"},  # lo comento porque no devuelve nada
    ],
    "developer": [
        {"query": "junior full stack developer", "location": "Madrid"},
        {"query": "junior java developer", "location": "Madrid"},
        {"query": "junior angular developer", "location": "Madrid"},
        {"query": "junior spring boot", "location": "Madrid"},
        {"query": "desarrollador java junior", "location": "Madrid"},
        {"query": "junior backend developer", "location": "Madrid"},
        {"query": "junior react developer", "location": "Madrid"},
        {"query": "junior python developer", "location": "Madrid"},
    ],
}

PLATFORMS = {
    "indeed": {
        "name": "Indeed",
        "url": "https://es.indeed.com/jobs?q={query}&l={location}&fromage=14",
    },
    "infojobs": {
        "name": "InfoJobs",
        "url": "https://www.infojobs.net/ofertas-trabajo/{query}",
    },
    "tecnoempleo": {
        "name": "Tecnoempleo",
        "url": "https://www.tecnoempleo.com/buscador-empleo.php?q={query}&loc={location}",
    },
    "linkedin": {
        "name": "LinkedIn",
        "url": "https://www.linkedin.com/jobs/search/?keywords={query}&location=Madrid%2C+Espa%C3%B1a&f_TPR=r604800",
    },
}

DEAL_BREAKERS = [
    r"carnet de conducir", r"driving license", r"permiso de conducir",
    r"relocation", r"reubicacion", r"reubicación",
    r"3\+ ?a[ñn]os", r"5\+ ?a[ñn]os", r"senior", r"experiencia mínima.*[345]",
]

# keywords del perfil del candidato
PROFILE_KEYWORDS = {
    "cybersecurity": [
        "ciberseguridad", "cybersecurity", "SOC", "analista seguridad",
        "GRC", "threat detection", "threat intelligence", "Wazuh", "SIEM",
        "ethical hacking", "offensive security", "blue team", "defensive",
    ],
    "developer": [
        "full stack", "java", "spring boot", "angular", "react",
        "python", "fastapi", "backend", "frontend", "REST API",
        "docker", "linux", "postgresql", "git", "TypeScript",
    ],
}


@app.route("/")
def index():
    return send_from_directory(str(PROJECT_ROOT), "dashboard.html")


@app.route("/api/stats")
def get_stats():
    apps = _load_tracker()
    return jsonify({
        "total": len(apps),
        "applied": sum(1 for a in apps if a["status"] == "applied"),
        "found": sum(1 for a in apps if a["status"] == "found"),
        "interview": sum(1 for a in apps if a["status"] == "interview"),
        "offer": sum(1 for a in apps if a["status"] == "offer"),
        "rejected": sum(1 for a in apps if a["status"] == "rejected"),
        # "pending": sum(1 for a in apps if a["status"] == "pending"),  # lo comento porque no uso este estado
    })


@app.route("/api/refresh")
def refresh():
    apps = _load_tracker()
    # esto es igual que get_stats pero devuelve todo, no me apetece refactorizar
    stats = {
        "total": len(apps),
        "applied": sum(1 for a in apps if a["status"] == "applied"),
        "found": sum(1 for a in apps if a["status"] == "found"),
        "interview": sum(1 for a in apps if a["status"] == "interview"),
        "offer": sum(1 for a in apps if a["status"] == "offer"),
        "rejected": sum(1 for a in apps if a["status"] == "rejected"),
    }
    return jsonify({"ok": True, "stats": stats, "applications": apps, "sync": datetime.now().isoformat()})


@app.route("/api/applications")
def get_applications():
    apps = _load_tracker()
    return jsonify(apps)


@app.route("/api/send-emails", methods=["POST"])
def send_emails():
    apps = _load_tracker()
    pendientes = [a for a in apps if a["status"] == "found"]

    if not pendientes:
        return jsonify({"ok": True, "sent": 0, "message": "no hay aplicaciones pendientes"})

    enviados = 0
    errores = []

    sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
    from send_application import APPLICATIONS, EMAIL_BODIES, open_in_outlook, generate_email_body

    for app in pendientes:
        empresa = app["company"]
        puesto = app["role"]
        sector = app.get("sector", "")

        config_app = None

        # busco match exacto por empresa
        coincidencias_exactas = []
        for nombre, config in APPLICATIONS.items():
            if nombre.lower() == empresa.lower():
                coincidencias_exactas.append((nombre, config))

        if len(coincidencias_exactas) == 1:
            config_app = coincidencias_exactas[0][1]
        elif len(coincidencias_exactas) > 1:
            # si hay varias entradas para la misma empresa, intento por sector o rol
            puesto_lower = puesto.lower()
            for nombre, config in coincidencias_exactas:
                config_sector = config.get("sector", "").lower()
                config_puesto = config.get("role", "").lower()
                if sector and config_sector and sector.lower() == config_sector:
                    config_app = config
                    break
                if "fullstack" in puesto_lower or "full stack" in puesto_lower:
                    if "fullstack" in config_puesto or "full stack" in config_puesto:
                        config_app = config
                        break
                if any(kw in puesto_lower for kw in ["ciberseguridad", "cybersecurity", "seguridad", "soc", "grc"]):
                    if any(kw in config_puesto for kw in ["ciberseguridad", "cybersecurity", "seguridad", "soc", "grc"]):
                        config_app = config
                        break
            if not config_app:
                config_app = coincidencias_exactas[0][1]

        if not config_app:
            # busqueda aproximada
            mejor_longitud = 0
            for nombre, config in APPLICATIONS.items():
                if empresa.lower() in nombre.lower() and len(nombre) > mejor_longitud:
                    config_app = config
                    mejor_longitud = len(nombre)
                elif nombre.lower() in empresa.lower() and len(nombre) > mejor_longitud:
                    config_app = config
                    mejor_longitud = len(nombre)

        if not config_app:
            errores.append(f"{empresa}: no se encontro configuracion")
            continue

        email_destino = config_app.get("email_to", "")
        if not email_destino:
            errores.append(f"{empresa}: no hay email configurado")
            continue

        ruta_cv = PROJECT_ROOT / config_app["cv_file"]
        ruta_cl = PROJECT_ROOT / config_app["cl_file"]
        adjuntos = []
        if ruta_cv.exists():
            adjuntos.append(str(ruta_cv))
        if ruta_cl.exists():
            adjuntos.append(str(ruta_cl))

        cuerpo = generate_email_body(config_app["company"], config_app["role"])
        asunto = config_app["email_subject"]

        try:
            ok = open_in_outlook(email_destino, asunto, cuerpo, adjuntos)
            if ok:
                enviados += 1
                _update_status(empresa, puesto, "applied")
        except Exception as e:
            errores.append(f"{empresa}: {str(e)}")

    return jsonify({
        "ok": True,
        "sent": enviados,
        "errors": errores,
        "message": f"{enviados} ventana(s) de Outlook abierta(s)"
    })


@app.route("/api/search-jobs", methods=["POST"])
def search_jobs():
    data = request.get_json() or {}
    focus = data.get("focus", "all")
    platform_filter = data.get("platform", None)
    config = _load_config()
    location = config.get("target_location", "Madrid")

    if focus == "profile":
        queries = []
        for kw in PROFILE_KEYWORDS["cybersecurity"][:4]:
            queries.append({"query": f"junior {kw}", "location": location})
        for kw in PROFILE_KEYWORDS["developer"][:4]:
            queries.append({"query": f"junior {kw}", "location": location})
    elif focus == "cybersecurity":
        queries = SEARCH_QUERIES["cybersecurity"]
    elif focus == "developer":
        queries = SEARCH_QUERIES["developer"]
    else:
        queries = SEARCH_QUERIES["cybersecurity"] + SEARCH_QUERIES["developer"]

    seen = _load_seen()
    new_jobs = []
    search_log = []

    platforms_to_search = [platform_filter] if platform_filter else list(PLATFORMS.keys())

    for platform_key in platforms_to_search:
        if platform_key not in PLATFORMS:
            continue
        platform = PLATFORMS[platform_key]

        # solo hago 3 queries por plataforma, si pongo mas tarda mucho
        for q in queries[:3]:
            url = platform["url"].format(
                query=quote_plus(q["query"]),
                location=quote_plus(q["location"])
            )
            search_log.append({
                "platform": platform["name"],
                "query": q["query"],
                "url": url,
            })

            # el md5 es para que cada busqueda tenga un id unico por dia
            job_id = hashlib.md5(f"{platform_key}:{q['query']}:{datetime.now().date()}".encode()).hexdigest()[:10]

            if job_id not in seen.get("seen", {}):
                new_jobs.append({
                    "id": job_id,
                    "platform": platform["name"],
                    "query": q["query"],
                    "location": q["location"],
                    "url": url,
                    "found_at": datetime.now().isoformat(),
                    "status": "new",
                })
                seen.setdefault("seen", {})[job_id] = datetime.now().isoformat()

    _save_seen(seen)

    results_file = OUTPUT_DIR / "search_results.json"
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    existing = []
    if results_file.exists():
        with open(results_file, "r", encoding="utf-8") as f:
            existing = json.load(f)

    existing_ids = {j["id"] for j in existing}
    added = 0
    for job in new_jobs:
        if job["id"] not in existing_ids:
            existing.append(job)
            added += 1

    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)

    return jsonify({
        "ok": True,
        "new_jobs": added,
        "total_searches": len(search_log),
        "search_log": search_log,
        "jobs": new_jobs[:20],
        "message": f"{added} nuevas ofertas encontradas en {len(platforms_to_search)} plataformas"
    })


@app.route("/api/open-job", methods=["POST"])
def open_job():
    data = request.get_json() or {}
    url = data.get("url", "")
    if url:
        import webbrowser
        webbrowser.open(url)
        return jsonify({"ok": True})
    return jsonify({"ok": False, "error": "no url"})


# TODO: mirar si se puede subir mas de un CV a la vez
@app.route("/api/import-cv", methods=["POST"])
def import_cv():
    if "file" not in request.files:
        return jsonify({"ok": False, "error": "no se ha subido ningun archivo"})

    archivo = request.files["file"]
    if not archivo.filename:
        return jsonify({"ok": False, "error": "no se ha seleccionado ningun archivo"})

    nombre = archivo.filename
    ruta_guardado = CV_DIR / nombre
    CV_DIR.mkdir(parents=True, exist_ok=True)
    archivo.save(str(ruta_guardado))

    return jsonify({
        "ok": True,
        "filename": nombre,
        "path": str(ruta_guardado.relative_to(PROJECT_ROOT)),
        "message": f"cv importado: {nombre}"
    })


@app.route("/api/cv-files")
def cv_files():
    CV_DIR.mkdir(parents=True, exist_ok=True)
    archivos = []
    for f in sorted(CV_DIR.iterdir()):
        if f.suffix.lower() in (".pdf", ".tex", ".docx"):
            archivos.append({
                "name": f.name,
                "size": f.stat().st_size,
                "modified": datetime.fromtimestamp(f.stat().st_mtime).isoformat(),
                "type": f.suffix.lower(),
            })
    return jsonify(archivos)


@app.route("/api/profile", methods=["GET"])
def get_profile():
    config = _load_config()
    return jsonify(config)


@app.route("/api/profile", methods=["POST"])
def save_profile():
    data = request.get_json() or {}
    config = _load_config()

    if "linkedin_url" in data:
        config["linkedin_url"] = data["linkedin_url"]
    if "custom_keywords" in data:
        config["custom_keywords"] = data["custom_keywords"]
    if "target_location" in data:
        config["target_location"] = data["target_location"]

    _save_config(config)
    return jsonify({"ok": True, "config": config})


@app.route("/api/profile/search-keywords", methods=["GET"])
def get_search_keywords():
    config = _load_config()
    custom = config.get("custom_keywords", [])

    all_cyber = list(PROFILE_KEYWORDS["cybersecurity"])
    all_dev = list(PROFILE_KEYWORDS["developer"])

    if custom:
        all_cyber.extend(custom)
        all_dev.extend(custom)

    return jsonify({
        "cybersecurity": all_cyber,
        "developer": all_dev,
        "linkedin_url": config.get("linkedin_url", ""),
        "target_location": config.get("target_location", "Madrid"),
    })


@app.route("/api/profile/photo", methods=["POST"])
def upload_photo():
    if "photo" not in request.files:
        return jsonify({"ok": False, "error": "no se ha subido ninguna foto"})

    foto = request.files["photo"]
    if not foto.filename:
        return jsonify({"ok": False, "error": "no se ha seleccionado ningun archivo"})

    ext = Path(foto.filename).suffix.lower()
    if ext not in (".jpg", ".jpeg", ".png", ".gif", ".webp"):
        return jsonify({"ok": False, "error": "formato no valido"})

    carpeta_guardado = PROJECT_ROOT / "static"
    carpeta_guardado.mkdir(parents=True, exist_ok=True)
    ruta_guardado = carpeta_guardado / f"profile_photo{ext}"
    foto.save(str(ruta_guardado))

    config = _load_config()
    config["photo_path"] = f"static/profile_photo{ext}"
    _save_config(config)

    return jsonify({"ok": True, "photo_url": f"static/profile_photo{ext}"})


@app.route("/static/<path:filename>")
def serve_static(filename):
    return send_from_directory(str(PROJECT_ROOT / "static"), filename)


def _load_tracker() -> list:
    if not TRACKER_FILE.exists():
        return []
    with open(TRACKER_FILE, "r", encoding="utf-8") as f:
        # no uso pandas porque es un csv sencillo y no quiero instalar dependencias
        return list(csv.DictReader(f))


def _update_status(company: str, role: str, new_status: str):
    apps = _load_tracker()
    for app in apps:
        if app["company"].lower() == company.lower() and app["role"].lower() == role.lower():
            app["status"] = new_status
            break

    fields = ["date", "company", "sector", "role", "role_type", "channel",
              "status", "contact_person", "fit_rating", "notes", "cv_file",
              "cover_letter_file", "source"]

    with open(TRACKER_FILE, "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for app in apps:
            writer.writerow({k: app.get(k, "") for k in fields})


def _load_seen() -> dict:
    if SEEN_FILE.exists():
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"seen": {}}


def _save_seen(seen: dict):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    # antes escribia directamente pero a veces se corrompia el json
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(seen, f, indent=2, ensure_ascii=False)


def _load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    # esta bien que tenga valores por defecto pero a veces me olvido de configurar la ubicacion
    return {"linkedin_url": "", "custom_keywords": [], "target_location": "Madrid"}


def _save_config(config: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="job assistant api server")
    parser.add_argument("--port", type=int, default=5000)  # el 5000 no lo he cambiado nunca, funciona bien
    parser.add_argument("--host", type=str, default="127.0.0.1")
    args = parser.parse_args()

    print(f"\njob assistant api server")
    print(f"=" * 40)
    print(f"dashboard: http://{args.host}:{args.port}")
    print(f"api:       http://{args.host}:{args.port}/api/")
    print(f"=" * 40)
    print(f"ctrl+c para detener\n")

    # TODO: en algun momento meter un logger en vez de print
    # TODO: esto no deberia funcionar con debug=True en produccion pero bueno
    app.run(host=args.host, port=args.port, debug=True)
