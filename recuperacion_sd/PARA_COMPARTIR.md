# Guía para recuperar una memoria SD con Claude

Estas herramientas sirvieron para recuperar **713 videos** de una tarjeta SD de cámara Sony que se había formateado. Aquí está todo lo necesario para que otra persona las use con su propio Claude.

Enlace a la carpeta con todo:
**https://github.com/JairAgapito/ENSAYO/tree/claude/sd-card-data-recovery-w3fd4w/recuperacion_sd**

---

## 1. Antes de nada (muy importante)

- **No uses la tarjeta.** No grabes, no tomes fotos y no la formatees. Cada cosa nueva que se graba puede tapar para siempre lo que quieres recuperar.
- Si el computador pregunta si quieres formatear o inicializar el disco, elige **Cancelar** o **Ignorar**.
- Si la tarjeta tiene seguro (la pestañita del costado), ponlo en **LOCK** antes de meterla al computador.
- Necesitas un disco con espacio libre de **unas 2 veces el tamaño de la tarjeta**.

## 2. Qué Claude usar

Lo más cómodo es la **app de Claude para Mac o Windows** (claude.ai/download), en la sección **Code**. Ahí Claude puede ejecutar los comandos directamente en tu computador, y tú solo apruebas cada paso.

También sirve el chat normal de claude.ai: Claude te da los comandos y tú los pegas en la Terminal, y le mandas fotos de la pantalla.

## 3. Mensaje para pegar en Claude

Copia y pega esto tal cual en una conversación nueva con Claude:

```
Necesito recuperar archivos borrados de una memoria SD (se borraron o se formateó).
Ya existen herramientas hechas para esto en este repositorio público:
https://github.com/JairAgapito/ENSAYO/tree/claude/sd-card-data-recovery-w3fd4w/recuperacion_sd

Lee primero RESUMEN_SESION.md (cuenta cómo se usaron con éxito y qué se aprendió),
README.md y los programas recuperar_sd.py y reparar_videos_sony.py.

Mi caso:
- Cámara o dispositivo: [marca y modelo]
- Computador: [Mac o Windows]
- Tamaño de la tarjeta: [por ejemplo 64 GB]
- Qué pasó: [borré archivos / la formateé desde la cámara / dejó de leer]
- ¿Grabé algo después de que se borró? [sí / no]
- Qué quiero recuperar: [fotos, videos o ambos; de qué fechas]

Guíame paso a paso, en español y sin términos técnicos: primero hacer una copia
completa de la tarjeta (sin escribir en ella) y después recuperar desde esa copia.
```

Completa lo que va entre corchetes antes de enviarlo.

## 3b. Si es un drone DJI

DJI graba videos **MP4/MOV** (H.264 o H.265), fotos **JPG** y fotos RAW **DNG**. Además, junto a cada video crea una copia pequeña (**.LRF**) para verla en el celular, y un archivo de datos de vuelo (**.SRT**).

Para la búsqueda, indica estos tipos (por defecto el programa busca formatos Sony):

```
python3 recuperar_sd.py recuperar tarjeta.img --salida recuperados --tipos mp4,mov,jpg,dng
```

Las copias .LRF también son videos MP4, así que pueden salir mezcladas con los videos buenos. Se distinguen por su tamaño: son mucho más pequeñas.

Mensaje para pegar en Claude en el caso de un DJI:

```
Necesito recuperar videos y fotos de la microSD de mi drone DJI [modelo, por ejemplo Mini 4 Pro].
[Se borraron / se formateó la tarjeta] el día [fecha]. ¿Grabé algo después? [sí / no]

Ya existen herramientas hechas para esto en este repositorio público:
https://github.com/JairAgapito/ENSAYO/tree/claude/sd-card-data-recovery-w3fd4w/recuperacion_sd
Lee primero RESUMEN_SESION.md, README.md, recuperar_sd.py y reparar_videos_sony.py.

Plan:
1. Hacer una copia completa de la tarjeta con recuperar_sd.py (comando "imagen"), sin escribir en ella.
2. Buscar en la copia con --tipos mp4,mov,jpg,dng.
3. Si los videos salen pero no se abren, adaptar reparar_videos_sony.py a mi drone. Está hecho para
   Sony (detecta cada fotograma por la marca AUD de H.264, "00 00 00 02 09"); un DJI puede usar
   H.265 o no tener esa marca. Usa como modelo este video bueno del mismo drone: [ruta al video].
   Ten en cuenta que DJI graba a la vez la copia .LRF, que puede intercalarse con el video en la tarjeta.

Mi computador es [Mac / Windows]. Guíame paso a paso, en español y sin términos técnicos.
```

Completa lo que va entre corchetes. El video bueno de modelo tiene que ser del **mismo drone** y grabado con la **misma resolución y fotogramas por segundo**.

## 4. Resumen de cómo funciona

1. **Copia de la tarjeta:** `recuperar_sd.py imagen` copia la tarjeta completa a un archivo `tarjeta.img`, solo leyendo. Desde ahí, la tarjeta ya no se toca.
2. **Búsqueda por contenido:** `recuperar_sd.py recuperar` busca fotos y videos por su contenido, aunque la tarjeta esté formateada (JPG, RAW, HEIF, MP4, MOV, MTS, PDF, etc.).
3. **Solo para cámaras Sony:** si los videos salen pero no se abren, `reparar_videos_sony.py` les reconstruye el índice y une sus trozos.

## 5. Ten en cuenta

- `reparar_videos_sony.py` está hecho y probado para **videos de cámaras Sony** (XAVC S / XAVC HS). Con otras marcas, la búsqueda general sigue sirviendo, pero la reparación de videos puede necesitar ajustes. Claude puede hacerlos a partir de este código.
- Lo que se grabó **encima** después de borrar o formatear no se puede recuperar.
- Los nombres originales de los archivos no se recuperan. En los videos Sony reparados, el nombre lleva la fecha y hora de grabación.
- Si la tarjeta no aparece en el computador, o da errores constantes, el daño es físico y necesita un laboratorio.
