"""Clasifica una URL según la plataforma donde está alojada la imagen o la página."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlparse

# categoría -> {nombre visible: [dominios]}
PLATAFORMAS: dict[str, dict[str, list[str]]] = {
    "instagram": {
        "Instagram": ["instagram.com", "instagr.am", "cdninstagram.com"],
    },
    "tiktok": {
        "TikTok": ["tiktok.com", "tiktokcdn.com", "tiktokcdn-us.com", "tiktokcdn-eu.com",
                   "tiktokv.com", "tiktokv.us", "byteoversea.com", "ibytedtos.com", "musical.ly"],
    },
    "facebook": {
        "Facebook": ["facebook.com", "fb.com", "fb.watch", "fbcdn.net", "fbsbx.com"],
    },
    "otra_red_social": {
        "Threads": ["threads.net", "threads.com"],
        "X / Twitter": ["twitter.com", "x.com", "twimg.com", "t.co"],
        "Pinterest": ["pinterest.com", "pinimg.com", "pin.it"],
        "Reddit": ["reddit.com", "redd.it", "redditmedia.com"],
        "YouTube": ["youtube.com", "youtu.be", "ytimg.com"],
        "Snapchat": ["snapchat.com"],
        "LinkedIn": ["linkedin.com", "licdn.com"],
        "Tumblr": ["tumblr.com"],
        "VK": ["vk.com", "userapi.com"],
        "Telegram": ["t.me", "telegram.org"],
        "Kwai": ["kwai.com"],
    },
    "nube": {
        "Google Drive": ["drive.google.com", "docs.google.com", "drive.usercontent.google.com"],
        "Google Fotos": ["photos.google.com", "photos.app.goo.gl"],
        "Servidores de Google (Fotos, Drive o Blogger)": ["googleusercontent.com", "ggpht.com",
                                                         "blogger.googleusercontent.com"],
        "Dropbox": ["dropbox.com", "dropboxusercontent.com", "db.tt"],
        "OneDrive / SharePoint": ["onedrive.live.com", "1drv.ms", "sharepoint.com", "onedrive.com"],
        "iCloud": ["icloud.com", "icloud-content.com"],
        "MEGA": ["mega.nz", "mega.io", "mega.co.nz"],
        "Box": ["box.com", "boxcloud.com"],
        "MediaFire": ["mediafire.com"],
        "WeTransfer": ["wetransfer.com", "we.tl"],
        "Imgur": ["imgur.com"],
        "Flickr": ["flickr.com", "staticflickr.com", "flic.kr"],
        "ImgBB": ["ibb.co", "imgbb.com"],
        "Postimages": ["postimg.cc", "postimages.org"],
        "Amazon S3": ["amazonaws.com"],
        "Cloudinary": ["cloudinary.com"],
        "Catbox": ["catbox.moe"],
    },
}

NOMBRES_CATEGORIA = {
    "instagram": "Instagram",
    "tiktok": "TikTok",
    "facebook": "Facebook",
    "otra_red_social": "Otras redes sociales",
    "nube": "Nubes y alojamiento de imágenes",
    "web": "Otras páginas web",
}

ORDEN_CATEGORIAS = ["instagram", "tiktok", "facebook", "otra_red_social", "nube", "web"]

# Rutas de Instagram que no son nombres de usuario.
_RUTAS_IG_RESERVADAS = {"p", "reel", "reels", "tv", "stories", "explore", "accounts", "direct", "s"}


@dataclass
class Clasificacion:
    categoria: str          # clave de PLATAFORMAS o "web"
    plataforma: str         # nombre visible, p. ej. "Instagram" o el dominio
    dominio: str
    cuenta: Optional[str] = None       # @usuario si la URL lo muestra
    publicacion: Optional[str] = None  # tipo e id de la publicación si la URL lo muestra


def dominio_de(url: str) -> str:
    host = (urlparse(url if "://" in url else "https://" + url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def _coincide(host: str, dominio: str) -> bool:
    return host == dominio or host.endswith("." + dominio)


def _detalles_instagram(url: str) -> tuple[Optional[str], Optional[str]]:
    partes = [p for p in urlparse(url).path.split("/") if p]
    if not partes:
        return None, None
    if partes[0] in ("p", "reel", "reels", "tv") and len(partes) > 1:
        tipo = {"p": "publicación", "tv": "video"}.get(partes[0], "reel")
        return None, f"{tipo} {partes[1]}"
    if partes[0] == "stories" and len(partes) > 1:
        return "@" + partes[1], "historia"
    if len(partes) >= 3 and partes[1] in ("p", "reel"):
        # instagram.com/usuario/p/CODIGO/
        tipo = "publicación" if partes[1] == "p" else "reel"
        return "@" + partes[0], f"{tipo} {partes[2]}"
    if partes[0] not in _RUTAS_IG_RESERVADAS and re.fullmatch(r"[A-Za-z0-9._]{1,30}", partes[0]):
        return "@" + partes[0], None
    return None, None


def _detalles_tiktok(url: str) -> tuple[Optional[str], Optional[str]]:
    m = re.search(r"/(@[A-Za-z0-9._-]+)(?:/(video|photo)/(\d+))?", urlparse(url).path)
    if not m:
        return None, None
    cuenta, tipo, ident = m.groups()
    publicacion = None
    if tipo:
        publicacion = f"{'video' if tipo == 'video' else 'publicación de fotos'} {ident}"
    return cuenta, publicacion


def clasificar(url: str) -> Clasificacion:
    host = dominio_de(url)
    for categoria, plataformas in PLATAFORMAS.items():
        for nombre, dominios in plataformas.items():
            if any(_coincide(host, d) for d in dominios):
                cuenta = publicacion = None
                if categoria == "instagram" and not host.endswith("cdninstagram.com"):
                    cuenta, publicacion = _detalles_instagram(url)
                elif categoria == "tiktok" and _coincide(host, "tiktok.com"):
                    cuenta, publicacion = _detalles_tiktok(url)
                return Clasificacion(categoria, nombre, host, cuenta, publicacion)
    return Clasificacion("web", host or url, host)
