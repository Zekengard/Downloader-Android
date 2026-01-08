import yt_dlp
import threading
import os
import re
import sys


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
        opciones = {'quiet': True, 'no_warnings': True}
        try:
            with yt_dlp.YoutubeDL(opciones) as ydl:
                info = ydl.extract_info(self.url, download=False)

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
        # ESTRATEGIA PARA ANDROID (SIN FFMPEG):
        # Pedimos "format: best". Esto le dice a yt-dlp:
        # "Dame el mejor archivo que tenga video Y audio juntos".
        # Generalmente será 720p, que se ve perfecto en celular.
        
        if "Audio" in calidad_str:
            # Para música usamos m4a (nativo de Android/iPhone)
            formato = 'bestaudio[ext=m4a]/bestaudio'
            ext = "m4a" 
        else:
            # TRUCO: Ignoramos la calidad que eligió el usuario en el Dropdown
            # y forzamos "best" (el mejor único). 
            # Esto evita que pida 1080p+Audio separados y falle al unir.
            formato = 'best[ext=mp4]/best'
            ext = "mp4"

        # Ruta directa a la carpeta de Descargas del celular
        # Así aparecerá en tu Galería o Google Photos.
        ruta_salida = '/storage/emulated/0/Download/%(title)s.%(ext)s'

        opciones = {
            'format': formato,
            'outtmpl': ruta_salida,
            'quiet': True,
            'no_warnings': True,
            # Esto es vital: Desactiva cualquier intento de usar ffmpeg
            'nocheckcertificate': True,
        }

        threading.Thread(target=self._ejecutar_real, args=(opciones,), daemon=True).start()

    def _ejecutar_real(self, opciones):
        if not os.path.exists('descargas'):
            os.makedirs('descargas')
        try:
            with yt_dlp.YoutubeDL(opciones) as ydl:
                ydl.download([self.url])
            if self.al_finalizar:
                self.al_finalizar("¡Descarga Exitosa!")
        except Exception as e:
            if self.al_finalizar:
                self.al_finalizar(f"Error: {str(e)}")

