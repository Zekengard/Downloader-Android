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
        ruta_ffmpeg = resolver_ruta(os.path.join('binarios', 'ffmpeg.exe'))

        if "Audio" in calidad_str:
            formato = 'bestaudio/best'
            post = [{'key': 'FFmpegExtractAudio',
                     'preferredcodec': 'mp3', 'preferredquality': '192'}]
            ext = "mp3"
        else:
            match = re.search(r'(\d+)p', calidad_str)
            altura = match.group(1) if match else "1080"
            formato = f'bestvideo[height<={altura}][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'
            post = []
            ext = "mp4"

        opciones = {
            'format': formato,
            'ffmpeg_location': ruta_ffmpeg,
            'outtmpl': f'descargas/%(title)s_%(resolution)s.{ext}',
            'postprocessors': post,
            'quiet': True,
            'no_warnings': True
        }

        # Lanzamos la descarga en segundo plano
        threading.Thread(target=self._ejecutar_real,
                         args=(opciones,), daemon=True).start()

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
