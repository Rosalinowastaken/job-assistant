#!/usr/bin/env python3
"""
buscador de empleo multiplataforma para el mercado espaniol
busca en linkedin, indeed, tecnoempleo e infojobs a la vez
los resultados se guardan en json para despues evaluarlos

uso:
    python scripts/search_multiplatform.py
    python scripts/search_multiplatform.py --platform infojobs
    python scripts/search_multiplatform.py --focus cybersecurity
    python scripts/search_multiplatform.py --focus developer
"""

import json
import sys
import argparse
import hashlib
import re
from pathlib import Path
from datetime import datetime, timedelta
from urllib.parse import quote_plus, urlencode

PROJECT_ROOT = Path(__file__).parent.parent
OUTPUT_DIR = PROJECT_ROOT / "job_scraper"
SEEN_FILE = OUTPUT_DIR / "seen_jobs.json"
RESULTS_FILE = OUTPUT_DIR / "multiplatform_results.json"

SEARCH_QUERIES = {
    "cybersecurity": [
        {"query": "junior ciberseguridad", "location": "Madrid"},
        {"query": "SOC analyst junior", "location": "Madrid"},
        {"query": "analista seguridad junior", "location": "Madrid"},
        {"query": "beca ciberseguridad", "location": "Madrid"},
        {"query": "junior cybersecurity analyst", "location": "Madrid"},
        {"query": "junior DevSecOps", "location": "Madrid"},
        # {"query": "junior security analyst", "location": "Madrid"},  # esto no funciona en infojobs
        {"query": "GRC junior ciberseguridad", "location": "Madrid"},
        {"query": "analista SOC", "location": "Madrid"},
        # {"query": "cybersecurity intern", "location": "Madrid"},  # lo comento porque solo devuelve practicas
    ],
    "developer": [
        {"query": "junior full stack developer", "location": "Madrid"},
        {"query": "junior java developer", "location": "Madrid"},
        {"query": "junior angular developer", "location": "Madrid"},
        {"query": "junior spring boot", "location": "Madrid"},
        {"query": "desarrollador java junior", "location": "Madrid"},
        {"query": "junior backend developer", "location": "Madrid"},
        {"query": "junior frontend developer", "location": "Madrid"},
        {"query": "junior react developer", "location": "Madrid"},
        {"query": "junior python developer", "location": "Madrid"},
        {"query": "junior web developer", "location": "Madrid"},
    ],
    "remote": [
        {"query": "junior developer remoto", "location": "Espana"},
        {"query": "junior cybersecurity remote", "location": "Espana"},
        {"query": "SOC analyst remote", "location": "Espana"},
        {"query": "junior java remote", "location": "Espana"},
    ],
}

PLATFORMS = {
    "infojobs": {
        "name": "InfoJobs",
        "base_url": "https://www.infojobs.net",
        "search_url": "https://www.infojobs.net/ofertas-trabajo/{query}",
        "enabled": True,
    },
    "linkedin": {
        "name": "LinkedIn",
        "base_url": "https://www.linkedin.com",
        "search_url": "https://www.linkedin.com/jobs/search/?keywords={query}&location={location}&f_TPR=r604800",
        "enabled": True,
    },
    "indeed": {
        "name": "Indeed",
        "base_url": "https://es.indeed.com",
        "search_url": "https://es.indeed.com/jobs?q={query}&l={location}&fromage=14",
        "enabled": True,
    },
    "tecnoempleo": {
        "name": "Tecnoempleo",
        "base_url": "https://www.tecnoempleo.com",
        "search_url": "https://www.tecnoempleo.com/buscador-empleo.php?q={query}&loc={location}",
        "enabled": True,
    },
    # Glassdoor lo he quitado porque no funciona bien con webfetch, hay que hacer login
    # "glassdoor": {
    #     "name": "Glassdoor",
    #     "base_url": "https://www.glassdoor.com",
    #     "search_url": "https://www.glassdoor.com/Job/madrid-junior-developer-jobs-SRCH_IL.0,6_IC3025432_KO7,25.htm",
    #     "enabled": False,
    # },
}

DEAL_BREAKERS = [
    r"carnet de conducir",
    r"driving license",
    r"permiso de conducir",
    r"relocation",
    r"reubicacion",
    r"reubicación",
    r"3\+ años de experiencia",
    r"5\+ años de experiencia",
    r"senior",
]


def generar_id_oferta(titulo: str, empresa: str, url: str = "") -> str:
    raw = f"{titulo.lower().strip()}|{empresa.lower().strip()}|{url}"
    return hashlib.md5(raw.encode()).hexdigest()[:12]


def cargar_ofertas_vistas() -> dict:
    if SEEN_FILE.exists():
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"seen": {}}


def guardar_ofertas_vistas(vistas: dict):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(vistas, f, indent=2, ensure_ascii=False)


def comprobar_requisitos_excluyentes(texto: str) -> list:
    encontrados = []
    texto_lower = texto.lower()
    for patron in DEAL_BREAKERS:
        if re.search(patron, texto_lower):
            encontrados.append(patron)
    return encontrados


def construir_url_busqueda(plataforma: str, query: str, ubicacion: str) -> str:
    config = PLATFORMS.get(plataforma)
    if not config:
        return ""

    query_encoded = quote_plus(query)
    ubicacion_encoded = quote_plus(ubicacion)

    url = config["search_url"].format(
        query=query_encoded,
        location=ubicacion_encoded
    )
    return url


