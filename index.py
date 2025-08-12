# cine_recomendador.py
import clips
import tkinter as tk
from tkinter import messagebox, ttk

# -------------------------
# Entorno CLIPS
# -------------------------
env = clips.Environment()

# Plantillas: hecho (para representar todos los hechos como facts estructurados),
# recomendacion y regla_activada (para que las reglas puedan "marcar" que se dispararon)
env.build('''
(deftemplate hecho
  (slot nombre (type SYMBOL)))
''')

env.build('''
(deftemplate recomendacion
  (slot mensaje (type STRING)))
''')

env.build('''
(deftemplate regla_activada
  (slot nombre (type STRING)))
''')

# -------------------------
# Reglas (simples y compuestas)
# -------------------------
# Reglas simples de recomendación
env.build('''
(defrule r_niño_animada
  (hecho (nombre niño))
  =>
  (assert (recomendacion (mensaje "Películas animadas y educativas")))
  (assert (regla_activada (nombre "R1: Niño -> Animadas")))
)
''')

env.build('''
(defrule r_adolescente_aventura
  (hecho (nombre adolescente))
  =>
  (assert (recomendacion (mensaje "Películas de aventuras / superhéroes")))
  (assert (regla_activada (nombre "R2: Adolescente -> Aventuras")))
)
''')

env.build('''
(defrule r_adulto_drama
  (hecho (nombre adulto))
  =>
  (assert (recomendacion (mensaje "Dramas y cine clásico")))
  (assert (regla_activada (nombre "R3: Adulto -> Drama/Clásico")))
)
''')

env.build('''
(defrule r_masculino
  (hecho (nombre masculino))
  =>
  (assert (recomendacion (mensaje "Títulos recomendados: acción y deportes")))
  (assert (regla_activada (nombre "R4: Masculino -> Acción/Deportes")))
)
''')

env.build('''
(defrule r_femenino
  (hecho (nombre femenino))
  =>
  (assert (recomendacion (mensaje "Títulos recomendados: comedia romántica y drama")))
  (assert (regla_activada (nombre "R5: Femenino -> Comedia romántica/Drama")))
)
''')

env.build('''
(defrule r_cardiaco
  (hecho (nombre cardiaco))
  =>
  (assert (recomendacion (mensaje "Evitar terror/acción intensa; recomendar dramas suaves")))
  (assert (regla_activada (nombre "R6: Cardiaco -> Evitar intensos")))
)
''')

env.build('''
(defrule r_discapacitado
  (hecho (nombre discapacitado))
  =>
  (assert (recomendacion (mensaje "Recomendar sesiones con accesibilidad y asientos especiales")))
  (assert (regla_activada (nombre "R7: Discapacitado -> Accesibilidad")))
)
''')

env.build('''
(defrule r_extranjero
  (hecho (nombre extranjero))
  =>
  (assert (recomendacion (mensaje "Preferir películas con subtítulos disponibles")))
  (assert (regla_activada (nombre "R8: Extranjero -> Subtítulos")))
)
''')

env.build('''
(defrule r_sordo
  (hecho (nombre sordo))
  =>
  (assert (recomendacion (mensaje "Buscar películas con audiodescripción o subtítulos ampliados")))
  (assert (regla_activada (nombre "R9: Sordo -> Audiodescripción/Subtítulos")))
)
''')

env.build('''
(defrule r_sinTiempo
  (hecho (nombre sinTiempo))
  =>
  (assert (recomendacion (mensaje "Recomendar documentales o cortos (~40 minutos)")))
  (assert (regla_activada (nombre "R10: SinTiempo -> Documentales cortos")))
)
''')

env.build('''
(defrule r_pareja
  (hecho (nombre pareja))
  =>
  (assert (recomendacion (mensaje "Ofrecer cabina privada o sesiones románticas")))
  (assert (regla_activada (nombre "R11: Pareja -> Cabina privada")))
)
''')

# -------------------------
# Reglas compuestas: cuando se activan crean nuevos hechos
# -------------------------
# RC1: adulto + pareja -> romantico
env.build('''
(defrule rc_adulto_pareja_romantico
  (hecho (nombre adulto))
  (hecho (nombre pareja))
  (not (hecho (nombre romantico)))
  =>
  (assert (hecho (nombre romantico)))
  (assert (regla_activada (nombre "RC1: Adulto+Pareja -> Romantico")))
)
''')

