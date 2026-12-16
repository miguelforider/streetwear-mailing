#!/usr/bin/env python3
"""
Streetwear Newsletter Fetcher & Archiver (Mail.tm API)
Descarga newsletters de Mail.tm, detecta la marca y su categoría
('Directos moto', 'Streetwear', 'Técnica') y las guarda con HTML íntegro.
"""

import html as html_lib
import json
import os
import random
import re
import shutil
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ARCHIVE_DIR = BASE_DIR / "archive"
INDEX_FILE = ARCHIVE_DIR / "index.json"
PROCESSED_FILE = ARCHIVE_DIR / "processed_ids.json"
ENV_FILE = BASE_DIR / ".env"
API_BASE = "https://api.mail.tm"

BRAND_MAP = {
    # Directos moto
    "alpinestars": ("Alpinestars", "Directos moto"),
    "bull-it": ("Bull-it", "Directos moto"),
    "bullit": ("Bull-it", "Directos moto"),
    "bull it": ("Bull-it", "Directos moto"),
    "dainese": ("Dainese", "Directos moto"),
    "deus": ("Deus Ex Machina", "Directos moto"),
    "deuscustoms": ("Deus Ex Machina", "Directos moto"),
    "deus ex machina": ("Deus Ex Machina", "Directos moto"),
    "fuel": ("Fuel Motorcycles", "Directos moto"),
    "fuelmotorcycles": ("Fuel Motorcycles", "Directos moto"),
    "fuel motorcycles": ("Fuel Motorcycles", "Directos moto"),
    "icon": ("Icon", "Directos moto"),
    "rideicon": ("Icon", "Directos moto"),
    "johndoe": ("John Doe", "Directos moto"),
    "john doe": ("John Doe", "Directos moto"),
    "john-doe": ("John Doe", "Directos moto"),
    "ridejohndoe": ("John Doe", "Directos moto"),
    "knox": ("Knox", "Directos moto"),
    "planet-knox": ("Knox", "Directos moto"),
    "planet knox": ("Knox", "Directos moto"),
    "leftlane": ("Leftlane", "Directos moto"),
    "left lane": ("Leftlane", "Directos moto"),
    "pando": ("Pando Moto", "Directos moto"),
    "pandomoto": ("Pando Moto", "Directos moto"),
    "pando moto": ("Pando Moto", "Directos moto"),
    "pmj": ("PMJ", "Directos moto"),
    "pmj jeans": ("PMJ", "Directos moto"),
    "resurgence": ("Resurgence Gear", "Directos moto"),
    "resurgencegear": ("Resurgence Gear", "Directos moto"),
    "resurgence gear": ("Resurgence Gear", "Directos moto"),
    "revit": ("REV'IT!", "Directos moto"),
    "revitsport": ("REV'IT!", "Directos moto"),
    "rev'it": ("REV'IT!", "Directos moto"),
    "ridingculture": ("Riding Culture", "Directos moto"),
    "riding culture": ("Riding Culture", "Directos moto"),
    "saint": ("SA1NT", "Directos moto"),
    "sa1nt": ("SA1NT", "Directos moto"),
    "spidi": ("Spidi", "Directos moto"),
    "tobacco": ("Tobacco Motorwear", "Directos moto"),
    "tobaccomotorwear": ("Tobacco Motorwear", "Directos moto"),
    "tobacco motorwear": ("Tobacco Motorwear", "Directos moto"),
    "tucano": ("Tucano Urbano", "Directos moto"),
    "tucanourbano": ("Tucano Urbano", "Directos moto"),
    "tucano urbano": ("Tucano Urbano", "Directos moto"),
    "wildust": ("Wildust", "Directos moto"),
    "wildust sisters": ("Wildust", "Directos moto"),
    "aether": ("Aether Apparel", "Directos moto"),
    "aetherapparel": ("Aether Apparel", "Directos moto"),
    "aether apparel": ("Aether Apparel", "Directos moto"),
    "ageofglory": ("Age of Glory", "Directos moto"),
    "ageofglorygarments": ("Age of Glory", "Directos moto"),
    "age of glory": ("Age of Glory", "Directos moto"),
    "bikeshed": ("Bike Shed", "Directos moto"),
    "bikeshedmoto": ("Bike Shed", "Directos moto"),
    "bike shed": ("Bike Shed", "Directos moto"),
    "biltwell": ("Biltwell", "Directos moto"),
    "biltwellinc": ("Biltwell", "Directos moto"),
    "bycity": ("By City", "Directos moto"),
    "by city": ("By City", "Directos moto"),
    "goldtop": ("Goldtop", "Directos moto"),
    "hedon": ("Hedon", "Directos moto"),
    "janemotorcycles": ("Jane Motorcycles", "Directos moto"),
    "jane motorcycles": ("Jane Motorcycles", "Directos moto"),
    "klim": ("Klim", "Directos moto"),
    "kriega": ("Kriega", "Directos moto"),
    "malle": ("Malle London", "Directos moto"),
    "mallelondon": ("Malle London", "Directos moto"),
    "malle london": ("Malle London", "Directos moto"),
    "mosko": ("Mosko Moto", "Directos moto"),
    "moskomoto": ("Mosko Moto", "Directos moto"),
    "mosko moto": ("Mosko Moto", "Directos moto"),
    "rolandsands": ("Roland Sands Design", "Directos moto"),
    "roland sands": ("Roland Sands Design", "Directos moto"),

    # Streetwear
    "aime": ("Aimé Leon Dore", "Streetwear"),
    "aimeleondore": ("Aimé Leon Dore", "Streetwear"),
    "aime leon dore": ("Aimé Leon Dore", "Streetwear"),
    "ald": ("Aimé Leon Dore", "Streetwear"),
    "arte": ("Arte Antwerp", "Streetwear"),
    "arte-antwerp": ("Arte Antwerp", "Streetwear"),
    "arte antwerp": ("Arte Antwerp", "Streetwear"),
    "carhartt": ("Carhartt WIP", "Streetwear"),
    "carhartt-wip": ("Carhartt WIP", "Streetwear"),
    "carhartt wip": ("Carhartt WIP", "Streetwear"),
    "coldculture": ("Cold Culture", "Streetwear"),
    "cold culture": ("Cold Culture", "Streetwear"),
    "coldcultureworldwide": ("Cold Culture", "Streetwear"),
    "colebuxton": ("Cole Buxton", "Streetwear"),
    "cole buxton": ("Cole Buxton", "Streetwear"),
    "dailypaper": ("Daily Paper", "Streetwear"),
    "daily paper": ("Daily Paper", "Streetwear"),
    "dailypaperclothing": ("Daily Paper", "Streetwear"),
    "eme": ("Eme Studios", "Streetwear"),
    "eme studios": ("Eme Studios", "Streetwear"),
    "emestudios": ("Eme Studios", "Streetwear"),
    "fearofgod": ("Fear of God Essentials", "Streetwear"),
    "fear of god": ("Fear of God Essentials", "Streetwear"),
    "essentials": ("Fear of God Essentials", "Streetwear"),
    "gods": ("GODS", "Streetwear"),
    "fakegods": ("GODS", "Streetwear"),
    "fake gods": ("GODS", "Streetwear"),
    "fakegodsbrand": ("GODS", "Streetwear"),
    "kith": ("Kith", "Streetwear"),
    "laagam": ("Laagam", "Streetwear"),
    "orggeil": ("Orggeïl", "Streetwear"),
    "orggeïl": ("Orggeïl", "Streetwear"),
    "nude-project": ("Nude Project", "Streetwear"),
    "nudeproject": ("Nude Project", "Streetwear"),
    "nude project": ("Nude Project", "Streetwear"),
    "loveobsessed": ("LOVEOBSESSED", "Streetwear"),
    "love obsessed": ("LOVEOBSESSED", "Streetwear"),
    "ourlegacy": ("Our Legacy", "Streetwear"),
    "our legacy": ("Our Legacy", "Streetwear"),
    "palace": ("Palace", "Streetwear"),
    "palaceskateboards": ("Palace", "Streetwear"),
    "palace skateboards": ("Palace", "Streetwear"),
    "pangaia": ("Pangaia", "Streetwear"),
    "represent": ("Represent", "Streetwear"),
    "representclo": ("Represent", "Streetwear"),
    "represent clo": ("Represent", "Streetwear"),
    "scrapworld": ("Scrap World", "Streetwear"),
    "scrap world": ("Scrap World", "Streetwear"),
    "scuffers": ("Scuffers", "Streetwear"),
    "sportyandrich": ("Sporty & Rich", "Streetwear"),
    "sporty & rich": ("Sporty & Rich", "Streetwear"),
    "sporty and rich": ("Sporty & Rich", "Streetwear"),
    "ssstufff": ("SSSTUFFF", "Streetwear"),
    "stussy": ("Stüssy", "Streetwear"),
    "uniqlo": ("Uniqlo", "Streetwear"),
    "yuxus": ("Yuxus", "Streetwear"),

    # Técnica
    "alo": ("Alo", "Técnica"),
    "aloyoga": ("Alo", "Técnica"),
    "alo yoga": ("Alo", "Técnica"),
    "arcteryx": ("Arc'teryx", "Técnica"),
    "arc'teryx": ("Arc'teryx", "Técnica"),
    "ciele": ("Ciele", "Técnica"),
    "cieleathletics": ("Ciele", "Técnica"),
    "ciele athletics": ("Ciele", "Técnica"),
    "districtvision": ("District Vision", "Técnica"),
    "district vision": ("District Vision", "Técnica"),
    "ecoalf": ("Ecoalf", "Técnica"),
    "gymshark": ("Gymshark", "Técnica"),
    "houdini": ("Houdini", "Técnica"),
    "houdinisportswear": ("Houdini", "Técnica"),
    "houdini sportswear": ("Houdini", "Técnica"),
    "janji": ("Janji", "Técnica"),
    "nike": ("Nike ACG", "Técnica"),
    "nikeacg": ("Nike ACG", "Técnica"),
    "nike acg": ("Nike ACG", "Técnica"),
    "acg": ("Nike ACG", "Técnica"),
    "norrona": ("Norrøna", "Técnica"),
    "norrøna": ("Norrøna", "Técnica"),
    "on": ("On", "Técnica"),
    "on-running": ("On", "Técnica"),
    "on running": ("On", "Técnica"),
    "pasnormalstudios": ("Pas Normal Studios", "Técnica"),
    "pas normal studios": ("Pas Normal Studios", "Técnica"),
    "patagonia": ("Patagonia", "Técnica"),
    "patagonia-europe": ("Patagonia", "Técnica"),
    "patagonia europe": ("Patagonia", "Técnica"),
    "rapha": ("Rapha", "Técnica"),
    "satisfy": ("Satisfy", "Técnica"),
    "satisfyrunning": ("Satisfy", "Técnica"),
    "satisfy running": ("Satisfy", "Técnica"),
    "soar": ("SOAR", "Técnica"),
    "soarrunning": ("SOAR", "Técnica"),
    "soar running": ("SOAR", "Técnica"),
    "vuori": ("Vuori", "Técnica"),
    "vuoriclothing": ("Vuori", "Técnica"),
    "vuori clothing": ("Vuori", "Técnica"),
    "66north": ("66°North", "Técnica"),
    "66°north": ("66°North", "Técnica"),
    "66 north": ("66°North", "Técnica"),
    "albion": ("Albion", "Técnica"),
    "albioncycling": ("Albion", "Técnica"),
    "andwander": ("and Wander", "Técnica"),
    "and wander": ("and Wander", "Técnica"),
    "bandit": ("Bandit Running", "Técnica"),
    "banditrunning": ("Bandit Running", "Técnica"),
    "bandit running": ("Bandit Running", "Técnica"),
    "cafeducycliste": ("Café du Cycliste", "Técnica"),
    "cafe du cycliste": ("Café du Cycliste", "Técnica"),
    "café du cycliste": ("Café du Cycliste", "Técnica"),
    "cpcompany": ("C.P. Company", "Técnica"),
    "c.p. company": ("C.P. Company", "Técnica"),
    "cp company": ("C.P. Company", "Técnica"),
    "goldwin": ("Goldwin", "Técnica"),
    "goldwin-global": ("Goldwin", "Técnica"),
    "gorewear": ("Gorewear", "Técnica"),
    "klattermusen": ("Klättermusen", "Técnica"),
    "klättermusen": ("Klättermusen", "Técnica"),
    "krakatau": ("Krakatau", "Técnica"),
    "krakatauwear": ("Krakatau", "Técnica"),
    "maap": ("MAAP", "Técnica"),
    "peakperformance": ("Peak Performance", "Técnica"),
    "peak performance": ("Peak Performance", "Técnica"),
    "roa-hiking": ("ROA Hiking", "Técnica"),
    "roa hiking": ("ROA Hiking", "Técnica"),
    "salomon": ("Salomon", "Técnica"),
    "stoneisland": ("Stone Island", "Técnica"),
    "stone island": ("Stone Island", "Técnica"),
    "tracksmith": ("Tracksmith", "Técnica"),
    "veilance": ("Veilance", "Técnica"),
}


