import os
import shutil
import datetime
import platform
import subprocess
from tkinter import (
    Toplevel, Label, Button, Entry, StringVar,
    messagebox, Frame, Listbox, END, Text, Scrollbar, filedialog
)
from tkinter import ttk
from tkcalendar import DateEntry

# =========================
# CONFIGURACIÓN DE CARPETAS
# =========================
CARPETA_EVIDENCIAS = "evidencias_guardadas"
if not os.path.exists(CARPETA_EVIDENCIAS):
    os.makedirs(CARPETA_EVIDENCIAS)

# =========================
# LISTA GLOBAL DE EXPEDIENTES
# =========================
expedientes_guardados = []

# =========================
# VENTANA PRINCIPAL EXPEDIENTES
# =========================
def abrir_expedientes(parent):
    ventana = Toplevel(parent)
    ventana.title("Módulo de Expedientes y Agenda de Citas")
    ventana.geometry("800x700")
    ventana.configure(bg="#f8f9fa")

    Label(ventana, text="GESTIÓN DE EXPEDIENTES", font=("Arial", 16, "bold"), bg="#f8f9fa").pack(pady=15)

    frame_busq = Frame(ventana, bg="#f8f9fa")
    frame_busq.pack(pady=5)
    Label(frame_busq, text="Buscar Ciudadano:", bg="#f8f9fa", font=("Arial", 10)).pack(side="left", padx=5)
    buscador_entry = Entry(frame_busq, width=35, font=("Arial", 11))
    buscador_entry.pack(side="left", padx=5)

    resultados_listbox = Listbox(ventana, width=90, height=12, font=("Arial", 10), bd=2, relief="groove")
    resultados_listbox.pack(pady=10, padx=20)

    lista_mostrados = []

    def buscar():
        termino = buscador_entry.get().lower().strip()
        resultados_listbox.delete(0, END)
        lista_mostrados.clear()
        encontrados = [exp for exp in expedientes_guardados if termino in exp.get("Nombre", "").lower() or termino in exp.get("Apellido", "").lower()]
        if not encontrados:
            resultados_listbox.insert(END, "No se encontraron resultados")
            return
        for exp in encontrados:
            texto = f"👤 {exp.get('Nombre','')} {exp.get('Apellido','')} | Tel: {exp.get('Teléfono','S/N')}"
            resultados_listbox.insert(END, texto)
            lista_mostrados.append(exp)

    Button(frame_busq, text="🔍 Buscar", command=buscar, bg="#6c757d", fg="white").pack(side="left", padx=5)

    def abrir_seleccionado():
        seleccion = resultados_listbox.curselection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione un ciudadano")
            return
        abrir_expediente_detalle(ventana, lista_mostrados[seleccion[0]])

    f_btns = Frame(ventana, bg="#f8f9fa")
    f_btns.pack(pady=20)
    Button(f_btns, text="📁 Abrir Expediente / Detalle", width=28, bg="#17a2b8", fg="white", font=("Arial", 10, "bold"), height=2, command=abrir_seleccionado).grid(row=0, column=0, padx=10)
    Button(f_btns, text="➕ Nuevo Registro", width=28, bg="#28a745", fg="white", font=("Arial", 10, "bold"), height=2, command=lambda: abrir_expediente_detalle(ventana, None)).grid(row=0, column=1, padx=10)
    Button(ventana, text="Regresar al Panel", width=20, command=ventana.destroy).pack(pady=10)

# =========================
# DETALLE DEL EXPEDIENTE
# =========================
def abrir_expediente_detalle(root, expediente=None):
    ventana = Toplevel(root)
    ventana.geometry("900x750")

    if not expediente:
        ventana.title("Nuevo Ciudadano")
        expediente = {"Nombre": "", "Apellido": "", "Teléfono": "", "Citas": [], "Evidencias": [], "Notas": []}
        expedientes_guardados.append(expediente)
    else:
        ventana.title(f"Expediente: {expediente.get('Nombre','')} {expediente.get('Apellido','')}")

    for clave in ["Citas", "Evidencias", "Notas"]: expediente.setdefault(clave, [])

    info_frame = Frame(ventana, bd=1, relief="solid", padx=15, pady=15)
    info_frame.pack(fill="x", padx=15, pady=10)

    campos = ["Nombre", "Apellido", "Teléfono", "Correo Electrónico", "Calle", "Número", "Colonia", "Ciudad"]
    vars_campos = {c: StringVar(value=expediente.get(c, "")) for c in campos}

    for i, campo in enumerate(campos):
        r, c = divmod(i, 2)
        Label(info_frame, text=f"{campo}:", font=("Arial", 9, "bold")).grid(row=r, column=c*2, sticky="w", padx=5, pady=2)
        Entry(info_frame, textvariable=vars_campos[campo], width=35).grid(row=r, column=c*2+1, pady=4, padx=5)

    def guardar_info():
        for c in campos: expediente[c] = vars_campos[c].get()
        messagebox.showinfo("Éxito", "Datos personales actualizados.")

    Button(info_frame, text="💾 Guardar Cambios Personales", bg="#007bff", fg="white", font=("Arial", 10, "bold"), command=guardar_info).grid(row=5, columnspan=4, pady=15)

    notebook = ttk.Notebook(ventana)
    notebook.pack(expand=True, fill="both", pady=10, padx=15)

    f_citas = Frame(notebook); notebook.add(f_citas, text="📅 Agenda")
    f_evidencias = Frame(notebook); notebook.add(f_evidencias, text="📁 Evidencias")
    f_notas = Frame(notebook); notebook.add(f_notas, text="📜 Historial")

    crear_pestana_citas(f_citas, expediente)
    crear_pestana_evidencias(f_evidencias, expediente)
    crear_pestana_notas(f_notas, expediente)

