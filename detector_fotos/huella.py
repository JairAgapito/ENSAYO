"""Huella perceptual de una imagen.

Dos fotos con la misma huella (o casi) son la misma imagen aunque una esté
redimensionada, recomprimida o convertida a otro formato, que es lo que hacen
Instagram, TikTok y casi cualquier nube al subir una foto.

Se calculan dos huellas de 64 bits:
  * pHash: basada en la transformada del coseno (DCT); resiste compresión y cambios de tamaño.
  * dHash: basada en diferencias entre píxeles vecinos; complementa a la anterior.

Solo compara copias de una misma foto. No reconoce caras ni personas.
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Union

import numpy as np
from PIL import Image, ImageOps

FuenteImagen = Union[str, Path, bytes, Image.Image]

# Distancias de Hamming (sobre 64 bits) usadas para decidir.
UMBRAL_MISMA = 8        # copia de la misma foto (redimensionada, recomprimida)
UMBRAL_PROBABLE = 14    # probablemente la misma, con recorte leve, filtro o marca


def abrir_imagen(fuente: FuenteImagen) -> Image.Image:
    """Abre una imagen desde ruta, bytes o PIL y corrige la rotación EXIF."""
    if isinstance(fuente, Image.Image):
        img = fuente
    elif isinstance(fuente, (bytes, bytearray)):
        img = Image.open(io.BytesIO(fuente))
    else:
        img = Image.open(Path(fuente))
    img.load()
    img = ImageOps.exif_transpose(img)
    if img.mode not in ("RGB", "L"):
        # Las transparencias se aplanan sobre blanco, como al publicar.
        fondo = Image.new("RGB", img.size, (255, 255, 255))
        rgba = img.convert("RGBA")
        fondo.paste(rgba, mask=rgba.split()[-1])
        img = fondo
    return img


def _matriz_dct(n: int) -> np.ndarray:
    k = np.arange(n).reshape(-1, 1)
    i = np.arange(n).reshape(1, -1)
    m = np.cos(np.pi * (2 * i + 1) * k / (2 * n))
    m[0, :] *= 1 / np.sqrt(2)
    return m * np.sqrt(2 / n)


_DCT32 = _matriz_dct(32)


def _bits_a_entero(bits: np.ndarray) -> int:
    valor = 0
    for b in bits.flatten():
        valor = (valor << 1) | int(bool(b))
    return valor


def phash(fuente: FuenteImagen) -> int:
    img = abrir_imagen(fuente).convert("L").resize((32, 32), Image.Resampling.LANCZOS)
    pix = np.asarray(img, dtype=np.float64)
    dct = _DCT32 @ pix @ _DCT32.T
    bajas = dct[:8, :8]
    mediana = np.median(bajas.flatten()[1:])  # sin el componente continuo
    return _bits_a_entero(bajas > mediana)


def dhash(fuente: FuenteImagen) -> int:
    img = abrir_imagen(fuente).convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    pix = np.asarray(img, dtype=np.int16)
    return _bits_a_entero(pix[:, 1:] > pix[:, :-1])


def distancia(a: int, b: int) -> int:
    """Número de bits distintos entre dos huellas (0 = idénticas, 64 = opuestas)."""
    return bin(a ^ b).count("1")


@dataclass
class Huella:
    phash: int
    dhash: int

    @classmethod
    def de(cls, fuente: FuenteImagen) -> "Huella":
        img = abrir_imagen(fuente)
        return cls(phash=phash(img), dhash=dhash(img))

    def como_texto(self) -> dict:
        return {"phash": f"{self.phash:016x}", "dhash": f"{self.dhash:016x}"}


@dataclass
class Comparacion:
    distancia_phash: int
    distancia_dhash: int

    @property
    def veredicto(self) -> str:
        if self.distancia_phash <= UMBRAL_MISMA and self.distancia_dhash <= UMBRAL_PROBABLE:
            return "misma"
        if self.distancia_phash <= UMBRAL_PROBABLE:
            return "probable"
        return "distinta"

    @property
    def descripcion(self) -> str:
        return {
            "misma": "Es la misma foto (copia, quizá redimensionada o recomprimida).",
            "probable": "Probablemente es la misma foto, con algún recorte, filtro o edición.",
            "distinta": "No parece la misma foto.",
        }[self.veredicto]

    def como_dict(self) -> dict:
        return {
            "distancia_phash": self.distancia_phash,
            "distancia_dhash": self.distancia_dhash,
            "veredicto": self.veredicto,
            "descripcion": self.descripcion,
        }


def comparar(a: Union[FuenteImagen, Huella], b: Union[FuenteImagen, Huella]) -> Comparacion:
    ha = a if isinstance(a, Huella) else Huella.de(a)
    hb = b if isinstance(b, Huella) else Huella.de(b)
    return Comparacion(distancia(ha.phash, hb.phash), distancia(ha.dhash, hb.dhash))