def obtener_todas_urls_busqueda(foco: str = None, plataformas: list = None) -> list:
    urls = []

    if foco and foco in SEARCH_QUERIES:
        queries = SEARCH_QUERIES[foco]
    else:
        queries = SEARCH_QUERIES.get("cybersecurity", []) + SEARCH_QUERIES.get("developer", [])

    if plataformas:
        plataformas_activas = {p: PLATFORMS[p] for p in plataformas if p in PLATFORMS}
    else:
        plataformas_activas = PLATFORMS

    for clave_plataforma, config_plataforma in plataformas_activas.items():
        if not config_plataforma.get("enabled", True):
            continue

        for datos_query in queries:
            url = construir_url_busqueda(
                clave_plataforma,
                datos_query["query"],
                datos_query["location"]
            )
            if url:
                urls.append({
                    "platform": clave_plataforma,
                    "platform_name": config_plataforma["name"],
                    "query": datos_query["query"],
                    "location": datos_query["location"],
                    "url": url,
                })

    return urls


def guardar_resultados(resultados: list, ruta_salida: Path):
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    existentes = []
    if ruta_salida.exists():
        with open(ruta_salida, "r", encoding="utf-8") as f:
            existentes = json.load(f)

    ids_existentes = {j.get("id") for j in existentes}
    ofertas_nuevas = []
    for oferta in resultados:
        if oferta["id"] not in ids_existentes:
            ofertas_nuevas.append(oferta)
            ids_existentes.add(oferta["id"])

    todos = existentes + ofertas_nuevas

    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(todos, f, indent=2, ensure_ascii=False)

    return len(ofertas_nuevas)


def main():
    parser = argparse.ArgumentParser(description="buscador multiplataforma de empleo")
    parser.add_argument("--platform", type=str, choices=["infojobs", "linkedin", "indeed", "tecnoempleo"],
                        help="buscar solo en una plataforma")
    parser.add_argument("--focus", type=str, choices=["cybersecurity", "developer", "remote"],
                        help="filtrar por tipo de puesto")
    parser.add_argument("--list-queries", action="store_true",
                        help="mostrar las queries de busqueda y salir")
    parser.add_argument("--dry-run", action="store_true",
                        help="mostrar urls sin buscar")
    parser.add_argument("--output", type=str, default=str(RESULTS_FILE),
                        help="archivo de salida")
    args = parser.parse_args()

    if args.list_queries:
        plataformas = [args.platform] if args.platform else list(PLATFORMS.keys())
        foco = args.focus or "all"

        print(f"\nqueries de busqueda ({foco})")
        print("=" * 60)

        urls = obtener_todas_urls_busqueda(args.focus, plataformas)

        por_plataforma = {}
        for item in urls:
            p = item["platform_name"]
            if p not in por_plataforma:
                por_plataforma[p] = []
            por_plataforma[p].append(item)

        for plataforma, items in por_plataforma.items():
            print(f"\n{plataforma}:")
            for item in items:
                print(f"  [{item['location']}] {item['query']}")
                print(f"    -> {item['url'][:80]}...")

        print(f"\ntotal: {len(urls)} urls de busqueda")
        return

    plataformas = [args.platform] if args.platform else None

    todas_urls = obtener_todas_urls_busqueda(args.focus, plataformas)

    print(f"\nbuscador multiplataforma de empleo")
    print(f"=" * 50)
    print(f"foco: {args.focus or 'todo (ciberseguridad + desarrollo)'}")
    print(f"plataformas: {', '.join(set(u['platform_name'] for u in todas_urls))}")
    print(f"total busquedas: {len(todas_urls)}")
    print()

    if args.dry_run:
        # esto es para probar sin buscar de verdad
        print("dry run - urls de busqueda:")
        for item in todas_urls:
            print(f"  [{item['platform_name']}] {item['query']} ({item['location']})")
            print(f"    -> {item['url'][:100]}...")
        return

    # antes guardaba todo en un solo archivo pero seMe acumulabanOfertas repetidas
    plan_busqueda = {
        "generated_at": datetime.now().isoformat(),
        "focus": args.focus or "all",
        "total_searches": len(todas_urls),
        "platforms": list(set(u["platform_name"] for u in todas_urls)),
        "searches": todas_urls,
        "instructions": (
            "usar webfetch para scrapear cada url. por cada oferta encontrada:\n"
            "1. extraer: titulo, empresa, ubicacion, descripcion, url\n"
            "2. comprobar requisitos excluyentes (carnet de conducir, relocation, mucha experiencia)\n"
            "3. saltar si ya esta en seen_jobs.json\n"
            "4. guardar ofertas nuevas en el archivo de salida\n"
            "5. actualizar seen_jobs.json con los nuevos ids\n"
            "6. presentar resultados ordenados por fit (high > medium > low)"
        ),
    }

    ruta_salida = Path(args.output)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with open(ruta_salida, "w", encoding="utf-8") as f:
        json.dump(plan_busqueda, f, indent=2, ensure_ascii=False)

    print(f"plan de busqueda guardado en: {ruta_salida}")
    print(f"\nel agente de ia ejecutara estas busquedas y rellenara los resultados.")


if __name__ == "__main__":
    main()
