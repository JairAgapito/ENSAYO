# Resumen: recuperación de la memoria SD (cámara Sony)

## Situación inicial

- Tarjeta SD de **128 GB** de una cámara **Sony**, formateada desde la cámara el **21 de octubre de 2026**.
- Del **22 al 24 de octubre** se grabaron videos nuevos en esa misma tarjeta.
- Objetivo: recuperar fotos y videos, sobre todo lo grabado el **20 de octubre**.
- Equipo: MacBook Pro, disco externo **JAIR** (4 TB, lento) y disco **XX KINGS** (rápido).

## Resultado final

| | Cantidad |
|---|---|
| Índices de video encontrados en la tarjeta | 741 |
| **Videos completos** | **534** |
| Videos con algún salto (se ven, con cortes) | 179 |
| No encontrados (sobrescritos) | 28 |
| **Total recuperado** | **713 de 741** |

Videos recuperados por fecha de grabación:

| Fecha | Videos |
|---|---|
| 2026-05-26 | 7 |
| 2026-09-20 | 54 |
| 2026-09-21 | 65 |
| 2026-10-07 | 44 |
| 2026-10-08 | 71 |
| 2026-10-09 | 4 |
| 2026-10-19 | 20 |
| 2026-10-22 | 205 |
| 2026-10-23 | 207 |
| 2026-10-24 | 36 |

Dónde están: **XX KINGS → RECUPERADOS → videos_reparados** (los que tienen saltos están en la subcarpeta `con_fallos`). Cada video lleva en el nombre la fecha y hora en que se grabó, por ejemplo `Sony_2026-10-22_13-05-41.MP4`.

### Lo del 20 de octubre

**No se pudo recuperar.** En la tarjeta no queda ningún índice del 20 ni del 21: las fechas pasan directamente del 19 (22:00) al 22 (13:00). Después del formateo del día 21, la cámara grabó los 448 videos del 22 al 24 **encima** de lo que había, y eso tapó lo del día 20. Lo sobrescrito ya no existe en la tarjeta: ningún programa ni laboratorio puede recuperarlo.

Quedan unos 29 trozos de video sin índice, de fecha desconocida. Se podría intentar armarlos usando un clip bueno como modelo, aunque lo más probable es que sean restos de otros días y salgan incompletos.

## Cómo se hizo, paso a paso

1. **Copia de la tarjeta.** Se hizo una copia completa de los 128 GB (`tarjeta.img`), leyendo la tarjeta sin escribir nada en ella. Primero se guardó en JAIR y después se pasó a XX KINGS, que es más rápido.
2. **Búsqueda por firma.** Se buscaron archivos por su contenido. Salieron 411 videos MP4, pero **ninguno se podía abrir**.
3. **Diagnóstico.** Comparando con un clip bueno de la misma cámara (`JSNOW20261019_0139.MP4`), se vio que a los videos recuperados les faltaba el **índice (moov)**, que es lo que le dice al reproductor dónde está cada fotograma.
4. **Índices encontrados.** Se localizaron los 741 índices en la tarjeta. Al estudiarlos, se descubrió cómo guarda la cámara cada video:
   - justo después del inicio de cada video hay **256 KB de otros datos**,
   - el índice va al final de los datos del video,
   - en algunos videos la cámara intercaló **más trozos ajenos en medio** (probablemente del archivo proxy).
5. **Reparación.** Un programa siguió cada video **fotograma por fotograma**. Cuando encontraba un salto, buscaba dónde continuaba, volvía a unir los trozos con su índice y guardaba el video listo para reproducir.

## Programas creados

Están en el repositorio de GitHub **JairAgapito/ENSAYO**, rama `claude/sd-card-data-recovery-w3fd4w`, carpeta `recuperacion_sd`:

| Archivo | Para qué sirve |
|---|---|
| `recuperar_mac.command` | Asistente para Mac: elige la tarjeta, la copia y busca fotos y videos |
| `recuperar_sd.py` | Copia la tarjeta (`imagen`) y busca archivos por su contenido (`recuperar`): JPG, ARW, HEIF, MP4, MTS, etc. |
| `reparar_videos_sony.py` | Repara videos Sony sin índice y une sus trozos |
| `diagnostico_videos.py` | Muestra dónde está realmente cada video en la tarjeta |
| `pruebas/` | Pruebas automáticas con tarjetas simuladas |

### Comandos principales

Descargar la última versión y reparar videos:

```bash
cd ~/Downloads && rm -rf ENSAYO-claude-sd-card-data-recovery-w3fd4w && curl -L -o rec.zip https://github.com/JairAgapito/ENSAYO/archive/refs/heads/claude/sd-card-data-recovery-w3fd4w.zip && unzip -oq rec.zip && cd ENSAYO-claude-sd-card-data-recovery-w3fd4w/recuperacion_sd && python3 reparar_videos_sony.py "/Volumes/XX KINGS/RECUPERADOS/tarjeta.img" "/Volumes/XX KINGS/RECUPERADOS/videos_reparados"
```

Contar videos recuperados por fecha:

```bash
find "/Volumes/XX KINGS/RECUPERADOS/videos_reparados" -name "Sony_*" | sed -E 's/.*Sony_([0-9-]{10}).*/\1/' | sort | uniq -c
```

## Datos técnicos útiles

- La tarjeta del Mac aparece como **disk10** (lector SD integrado, "internal").
- El disco JAIR copia a unos 21 MB/s. En XX KINGS el análisis va a unos 950 MB/s.
- Las cámaras Sony guardan la hora de cada video en horario internacional (UTC), 5 horas por delante de Perú.
- Lo que hay en `videos/mp4` (los 411 de la primera búsqueda) **no sirve**, porque no tienen índice. Se puede borrar para liberar espacio. Los buenos están en `videos_reparados`.
- Cuando hayas revisado los videos, también puedes borrar `tarjeta.img` (122 GB). Pero si piensas intentar algo más, guárdala hasta entonces.

## Consejos para el futuro

1. Si borras o formateas por error, **no vuelvas a grabar en esa tarjeta** hasta recuperar lo que necesitas.
2. Antes de formatear, **copia todo** al Mac o a un disco y comprueba que los archivos se abren.
3. Lleva una **tarjeta de repuesto** para seguir grabando mientras recuperas la otra.
4. Cuando metas la tarjeta en el Mac para recuperar algo, pon el **seguro en LOCK**.
