from tkinter import Toplevel, Label, Entry, Frame, StringVar, ttk, Button, messagebox, Text, END, Scrollbar
from tkcalendar import DateEntry
import datetime

# ===================================
# FUNCIÓN PRINCIPAL
# ===================================
def abrir_expediente_detalle(root, expediente=None):
    if expediente is None:
        expediente = {}
    
    # Asegurar que existan las listas necesarias en el diccionario
    if "Citas" not in expediente: expediente["Citas"] = []
    if "Notas" not in expediente: expediente["Notas"] = []
    if "Movimientos" not in expediente: expediente["Movimientos"] = []

    win = Toplevel(root)
    win.title(f"Expediente Ciudadano - {expediente.get('Nombre', 'Nuevo')}")
    win.geometry("900x750")

    # ======================
    # DATOS PERSONALES
    # ======================
    frame_datos = Frame(win, bd=2, relief="groove")
    frame_datos.pack(fill="x", padx=10, pady=5)

    campos = [
        ("Nombre", "Nombre"), ("Apellido", "Apellido"),
        ("Teléfono", "Telefono"), ("Correo", "Correo"),
        ("Calle", "Calle"), ("Número", "Numero"),
        ("Colonia", "Colonia"), ("Ciudad", "Ciudad"),
        ("Estado", "Estado"), ("CP", "CP"),
    ]

    entradas = {}
    for i, (texto, clave) in enumerate(campos):
        # Distribución en dos columnas para ahorrar espacio
        r, c = divmod(i, 2)
        Label(frame_datos, text=f"{texto}:").grid(row=r, column=c*2, sticky="w", pady=2, padx=5)
        var = StringVar(value=expediente.get(clave, ""))
        Entry(frame_datos, textvariable=var, width=30).grid(row=r, column=c*2+1, pady=2, padx=5)
        entradas[clave] = var

    # ======================
    # NOTEBOOK (PESTAÑAS)
    # ======================
    notebook = ttk.Notebook(win)
    notebook.pack(expand=True, fill="both", padx=10, pady=10)

    # ----------------------
    # PESTAÑA 1: CITAS
    # ----------------------
    tab_citas = Frame(notebook)
    notebook.add(tab_citas, text="Citas / Agenda")

    tabla_citas = ttk.Treeview(tab_citas, columns=("Fecha", "Hora", "Motivo"), show="headings", height=8)
    tabla_citas.heading("Fecha", text="Fecha"); tabla_citas.heading("Hora", text="Hora"); tabla_citas.heading("Motivo", text="Motivo")
    tabla_citas.pack(expand=True, fill="both", padx=10, pady=10)

    # Formulario para agregar cita
    frame_add_cita = Frame(tab_citas, bd=1, relief="sunken")
    frame_add_cita.pack(fill="x", padx=10, pady=5)
    
    f_var = StringVar(); h_var = StringVar(value="09"); m_var = StringVar(value="00"); mot_var = StringVar()
    DateEntry(frame_add_cita, textvariable=f_var, date_pattern="yyyy-mm-dd", width=12).grid(row=0, column=0, padx=5)
    ttk.Spinbox(frame_add_cita, from_=0, to=23, width=3, textvariable=h_var, format="%02.0f").grid(row=0, column=1)
    Label(frame_add_cita, text=":").grid(row=0, column=2)
    ttk.Spinbox(frame_add_cita, from_=0, to=59, width=3, textvariable=m_var, format="%02.0f").grid(row=0, column=3)
    Entry(frame_add_cita, textvariable=mot_var, width=40).grid(row=0, column=4, padx=5)
    
    Button(frame_add_cita, text="+ Cita", command=lambda: agregar_cita(expediente, f_var, h_var, m_var, mot_var, tabla_citas)).grid(row=0, column=5, padx=5)

    # ----------------------
    # PESTAÑA 2: HISTORIAL (NOTAS DE TURNOS)
    # ----------------------
    tab_historial = Frame(notebook)
    notebook.add(tab_historial, text="Historial de Gestiones")

    Label(tab_historial, text="Bitácora de atenciones recibidas:", font=("Arial", 10, "bold")).pack(pady=5)
    txt_historial = Text(tab_historial, height=15, width=80, bg="#f9f9f9")
    txt_historial.pack(padx=10, pady=5, expand=True, fill="both")

    def refrescar_notas():
        txt_historial.config(state="normal")
        txt_historial.delete("1.0", END)
        for nota in expediente.get("Notas", []):
            txt_historial.insert(END, f"• {nota}\n" + "-"*50 + "\n")
        txt_historial.config(state="disabled")

    # ----------------------
    # PESTAÑA 3: APOYOS Y PAGOS
    # ----------------------
    tab_pagos = Frame(notebook)
    notebook.add(tab_pagos, text="Apoyos y Pagos")

    cols_p = ("Fecha", "Tipo", "Concepto", "Monto/Valor")
    tabla_p = ttk.Treeview(tab_pagos, columns=cols_p, show="headings", height=10)
    for c in cols_p: tabla_p.heading(c, text=c)
    tabla_p.pack(expand=True, fill="both", padx=10, pady=10)

    # Formulario para Apoyos/Pagos
    frame_form_p = Frame(tab_pagos, bd=1, relief="groove")
    frame_form_p.pack(fill="x", padx=10, pady=5)

    tipo_p = ttk.Combobox(frame_form_p, values=["Apoyo Recibido", "Pago Realizado"], width=15)
    tipo_p.grid(row=0, column=0, padx=5); tipo_p.set("Tipo")
    concep_p = Entry(frame_form_p, width=30); concep_p.grid(row=0, column=1, padx=5)
    monto_p = Entry(frame_form_p, width=10); monto_p.grid(row=0, column=2, padx=5)

    def registrar_movimiento():
        t = tipo_p.get(); c = concep_p.get(); m = monto_p.get()
        if t != "Tipo" and c and m:
            fecha = datetime.datetime.now().strftime("%Y-%m-%d")
            expediente["Movimientos"].append({"fecha": fecha, "tipo": t, "concepto": c, "valor": m})
            refrescar_pagos()
            concep_p.delete(0, END); monto_p.delete(0, END)
        else:
            messagebox.showwarning("Aviso", "Complete los datos del movimiento")

    Button(frame_form_p, text="Registrar", bg="#17a2b8", fg="white", command=registrar_movimiento).grid(row=0, column=3, padx=5)

    def refrescar_pagos():
        tabla_p.delete(*tabla_p.get_children())
        for m in expediente.get("Movimientos", []):
            tabla_p.insert("", END, values=(m['fecha'], m['tipo'], m['concepto'], m['valor']))

    # ======================
    # REFRESCAR TODO AL ABRIR
    # ======================
    def refrescar_citas_local():
        tabla_citas.delete(*tabla_citas.get_children())
        for c in expediente["Citas"]:
            tabla_citas.insert("", END, values=(c["Fecha"], c["Hora"], c["Motivo"]))

    refrescar_citas_local()
    refrescar_notas()
    refrescar_pagos()

    # Guardar cambios en datos generales
    def guardar_datos():
        for clave, var in entradas.items():
            expediente[clave] = var.get()
        messagebox.showinfo("Éxito", "Datos actualizados correctamente")

    Button(win, text="GUARDAR CAMBIOS GENERALES", bg="#28a745", fg="white", font=("bold"), command=guardar_datos).pack(pady=10)


# ===================================
# FUNCIÓN AGREGAR CITA (FUERA PARA MANTENER TU ESTRUCTURA)
# ===================================
def agregar_cita(expediente, fecha_var, hora_var, minuto_var, motivo_var, tabla):
    fecha = fecha_var.get()
    hora = f"{hora_var.get()}:{minuto_var.get()}"
    motivo = motivo_var.get()

    if not fecha or not motivo:
        messagebox.showwarning("Atención", "Ingrese fecha y motivo")
        return

    expediente["Citas"].append({"Fecha": fecha, "Hora": hora, "Motivo": motivo})
    
    tabla.delete(*tabla.get_children())
    for c in expediente["Citas"]:
        tabla.insert("", "end", values=(c["Fecha"], c["Hora"], c["Motivo"]))

    motivo_var.set("")