# Rcomp: romantico -> recomendacion cabina y lista de pelis romanticas
env.build('''
(defrule r_romantico_recomienda
  (hecho (nombre romantico))
  =>
  (assert (recomendacion (mensaje "Sala privada + películas románticas recomendadas (drama romántico)")))
  (assert (regla_activada (nombre "Rcomp: Romantico -> Sala romántica")))
)
''')

# RC2: niño + extranjero -> subtitulada_infantil
env.build('''
(defrule rc_niño_extranjero_subtitulos
  (hecho (nombre niño))
  (hecho (nombre extranjero))
  (not (hecho (nombre subtitulada_infantil)))
  =>
  (assert (hecho (nombre subtitulada_infantil)))
  (assert (regla_activada (nombre "RC2: Niño+Extranjero -> Subtitulada_infantil")))
)
''')

env.build('''
(defrule r_subtitulada_infantil
  (hecho (nombre subtitulada_infantil))
  =>
  (assert (recomendacion (mensaje "Películas infantiles con subtítulos")))
  (assert (regla_activada (nombre "Rcomp: Subtitulada infantil -> Recomendacion")))
)
''')

# RC3: adolescente + sinTiempo -> mini_maraton_doc
env.build('''
(defrule rc_adolescente_sintempo_minimaraton
  (hecho (nombre adolescente))
  (hecho (nombre sinTiempo))
  (not (hecho (nombre mini_maraton_doc)))
  =>
  (assert (hecho (nombre mini_maraton_doc)))
  (assert (regla_activada (nombre "RC3: Adolescente+SinTiempo -> Mini_maraton_doc")))
)
''')

env.build('''
(defrule r_minimaraton_doc
  (hecho (nombre mini_maraton_doc))
  =>
  (assert (recomendacion (mensaje "Sugerir mini-maratón de documentales cortos (~3 x 40min)")))
  (assert (regla_activada (nombre "Rcomp: Mini maraton doc -> Recomendacion")))
)
''')

# Reglas de compatibilidad/ajustes
env.build('''
(defrule r_extranjero_subtitulos_recomienda
  (hecho (nombre extranjero))
  =>
  (assert (recomendacion (mensaje "Recomendar versión subtitulada y horarios con subtítulos activados")))
  (assert (regla_activada (nombre "R12: Extranjero -> Detalle subtítulos")))
)
''')

env.build('''
(defrule r_sordo_audiodesc_recomienda
  (hecho (nombre sordo))
  =>
  (assert (recomendacion (mensaje "Ofrecer audiodescripción y asientos con mejor audio/transcripción")))
  (assert (regla_activada (nombre "R13: Sordo -> Detalle audiodescripcion")))
)
''')

# -------------------------
# Funciones de interacción con CLIPS desde Python
# -------------------------
VALID_HECHOS = {
    "adulto", "adolescente", "niño", "masculino", "femenino",
    "cardiaco", "discapacitado", "extranjero", "sordo", "sinTiempo", "pareja"
}

def agregar_hecho(nombre):

    nombre_token = nombre.strip()
    if not nombre_token:
        return False, "Hecho vacío"
    if nombre_token not in VALID_HECHOS:
        return False, f"Hecho no válido. Hechos válidos: {', '.join(sorted(VALID_HECHOS))}"
    # Comprobar si ya existe en los hechos (evitar duplicados)
    existe = False
    for f in env.facts():
        if f.template.name == 'hecho' and str(f['nombre']) == nombre_token:
            existe = True
            break
    if not existe:
        env.assert_string(f'(hecho (nombre {nombre_token}))')
    return True, "Hecho agregado"

def ejecutar_motor():
    env.run()

def recoger_resultados():
    hechos = []
    reglas_activadas = []
    recomendaciones = []
    for f in env.facts():
        tname = f.template.name
        if tname == 'hecho':
            hechos.append(str(f['nombre']))
        elif tname == 'regla_activada':
            reglas_activadas.append(str(f['nombre']))
        elif tname == 'recomendacion':
            recomendaciones.append(str(f['mensaje']))
    # eliminar duplicados manteniendo orden
    def unique(seq):
        seen = set()
        res = []
        for x in seq:
            if x not in seen:
                seen.add(x); res.append(x)
        return res
    return unique(hechos), unique(reglas_activadas), unique(recomendaciones)