# =========================
# PESTAÑA EVIDENCIAS (UNIVERSAL)
# =========================
def crear_pestana_evidencias(frame, expediente):
    Label(frame, text="Documentación y Fotos Adjuntas", font=("Arial", 11, "bold")).pack(pady=10)
    
    f_tabla = Frame(frame)
    f_tabla.pack(expand=True, fill="both", padx=20)

    tabla_docs = ttk.Treeview(f_tabla, columns=("fecha", "archivo"), show="headings", height=10)
    tabla_docs.heading("fecha", text="Fecha Registro")
    tabla_docs.heading("archivo", text="Nombre del Archivo")
    tabla_docs.pack(side="left", fill="both", expand=True)

    def actualizar_lista():
        tabla_docs.delete(*tabla_docs.get_children())
        for doc in expediente["Evidencias"]:
            tabla_docs.insert("", END, values=(doc["fecha"], doc["nombre"]))

    def adjuntar():
        ruta_origen = filedialog.askopenfilename(title="Seleccionar archivo")
        if ruta_origen:
            nombre_archivo = os.path.basename(ruta_origen)
            ahora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            ruta_destino = os.path.join(CARPETA_EVIDENCIAS, f"{datetime.datetime.now().timestamp()}_{nombre_archivo}")
            
            try:
                shutil.copy(ruta_origen, ruta_destino)
                expediente["Evidencias"].append({"nombre": nombre_archivo, "ruta": ruta_destino, "fecha": ahora})
                expediente["Notas"].append(f"[{ahora}] ARCHIVO ADJUNTO: {nombre_archivo}")
                actualizar_lista()
                messagebox.showinfo("Éxito", "Archivo guardado en el servidor local.")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo copiar el archivo: {e}")

    def abrir_archivo():
        sel = tabla_docs.selection()
        if not sel: return
        nombre_tabla = tabla_docs.item(sel)['values'][1]
        
        for doc in expediente["Evidencias"]:
            if doc["nombre"] == nombre_tabla:
                ruta = os.path.abspath(doc["ruta"])
                try:
                    sistema = platform.system()
                    if sistema == "Windows": os.startfile(ruta)
                    elif sistema == "Darwin": subprocess.call(["open", ruta])
                    else: subprocess.call(["xdg-open", ruta])
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo abrir: {e}")
                break

    f_btns = Frame(frame)
    f_btns.pack(pady=15)
    Button(f_btns, text="➕ Adjuntar Archivo", bg="#28a745", fg="white", command=adjuntar, width=20).grid(row=0, column=0, padx=10)
    Button(f_btns, text="👁️ Ver Archivo", bg="#17a2b8", fg="white", command=abrir_archivo, width=20).grid(row=0, column=1, padx=10)
    actualizar_lista()

# =========================
# PESTAÑAS ADICIONALES (CITAS Y NOTAS)
# =========================
def crear_pestana_citas(frame, expediente):
    f_form = Frame(frame); f_form.pack(pady=10)
    fecha_var = StringVar(); motivo_var = StringVar()
    Label(f_form, text="Fecha:").grid(row=0, column=0)
    DateEntry(f_form, textvariable=fecha_var, date_pattern='yyyy-mm-dd').grid(row=0, column=1, padx=5)
    Label(f_form, text="Motivo:").grid(row=0, column=2)
    Entry(f_form, textvariable=motivo_var, width=30).grid(row=0, column=3, padx=5)

    tabla = ttk.Treeview(frame, columns=("fecha", "motivo"), show="headings", height=8)
    tabla.heading("fecha", text="Fecha"); tabla.heading("motivo", text="Motivo")
    tabla.pack(fill="both", padx=20, pady=10)

    def act():
        tabla.delete(*tabla.get_children())
        for c in sorted(expediente["Citas"], key=lambda x: x['Fecha']):
            tabla.insert("", END, values=(c["Fecha"], c["Motivo"]))

    def add():
        if motivo_var.get():
            expediente["Citas"].append({"Fecha": fecha_var.get(), "Motivo": motivo_var.get()})
            expediente["Notas"].append(f"[{datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}] CITA AGENDADA: {fecha_var.get()}")
            act(); motivo_var.set("")

    Button(f_form, text="➕ Agendar", bg="#28a745", fg="white", command=add).grid(row=0, column=4)
    act()

def crear_pestana_notas(frame, expediente):
    txt = Text(frame, height=18, width=90, state="disabled", bg="#fcfcfc")
    txt.pack(padx=20, pady=10)

    def ref():
        txt.config(state="normal"); txt.delete("1.0", END)
        for n in reversed(expediente["Notas"]): txt.insert(END, f"{n}\n" + "-"*70 + "\n")
        txt.config(state="disabled")

    def add_m():
        win = Toplevel(frame); win.title("Nota"); win.geometry("400x300")
        t = Text(win, height=8, width=40); t.pack(pady=10)
        def save():
            if t.get("1.0", END).strip():
                expediente["Notas"].append(f"[{datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}] GESTIÓN: {t.get('1.0', END).strip()}")
                ref(); win.destroy()
        Button(win, text="Guardar", bg="#007bff", fg="white", command=save).pack()

    f = Frame(frame); f.pack()
    Button(f, text="🔄 Actualizar", command=ref).grid(row=0, column=0, padx=5)
    Button(f, text="📝 Nota Manual", command=add_m).grid(row=0, column=1, padx=5)
    ref()