import flet as ft
import threading
from logica import DescargadorVideo


def main(page: ft.Page):
    # Configuración General
    page.title = "Downloader Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.vertical_alignment = ft.MainAxisAlignment.START
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    # --- Elementos Visuales ---
    titulo = ft.Text("Descargador Multimedia", size=24,
                     weight="bold", color="blue")
    campo_url = ft.TextField(
        label="Pega enlace de YouTube", width=300, icon="link")

    imagen_preview = ft.Image(
        src="", width=320, height=180, fit="contain", visible=False)
    lbl_titulo = ft.Text("", weight="bold", size=15)

    dropdown = ft.Dropdown(label="Calidad", width=300, disabled=True)

    # Barra en modo "Indeterminado" (value=None hace que se mueva sola)
    barra_progreso = ft.ProgressBar(width=300, visible=False)

    lbl_estado = ft.Text("Esperando enlace...", color="grey")

    # --- Lógica de Interfaz ---

    def finalizar_interfaz(mensaje):
        # Esta función se llama cuando termina la descarga
        barra_progreso.visible = False
        lbl_estado.value = mensaje
        lbl_estado.color = "green" if "Exitosa" in mensaje else "red"

        btn_descargar.disabled = False
        btn_analizar.disabled = False
        page.update()

    def evento_descargar(e):
        url = campo_url.value
        calidad = dropdown.value

        # Bloqueamos botones
        btn_descargar.disabled = True
        btn_analizar.disabled = True
        dropdown.disabled = True

        # Activamos la animación de carga
        barra_progreso.value = None  # <--- ESTO ACTIVA LA ANIMACIÓN CONTINUA
        barra_progreso.visible = True
        lbl_estado.value = "Descargando y uniendo archivos..."
        lbl_estado.color = "cyan"
        page.update()

        # Iniciamos lógica
        motor = DescargadorVideo(url, al_finalizar=finalizar_interfaz)
        motor.descargar_custom(calidad)

    def evento_analizar(e):
        url = campo_url.value
        if not url:
            return

        btn_analizar.disabled = True
        lbl_estado.value = "Analizando..."
        lbl_estado.color = "yellow"
        page.update()

        def tarea():
            motor = DescargadorVideo(url)
            datos = motor.obtener_info()

            btn_analizar.disabled = False

            if "error" in datos:
                lbl_estado.value = "Error: Verifica el enlace"
                lbl_estado.color = "red"
            else:
                if datos.get('miniatura'):
                    imagen_preview.src = datos['miniatura']
                    imagen_preview.visible = True

                lbl_titulo.value = datos['titulo']

                ops = [ft.dropdown.Option(x) for x in datos['resoluciones']]
                ops.append(ft.dropdown.Option("🎵 Solo Audio (MP3)"))
                dropdown.options = ops
                dropdown.value = ops[0].key
                dropdown.disabled = False
                btn_descargar.disabled = False

                lbl_estado.value = "Video encontrado. Elige calidad."
                lbl_estado.color = "green"

            page.update()

        threading.Thread(target=tarea, daemon=True).start()

    # --- Botones y Armado ---
    btn_analizar = ft.FilledButton("🔍 Analizar", on_click=evento_analizar)
    btn_descargar = ft.FilledButton(
        "⬇️ Descargar", on_click=evento_descargar, disabled=True)

    page.add(
        titulo, campo_url, btn_analizar, ft.Divider(),
        imagen_preview, lbl_titulo, dropdown,
        barra_progreso, lbl_estado,
        btn_descargar
    )


if __name__ == "__main__":
    ft.app(target=main)