def limpiar_todo():
    to_retract = []
    for f in env.facts():
        if f.template.name in ('hecho', 'recomendacion', 'regla_activada'):
            to_retract.append(f)
    for f in to_retract:
        try:
            f.retract()
        except Exception:
            pass

# -------------------------
# Interfaz gráfica (Tkinter)
# -------------------------
root = tk.Tk()
root.title("Sistema Experto - Recomendador de Películas")
root.geometry("800x520")

# --- Frame de inputs ---
frame_inputs = tk.Frame(root)
frame_inputs.pack(pady=8, fill="x")

tk.Label(frame_inputs, text="Agregar hecho:").grid(row=0, column=0, sticky="w")
entry_hecho = tk.Entry(frame_inputs, width=30)
entry_hecho.grid(row=0, column=1, padx=6)

btn_agregar = tk.Button(frame_inputs, text="Agregar hecho", width=15,
                        command=lambda: on_agregar_hecho())
btn_agregar.grid(row=0, column=2, padx=6)

btn_ejecutar = tk.Button(frame_inputs, text="Ejecutar", width=15,
                         command=lambda: on_ejecutar_motor())
btn_ejecutar.grid(row=0, column=3, padx=6)

btn_limpiar = tk.Button(frame_inputs, text="Limpiar hechos y recomendaciones", width=35,
                        command=lambda: on_limpiar())
btn_limpiar.grid(row=0, column=4, padx=6)

tk.Label(root, text="Hechos válidos: " + ", ".join(sorted(VALID_HECHOS)), fg="gray").pack(anchor="w", padx=10)

# --- Frame de listas ---
frame_lists = tk.Frame(root)
frame_lists.pack(pady=8, fill="both", expand=True)

# Hechos activos
frame_hechos = tk.Frame(frame_lists)
frame_hechos.grid(row=0, column=0, padx=8, sticky="nsew")
tk.Label(frame_hechos, text="Hechos activos:").pack(anchor="w")
list_hechos = tk.Listbox(frame_hechos, width=30, height=18)
list_hechos.pack(fill="both", expand=True)

# Reglas activadas
frame_reglas = tk.Frame(frame_lists)
frame_reglas.grid(row=0, column=1, padx=8, sticky="nsew")
tk.Label(frame_reglas, text="Reglas activadas:").pack(anchor="w")
list_reglas = tk.Listbox(frame_reglas, width=45, height=18)
list_reglas.pack(fill="both", expand=True)

# Recomendaciones
frame_rec = tk.Frame(frame_lists)
frame_rec.grid(row=0, column=2, padx=8, sticky="nsew")
tk.Label(frame_rec, text="Recomendaciones:").pack(anchor="w")
text_recomendaciones = tk.Text(frame_rec, width=40, height=18)
text_recomendaciones.pack(fill="both", expand=True)

# configurar grid weights
frame_lists.columnconfigure(0, weight=1)
frame_lists.columnconfigure(1, weight=2)
frame_lists.columnconfigure(2, weight=2)

# -------------------------
# Callbacks UI
# -------------------------
def on_agregar_hecho():
    hecho = entry_hecho.get().strip()
    if not hecho:
        messagebox.showwarning("Atención", "Ingresa un hecho.")
        return
    # normalizar tokens que puedan tener mayúsculas o espacios
    hecho_token = hecho.replace(" ", "").replace("-", "").strip()
    # si usuario escribe 'niño' con ñ podría causar problemas; sugerimos usar 'nino' si falla
    # pero intentamos usar tal cual
    ok, msg = agregar_hecho(hecho_token)
    if not ok:
        messagebox.showerror("Hecho no válido", msg)
    else:
        entry_hecho.delete(0, tk.END)
        actualizar_vistas()

def on_ejecutar_motor():
    ejecutar_motor()
    actualizar_vistas()

def on_limpiar():
    if messagebox.askyesno("Confirmar", "Limpiar hechos y recomendaciones?"):
        limpiar_todo()
        actualizar_vistas()

def actualizar_vistas():
    list_hechos.delete(0, tk.END)
    list_reglas.delete(0, tk.END)
    text_recomendaciones.delete("1.0", tk.END)

    hechos, reglas, recs = recoger_resultados()
    for h in hechos:
        list_hechos.insert(tk.END, h)
    for r in reglas:
        list_reglas.insert(tk.END, r)
    for rc in recs:
        text_recomendaciones.insert(tk.END, f"- {rc}\n")

# Inicializar vista
actualizar_vistas()

# Iniciar loop
root.mainloop()
