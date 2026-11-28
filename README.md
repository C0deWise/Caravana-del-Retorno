# Caravana-del-Retorno
El proyecto busca crear una aplicación web para organizar y sistematizar procesos logísticos del evento Retorno en Florencia, Cauca. La herramienta estará enfocada en apoyar a las Colonias —grupos de florencianos residentes en distintas ciudades— en tareas como recopilar información de sus miembros, gestionar donaciones y difundir noticias.

## Ejecucion 
    docker compose up

## Dependencias (requirements.txt con hashes)

`requirements.txt` fija cada paquete a su versión exacta **y** al hash SHA-256 de sus archivos en PyPI. El `Dockerfile` instala con `pip install --require-hashes`, así que si un paquete no coincide con su hash, la instalación falla en lugar de instalar código alterado (lo exige SonarCloud).

**Instalar** (sin cambios): `pip install -r requirements.txt`. pip verifica los hashes automáticamente, en Windows, Mac o Linux.

**Agregar o actualizar una dependencia:**

1. En `requirements.txt`, escribe o cambia la línea `paquete==versión` (sin hashes).
2. Desde la raíz del backend, ejecuta:

   ```
   python scripts/generar_hashes_requirements.py
   ```

   El script vuelve a escribir el archivo con los hashes de todos los paquetes.
3. Haz commit del `requirements.txt` resultante.

> ⚠️ No uses `pip freeze > requirements.txt`: borra los hashes y SonarCloud vuelve a fallar. Si agregas una línea sin hash, `pip install` y la construcción de Docker fallan con el mensaje *"Hashes are required…"*: corre el script para solucionarlo.
>
> Si hay conflicto en `requirements.txt` al unir ramas, deja las líneas `paquete==versión` que correspondan y vuelve a correr el script.