def load_env():
    """Carga variables desde el archivo .env sin dependencias externas."""
    env = {}
    if ENV_FILE.exists():
        with open(ENV_FILE, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    env[key.strip()] = val.strip().strip('"').strip("'")
    return env


def api_request(endpoint, method="GET", data=None, token=None, retries=4):
    """Realiza peticiones HTTP a la API de Mail.tm con reintentos ante rate-limit (429)."""
    url = f"{API_BASE}{endpoint}"
    headers = {
        "User-Agent": "Mozilla/5.0 (StreetwearNewsletterArchiver/1.0)",
        "Accept": "application/json",
    }
    encoded_data = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        encoded_data = json.dumps(data).encode("utf-8")

    if token:
        headers["Authorization"] = f"Bearer {token}"

    for attempt in range(retries):
        req = urllib.request.Request(url, data=encoded_data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                content = resp.read().decode("utf-8")
                if content:
                    return json.loads(content)
                return {}
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            if e.code == 429 and attempt < retries - 1:
                time.sleep(1.2 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {e.code} en {endpoint}: {error_body}")
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1.0)
                continue
            raise RuntimeError(f"Error de conexión en {endpoint}: {e}")


def slugify(text, max_length=50):
    """Convierte texto en un slug limpio para nombres de carpetas y archivos."""
    text = re.sub(r"[^\w\s-]", "", str(text or ""), flags=re.UNICODE).strip().lower()
    text = re.sub(r"[-\s]+", "-", text)
    return text[:max_length] or "newsletter"


def detect_brand_and_category(from_name, from_email, subject):
    """
    Detecta la marca y su categoría (Directos moto, Streetwear, Técnica).
    Devuelve (brand_slug, brand_name, category).
    """
    from_email_lower = (from_email or "").lower()
    from_name_lower = (from_name or "").lower()
    subject_lower = (subject or "").lower()

    # Extraer dominio limpio (sin 'emea.', 'mail.', etc.)
    domain = from_email_lower.split("@")[-1] if "@" in from_email_lower else ""

    # 1. Comprobar dominios directos
    for key, (canonical_name, category) in BRAND_MAP.items():
        clean_key = key.replace(" ", "").replace("-", "")
        if f".{clean_key}." in f".{domain}." or domain.startswith(f"{clean_key}.") or domain == f"{clean_key}.com":
            return slugify(canonical_name), canonical_name, category

    # 2. Búsqueda por palabra o frase en el remitente o asunto (longitud descendente para mayor precisión)
    sorted_keys = sorted(BRAND_MAP.keys(), key=len, reverse=True)
    for key in sorted_keys:
        canonical_name, category = BRAND_MAP[key]
        pattern = r"(?<![a-zA-Z0-9])" + re.escape(key) + r"(?![a-zA-Z0-9])"
        if re.search(pattern, from_name_lower) or re.search(pattern, subject_lower):
            return slugify(canonical_name), canonical_name, category

    # 3. Búsqueda por caracteres alfanuméricos comprimidos (ej: johndoe vs john doe)
    condensed_from = re.sub(r"[^a-z0-9]", "", from_name_lower)
    for key in sorted_keys:
        clean_key = re.sub(r"[^a-z0-9]", "", key)
        if clean_key and len(clean_key) >= 4 and clean_key in condensed_from:
            canonical_name, category = BRAND_MAP[key]
            return slugify(canonical_name), canonical_name, category

    # 4. Heurística si no está en el mapa
    brand_slug = "general"
    brand_name = "General"
    category = "Streetwear"

    if from_name:
        clean = re.sub(r"[^\w\s-]", "", from_name).strip()
        if clean and len(clean) > 2:
            brand_name = clean
            brand_slug = slugify(clean)
    elif domain:
        parts = domain.split(".")
        if len(parts) >= 2:
            main_part = parts[-2]
            if main_part in ("com", "es", "co", "org", "net", "io") and len(parts) >= 3:
                main_part = parts[-3]
            brand_name = main_part.capitalize()
            brand_slug = slugify(main_part)

    return brand_slug, brand_name, category


CONFIRMATION_PATTERNS = [
    r"confirm.*(subscription|email|newsletter|address|registration)",
    r"confirma.*(suscripci[oó]n|correo|email|cuenta|registro)",
    r"verify.*(email|subscription|address|account)",
    r"verifi.*(email|courriel|adresse|inscription)",
    r"bitte.*bestätigen",
    r"bestätigen sie.*(anmeldung|newsletter|e-mail)",
    r"opt-?in",
    r"activate.*(subscription|account|newsletter)",
    r"action required.*(confirm|verify)",
    r"one more step",
    r"please confirm",
    r"por favor confirma",
]


def is_confirmation_email(subject, from_name=""):
    """Comprueba si un correo es de confirmación / doble opt-in transaccional."""
    text_to_check = f"{subject or ''} {from_name or ''}".lower()
    for pat in CONFIRMATION_PATTERNS:
        if re.search(pat, text_to_check, re.IGNORECASE):
            return True
    return False


def extract_and_click_confirmation_link(html_body, text_body=""):
    """
    Busca enlaces de confirmación o activación y los visita mediante HTTP GET
    para asegurar que la suscripción queda confirmada en la marca.
    """
    urls_found = []

    # 1. Buscar enlaces <a href="..."> en HTML
    a_tags = re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', html_body or "", re.IGNORECASE | re.DOTALL)
    for href, link_text in a_tags:
        clean_text = re.sub(r'<[^>]+>', '', link_text).strip().lower()
        href_lower = href.lower()

        # Descartar enlaces irrelevantes o de baja
        if any(bad in href_lower for bad in ["unsubscribe", "opt-out", "mailto:", "javascript:", "instagram.com", "facebook.com", "twitter.com", "tiktok.com", "youtube.com", "pinterest.com"]):
            continue

        # Comprobar si el texto o el link indica confirmación
        is_confirm_text = any(word in clean_text for word in [
            "confirm", "confirma", "verify", "verificar", "bestätigen", "activate", "activar",
            "yes, subscribe", "yes, i want to subscribe", "i want to subscribe",
            "sí, suscribirme", "yes, sign me up", "click here to confirm", "suscribir"
        ])
        is_confirm_url = any(word in href_lower for word in [
            "confirm", "verification", "optin", "opt=", "double_opt_in", "/r/ldb/",
            "/subscriptions/subscribed", "token=", "activate"
        ])

        if is_confirm_text or is_confirm_url:
            urls_found.append(href)

    # 2. Si no se encontró en <a>, buscar URLs directas en texto plano
    if not urls_found and text_body:
        raw_urls = re.findall(r'https?://[^\s<>"\']+', text_body)
        for u in raw_urls:
            u_lower = u.lower()
            if any(word in u_lower for word in ["confirm", "verify", "optin", "opt=", "/subscriptions/subscribed", "activate", "token="]):
                if not any(bad in u_lower for bad in ["unsubscribe", "privacy", "terms"]):
                    urls_found.append(u)

    # Visitar los enlaces de confirmación encontrados
    visited = set()
    clicked = False
    for u in urls_found:
        u_clean = u.replace("&amp;", "&").strip()
        if u_clean in visited:
            continue
        visited.add(u_clean)
        try:
            req = urllib.request.Request(
                u_clean,
                headers={
                    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
                }
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                print(f"      [✓] Suscripción confirmada automáticamente: {resp.geturl()} (HTTP {resp.status})")
                clicked = True
                break
        except Exception as e:
            print(f"      [i] Enlace de confirmación visitado ({u_clean[:60]}...): {e}")

    return clicked


class _HTMLTextExtractor(HTMLParser):
    """Extrae texto visible legible desde el HTML de una newsletter."""

    def __init__(self):
        super().__init__()
        self._skip_depth = 0
        self._chunks = []

    def handle_starttag(self, tag, attrs):
        tag_l = tag.lower()
        if tag_l in ("script", "style", "head", "title", "noscript", "svg"):
            self._skip_depth += 1
        elif tag_l in ("p", "div", "br", "tr", "li", "h1", "h2", "h3", "h4", "td"):
            self._chunks.append(" ")

    def handle_endtag(self, tag):
        tag_l = tag.lower()
        if tag_l in ("script", "style", "head", "title", "noscript", "svg") and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data):
        if self._skip_depth == 0 and data:
            self._chunks.append(data)

    def get_text(self):
        raw = html_lib.unescape("".join(self._chunks))
        # Eliminar caracteres invisibles usados en preheaders de email marketing
        raw = re.sub(r"[\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\xad\u034f\u180e\u2800]+", " ", raw)
        # Colapsar espacios y saltos de línea
        return re.sub(r"\s+", " ", raw).strip()


def extract_clean_text(html_body, fallback_text=""):
    """Convierte HTML de email en texto limpio para preview y búsqueda full-text."""
    text = ""
    if html_body:
        try:
            parser = _HTMLTextExtractor()
            parser.feed(html_body)
            parser.close()
            text = parser.get_text()
        except Exception:
            text = re.sub(r"<[^>]+>", " ", html_body)
            text = re.sub(r"\s+", " ", html_lib.unescape(text)).strip()
    if not text and fallback_text:
        text = re.sub(r"\s+", " ", fallback_text).strip()
    return text


def detect_campaign_type(subject, clean_text=""):
    """
    Clasifica la intención de la campaña:
    - 'Welcome'
    - 'Recordatorio'
    - 'Early Access / Hype'
    - 'Promo / Black Friday'
    - 'Drop / Producto'
    - 'Editorial / Marca'
    """
    subj = (subject or "").lower()
    lead = (clean_text or "")[:300].lower()

    # 1. Recordatorios / Carrito / Reactivación
    reminder_patterns = [
        r"still deciding",
        r"a[uú]n pensando",
        r"left something",
        r"use your \d+%",
        r"your \d+% is inside",
        r"est[aá] esperando",
        r"last one\s*[—-]",
        r"tu .* gratis est[aá]",
    ]
    if any(re.search(p, subj) for p in reminder_patterns):
        return "Recordatorio"

    # 2. Welcome / Onboarding
    welcome_patterns = [
        r"\bwelcome\b",
        r"bienvenid",
        r"anmeldung erfolgreich",
        r"get the emails you truly want",
        r"a guide to patagonia",
        r"we make quality gear for lifetimes",
        r"inspired by silent sports",
    ]
    if any(re.search(p, subj) for p in welcome_patterns) or (
        "thanks for signing up" in lead or "welcome to " in lead[:120]
    ):
        return "Welcome"

    # 3. Early Access / Hype / Cuenta atrás
    hype_patterns = [
        r"early access",
        r"password inside",
        r"contrase[nñ]a",
        r"be first in",
        r"almost on the list",
        r"\b24\s*h\b",
        r"\b48\s*h\b",
        r"24 hours",
        r"48 hours",
        r"24 horas",
        r"cuenta atr[aá]s",
        r"en unas horas",
        r"drop soon",
        r"drop date change",
        r"est[aá]n cerca",
        r"llevamos tiempo preparando",
        r"todo preparado para las",
        r"que no te pille fuera",
        r"oportunidad a la vista",
    ]
    if any(re.search(p, subj) for p in hype_patterns):
        return "Early Access / Hype"

    # 4. Promo / Black Friday / Rebajas / Sorteos
    promo_patterns = [
        r"black friday",
        r"cyber monday",
        r"archive sales",
        r"\bsale\b",
        r"\bpromo\b",
        r"\d+%\s*off",
        r"descuento",
        r"last hours",
        r"last chance",
        r"ends soon",
        r"we pay you",
        r"we give you a",
        r"win your",
        r"gift guide",
        r"[uú]ltima llamada",
        r"by price",
        r"free .* waiting",
    ]
    if any(re.search(p, subj) for p in promo_patterns):
        return "Promo / Black Friday"

    # 5. Drop / Lanzamiento / Producto
    drop_patterns = [
        r"\bdrop\b",
        r"live now",
        r"\bnew in\b",
        r"fall winter",
        r"\bfw\d+",
        r"\bss\d+",
        r"\baw\d+",
        r"best sellers",
        r"best of the season",
        r"new for fall",
        r"new colors",
        r"new pieces",
        r"most special items",
        r"best pants",
        r"sneakers",
        r"duffle bag",
        r"freeride kit",
        r"casual jackets",
        r"hoodie season",
        r"online only collection",
        r"our picks",
        r"your favs",
        r"abierto a tod",
        r"ya est[aá] aqu[ií]",
        r"insulation",
        r"ready for anything",
    ]
    if any(re.search(p, subj) for p in drop_patterns):
        return "Drop / Producto"

    # 6. Editorial / Storytelling / Comunidad
    return "Editorial / Marca"


def get_token(email_addr, password):
    """Autentica y devuelve el JWT Token."""
    res = api_request("/token", method="POST", data={"address": email_addr, "password": password})
    token = res.get("token")
    if not token:
        raise RuntimeError("No se recibió token de autenticación de Mail.tm.")
    return token


def fetch_all_messages(token, max_pages=10):
    """Descarga todas las páginas disponibles de Mail.tm (evita perder emails si hay >30)."""
    all_messages = []
    for page in range(1, max_pages + 1):
        res = api_request(f"/messages?page={page}", token=token)
        if isinstance(res, list):
            batch = res
            has_next = False
        elif isinstance(res, dict):
            batch = res.get("hydra:member", res.get("data", []))
            hydra_view = res.get("hydra:view") or {}
            has_next = bool(hydra_view.get("hydra:next"))
        else:
            batch = []
            has_next = False

        if not batch:
            break
        all_messages.extend(batch)
        if not has_next and len(batch) < 30:
            break
    return all_messages


def extract_design_and_cro_metrics(html_body, subject, clean_text):
    """
    Extrae métricas de diseño y conversión de una newsletter:
    - word_count, img_count, has_gif, cta_count, ctas (principales)
    - layout_style ('Visual / Lookbook', 'Híbrido', 'Editorial / Texto')
    - triggers (Descuento / Código, Urgencia / Escasez, VIP / Exclusividad, Prueba Social)
    """
    raw = html_body or ""
    imgs = re.findall(r'<img[^>]+src=["\']([^"\']+)["\']', raw, re.IGNORECASE)
    tracking_tokens = ("open?", "/trk", "track", "pixel", "beacon", "wf/open", "list-manage.com/track")
    real_imgs = [i for i in imgs if not any(t in i.lower() for t in tracking_tokens)]
    has_gif = any(".gif" in i.lower() for i in real_imgs)

    links = re.findall(r'<a\s+[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', raw, re.IGNORECASE | re.DOTALL)
    ignored_href = (
        "unsubscribe", "manage_preferences", "preferences", "instagram.com", "tiktok.com",
        "facebook.com", "youtube.com", "twitter.com", "x.com/", "pinterest.com",
        "mailto:", "tel:", "privacy", "terms", "view-in-browser", "webversion"
    )
    cta_verbs = (
        "shop", "buy", "compr", "ver ", "view ", "discover", "descubr", "early", "access",
        "acced", "get ", "claim", "join", "únete", "unete", "want", "check", "explore",
        "learn", "read", "watch", "enter", "entrar", "mira", "aquí", "aqui", "now", "ahora",
        "wishlist", "regalo", "gift", "code", "password", "update"
    )
    ignored_cta_texts = ("view in browser", "ver en navegador", "ver en el navegador", "unsubscribe", "privacy policy")

    ctas = []
    seen_cta = set()
    total_action_links = 0
    for href, inner in links:
        hl = href.lower()
        if any(b in hl for b in ignored_href):
            continue
        total_action_links += 1
        txt = re.sub(r"<[^>]+>", " ", inner)
        txt = html_lib.unescape(re.sub(r"\s+", " ", txt)).strip()
        if not txt:
            alt_m = re.search(r'alt=["\']([^"\']+)["\']', inner, re.IGNORECASE)
            if alt_m:
                alt_txt = html_lib.unescape(alt_m.group(1)).strip()
                if not alt_txt.lower().startswith("image of "):
                    txt = alt_txt
        txt_l = txt.lower()
        if txt and 2 <= len(txt) <= 36 and txt_l not in ignored_cta_texts:
            if any(v in txt_l for v in cta_verbs):
                norm = txt.upper()
                if norm not in seen_cta:
                    seen_cta.add(norm)
                    ctas.append(txt)

    word_count = len((clean_text or "").split())
    img_count = len(real_imgs)

    if word_count >= 160 and img_count <= 8:
        layout_style = "Editorial / Texto"
    elif word_count <= 95 and img_count >= 6:
        layout_style = "Visual / Lookbook"
    else:
        layout_style = "Híbrido (Copy + Visual)"

    text_all = f"{subject or ''} {clean_text or ''}".lower()
    triggers = []
    if re.search(r"(\d+\s*%\s*off|\d+%\s*descuento|\bgratis\b|\bfree shipping\b|code:|c[oó]digo:|regalo|gift card)", text_all):
        triggers.append("Descuento / Incentivo")
    if re.search(r"(last hours|last chance|ends soon|\b24h\b|\b48h\b|\b72h\b|24 horas|48 horas|sold out|solo quedan|midnight|limited|cuenta atr[aá]s|today only)", text_all):
        triggers.append("Urgencia / Escasez")
    if re.search(r"(early access|password|contrase[nñ]a|\bvip\b|\bmember\b|exclusiv)", text_all):
        triggers.append("VIP / Exclusividad")
    if re.search(r"(best seller|most special|our picks|your favs|forbes|arrasando|sold out)", text_all):
        triggers.append("Prueba Social")

    return {
        "word_count": word_count,
        "img_count": img_count,
        "has_gif": has_gif,
        "cta_count": len(ctas) if ctas else total_action_links,
        "ctas": ctas[:4],
        "layout_style": layout_style,
        "triggers": triggers,
    }


def enrich_item_metadata(item, html_body="", text_body=""):
    """Normaliza marca, categoría, tipo de campaña, métricas CRO y texto buscable."""
    b_slug, b_name, cat = detect_brand_and_category(
        item.get("from_name", ""), item.get("from_email", ""), item.get("subject", "")
    )
    item["brand"] = b_slug
    item["brand_name"] = b_name
    item["category"] = cat

    if not html_body and item.get("html_path"):
        html_file = ARCHIVE_DIR / item["html_path"]
        if html_file.exists():
            try:
                html_body = html_file.read_text(encoding="utf-8", errors="replace")
            except Exception:
                html_body = ""

    clean_text = extract_clean_text(html_body, text_body)
    item["campaign_type"] = detect_campaign_type(item.get("subject", ""), clean_text)
    if clean_text:
        item["text_preview"] = clean_text[:220]
        item["search_text"] = clean_text[:3500].lower()
    else:
        item.setdefault("text_preview", "")
        item.setdefault("search_text", "")

    item.update(extract_design_and_cro_metrics(html_body, item.get("subject", ""), clean_text))
    return item


def fetch_all(reindex_only=False):
    print("=" * 60)
    print("  Streetwear & Moto Newsletter Archiver")
    print("=" * 60)

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

    processed_ids = set()
    if PROCESSED_FILE.exists():
        try:
            with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
                processed_ids = set(json.load(f))
        except Exception:
            processed_ids = set()

    index_data = []
    if INDEX_FILE.exists():
        try:
            with open(INDEX_FILE, "r", encoding="utf-8") as f:
                index_data = json.load(f)
        except Exception:
            index_data = []

    new_count = 0
    if not reindex_only:
        env = load_env()
        email_addr = env.get("MAILTM_EMAIL") or os.environ.get("MAILTM_EMAIL")
        password = env.get("MAILTM_PASSWORD") or os.environ.get("MAILTM_PASSWORD")

        if not email_addr or not password:
            print("[!] Faltan credenciales en .env o variables de entorno (MAILTM_EMAIL, MAILTM_PASSWORD)")
            return

        try:
            token = get_token(email_addr, password)
        except Exception as e:
            print(f"[!] Error de autenticación: {e}")
            return

        print(f"[*] Conectado como: {email_addr}")
        print("[*] Comprobando bandeja de entrada (con paginación)...")
        messages = fetch_all_messages(token)
        print(f"[*] Mensajes encontrados en bandeja: {len(messages)}")

        for item in messages:
            msg_id = item.get("id")
            if not msg_id or msg_id in processed_ids:
                continue

            try:
                time.sleep(0.4)
                detail = api_request(f"/messages/{msg_id}", token=token)
            except Exception as e:
                print(f"[!] Error al descargar mensaje {msg_id}: {e}")
                continue

            from_obj = detail.get("from", {}) or {}
            from_name = from_obj.get("name", "") or ""
            from_email = from_obj.get("address", "") or ""
            subject = detail.get("subject", "(Sin Asunto)") or "(Sin Asunto)"
            created_at_raw = detail.get("createdAt", "")

            try:
                dt = datetime.fromisoformat(created_at_raw.replace("Z", "+00:00"))
                date_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                date_prefix = dt.strftime("%Y-%m-%d")
            except Exception:
                date_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                date_prefix = datetime.now().strftime("%Y-%m-%d")

            # Extraer HTML
            html_raw = detail.get("html")
            html_body = ""
            if isinstance(html_raw, list):
                html_body = "".join(html_raw)
            elif isinstance(html_raw, str):
                html_body = html_raw

            text_body = detail.get("text", "")
            if not html_body:
                html_body = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{subject}</title>
<style>body{{font-family:sans-serif;padding:20px;white-space:pre-wrap;}}</style>
</head><body>{text_body}</body></html>"""

            brand_slug, brand_name, category = detect_brand_and_category(from_name, from_email, subject)

            # Detectar si es un correo transaccional de confirmación / doble opt-in
            if is_confirmation_email(subject, from_name):
                print(f"  [⚡] Correo de confirmación detectado ({brand_name}): '{subject}'")
                print("      Haciendo clic automático en el enlace de confirmación para activar la suscripción...")
                extract_and_click_confirmation_link(html_body, text_body)
                processed_ids.add(msg_id)
                print("      [✓] Suscripción activada y correo excluido del Swipe File (no es newsletter de producto).")
                continue

            subj_slug = slugify(subject, max_length=40)
            folder_name = f"{date_prefix}_{subj_slug}"
            target_dir = ARCHIVE_DIR / brand_slug / folder_name

            # Evitar colisiones si llegan dos correos el mismo día con el mismo asunto
            if target_dir.exists() and (target_dir / "meta.json").exists():
                try:
                    existing_meta = json.loads((target_dir / "meta.json").read_text(encoding="utf-8"))
                    if existing_meta.get("id") != msg_id:
                        folder_name = f"{folder_name}_{msg_id[-5:]}"
                        target_dir = ARCHIVE_DIR / brand_slug / folder_name
                except Exception:
                    folder_name = f"{folder_name}_{msg_id[-5:]}"
                    target_dir = ARCHIVE_DIR / brand_slug / folder_name

            target_dir.mkdir(parents=True, exist_ok=True)

            html_file = target_dir / "email.html"
            with open(html_file, "w", encoding="utf-8") as f:
                f.write(html_body)

            meta = {
                "id": msg_id,
                "brand": brand_slug,
                "brand_name": brand_name,
                "category": category,
                "subject": subject,
                "from_name": from_name,
                "from_email": from_email,
                "to": email_addr,
                "date": date_str,
                "folder": str(target_dir.relative_to(ARCHIVE_DIR)),
                "html_path": str(html_file.relative_to(ARCHIVE_DIR)),
            }
            enrich_item_metadata(meta, html_body=html_body, text_body=text_body)

            with open(target_dir / "meta.json", "w", encoding="utf-8") as f:
                json.dump(meta, f, indent=2, ensure_ascii=False)

            index_data.append(meta)
            processed_ids.add(msg_id)
            new_count += 1
            print(f"  [+] [{category} | {brand_name} | {meta['campaign_type']}] {subject} ({date_prefix})")

    # Limpieza proactiva: eliminar confirmaciones residuales y enriquecer índice existente
    cleaned_index = []
    seen_ids = set()
    for item in index_data:
        item_id = item.get("id")
        if item_id and item_id in seen_ids:
            continue
        if is_confirmation_email(item.get("subject", ""), item.get("from_name", "")):
            folder = ARCHIVE_DIR / item.get("folder", "")
            if folder.exists():
                shutil.rmtree(folder, ignore_errors=True)
            print(f"  [-] Eliminado correo de confirmación residual: {item.get('subject')}")
        else:
            if reindex_only or "campaign_type" not in item or "search_text" not in item or "triggers" not in item:
                enrich_item_metadata(item)
            else:
                b_slug, b_name, cat = detect_brand_and_category(
                    item.get("from_name", ""), item.get("from_email", ""), item.get("subject", "")
                )
                item["brand"] = b_slug
                item["brand_name"] = b_name
                item["category"] = cat
            if item_id:
                seen_ids.add(item_id)
            cleaned_index.append(item)
    index_data = cleaned_index

    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        json.dump(list(processed_ids), f, indent=2)

    index_data.sort(key=lambda x: x.get("date", ""), reverse=True)
    with open(INDEX_FILE, "w", encoding="utf-8") as f:
        json.dump(index_data, f, indent=2, ensure_ascii=False)

    print("=" * 60)
    if reindex_only:
        print(f"[✓] Reindexado completado: {len(index_data)} newsletters actualizadas.")
    else:
        print(f"[✓] Finalizado: {new_count} nuevas newsletters guardadas.")
        print(f"[*] Repositorio total: {len(index_data)} newsletters.")
    print("=" * 60)


if __name__ == "__main__":
    fetch_all(reindex_only="--reindex" in sys.argv)
