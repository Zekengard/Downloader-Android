import yt_dlp
import threading
import os
import re
import sys

# Función para compatibilidad de rutas (aunque en Android usaremos rutas absolutas)
def resolver_ruta(ruta_relativa):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, ruta_relativa)

class DescargadorVideo:
    def __init__(self, url, al_finalizar=None):
        self.url = url
        self.al_finalizar = al_finalizar

    def obtener_info(self):
        # Configuración ligera para obtener datos rápido
        opciones = {'quiet': True, 'no_warnings': True}
        try:
            with yt_dlp.YoutubeDL(opciones) as ydl:
                info = ydl.extract_info(self.url, download=False)
                
                # Recolectamos resoluciones solo para mostrar en el menú
                resoluciones = set()
                for f in info.get('formats', []):
                    if f.get('vcodec') != 'none' and f.get('height'):
                        resoluciones.add(f['height'])

                lista_res = sorted(list(resoluciones), reverse=True)
                lista_res_str = [f"{res}p" for res in lista_res]
                
                return {
                    'titulo': info.get('title', 'Sin título'),
                    'miniatura': info.get('thumbnail'),
                    'resoluciones': lista_res_str
                }
        except Exception as e:
            return {"error": str(e)}

    def descargar_custom(self, calidad_str):
        # --- ESTRATEGIA ANDROID (SIN FFMPEG) ---
        
        if "Audio" in calidad_str:
            # Audio: Usamos m4a que es nativo y no requiere conversión
            formato = 'bestaudio[ext=m4a]/bestaudio'
            ext = "m4a" 
        else:
            # Video: Pedimos 'best' (el mejor archivo ÚNICO).
            # Esto evita que yt-dlp intente descargar video y audio separados 
            # y luego falle al intentar unirlos sin ffmpeg.
            formato = 'best[ext=mp4]/best'
            ext = "mp4"

        # RUTA DE SALIDA:
        # Guardamos en la carpeta pública de Descargas del celular.
        # Así el archivo será visible en la Galería y Gestor de Archivos.
        ruta_salida = '/storage/emulated/0/Download/%(title)s.%(ext)s'

        opciones = {
            'format': formato,
            'outtmpl': ruta_salida,
            'quiet': True,
            'no_warnings': True,
            'nocheckcertificate': True, # Evita errores de SSL en algunos Android
            'noplaylist': True
        }

        # Iniciamos la descarga en un hilo secundario
        threading.Thread(target=self._ejecutar_real, args=(opciones,), daemon=True).start()

    def _ejecutar_real(self, opciones):
        # Esta función corre en segundo plano
        try:
            with yt_dlp.YoutubeDL(opciones) as ydl:
                ydl.download([self.url])
            
            if self.al_finalizar: 
                self.al_finalizar("¡Descarga Exitosa! Revisa tu Galería.")
        except Exception as e:
            error_msg = str(e)
            # Simplificamos el mensaje de error si es muy largo
            if "ffmpeg" in error_msg.lower():
                error_msg = "Error: Faltan codecs (Intenta otra calidad)"
            
            if self.al_finalizar: 
                self.al_finalizar(f"Error: {error_msg}")
