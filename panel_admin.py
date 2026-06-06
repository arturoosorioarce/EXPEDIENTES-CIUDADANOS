from tkinter import Toplevel, Label, Button, Frame, ttk, END, messagebox, simpledialog
import tkinter as tk
import datetime

# =========================
# FUNCIÓN AGENDA GLOBAL
# =========================
def abrir_agenda_global(parent):
    # Importaciones internas para evitar ciclos
    import expedientes 
    from expedientes import abrir_expediente_detalle
    
    win_agenda = Toplevel(parent)
    win_agenda.title("Agenda Global de Citas")
    win_agenda.geometry("900x600") # Un poco más ancha para los nuevos botones
    win_agenda.configure(bg="#f8f9fa")

    Label(win_agenda, text="📅 CONTROL DE ASISTENCIA Y CITAS", 
          font=("Arial", 13, "bold"), bg="#f8f9fa", fg="#2c3e50").pack(pady=15)

    # Tabla con columna extra oculta para el índice del expediente
    cols = ("fecha", "ciudadano", "motivo", "indice")
    tabla = ttk.Treeview(win_agenda, columns=cols, show="headings", height=12)
    tabla.heading("fecha", text="Fecha Programada")
    tabla.heading("ciudadano", text="Ciudadano / Expediente")
    tabla.heading("motivo", text="Asunto / Motivo")
    
    tabla.column("fecha", width=120, anchor="center")
    tabla.column("ciudadano", width=250)
    tabla.column("motivo", width=300)
    tabla.column("indice", width=0, stretch=tk.NO) # Columna oculta
    
    tabla.pack(pady=10, padx=20, fill="both", expand=True)

    def cargar_datos():
        for i in tabla.get_children():
            tabla.delete(i)
        
        citas_totales = []
        for idx, exp in enumerate(expedientes.expedientes_guardados):
            nombre = f"{exp.get('Nombre','')} {exp.get('Apellido','')}".strip()
            for cita in exp.get("Citas", []):
                citas_totales.append({
                    "fecha": cita["Fecha"],
                    "nombre": nombre,
                    "motivo": cita["Motivo"],
                    "idx": idx
                })
        
        citas_totales.sort(key=lambda x: x['fecha'])

        for c in citas_totales:
            tabla.insert("", END, values=(c["fecha"], c["nombre"], c["motivo"], c["idx"]))

    # --- NUEVA FUNCIÓN: Abrir expediente desde la fila seleccionada ---
    def ver_expediente_seleccionado():
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una cita de la lista")
            return
        
        item = tabla.item(seleccion)
        idx_exp = int(item['values'][3])
        ciudadano = expedientes.expedientes_guardados[idx_exp]
        
        # Llamamos a la función de detalle en expedientes.py
        abrir_expediente_detalle(win_agenda, ciudadano)

    # --- Lógica para registrar atención ---
    def procesar_cita(estatus):
        seleccion = tabla.selection()
        if not seleccion:
            messagebox.showwarning("Atención", "Seleccione una cita de la lista")
            return
        
        item = tabla.item(seleccion)
        valores = item['values'] 
        
        idx_exp = int(valores[3])
        expediente = expedientes.expedientes_guardados[idx_exp]
        
        fecha_c = valores[0]
        motivo_c = valores[2]
        ahora = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
        
        nota_final = f"[{ahora}] CITA {estatus.upper()}: Programada para {fecha_c}. Motivo: {motivo_c}"

        if estatus == "No asistió":
            razon = simpledialog.askstring("Motivo", "¿Razón de la inasistencia? (Opcional):")
            if razon:
                nota_final += f" | Observación: {razon}"
        
        expediente["Notas"].append(nota_final)
        expediente["Citas"] = [c for c in expediente["Citas"] if not (c["Fecha"] == fecha_c and c["Motivo"] == motivo_c)]
        
        messagebox.showinfo("Éxito", f"Cita registrada como '{estatus}' en el historial.")
        cargar_datos()

    # --- Panel de Botones de Acción ---
    frame_btns = Frame(win_agenda, bg="#f8f9fa")
    frame_btns.pack(pady=10)

    # Botón para abrir el detalle del expediente
    Button(frame_btns, text="📁 Abrir Expediente", bg="#17a2b8", fg="white", width=18, font=("Arial", 10, "bold"),
           command=ver_expediente_seleccionado).grid(row=0, column=0, padx=10)

    # Botones de estatus
    Button(frame_btns, text="✅ Atendida", bg="#28a745", fg="white", width=15, font=("Arial", 10, "bold"),
           command=lambda: procesar_cita("Atendida")).grid(row=0, column=1, padx=5)

    Button(frame_btns, text="❌ No asistió", bg="#dc3545", fg="white", width=15, font=("Arial", 10, "bold"),
           command=lambda: procesar_cita("No asistió")).grid(row=0, column=2, padx=5)

    cargar_datos()
    Button(win_agenda, text="Cerrar Agenda", command=win_agenda.destroy, width=15).pack(pady=10)


# =========================
# PANEL PRINCIPAL ADMIN
# =========================
def abrir_panel_admin(root, entry_user=None, entry_pass=None):
    from turnos_admin import abrir_turnos_admin
    from expedientes import abrir_expedientes
    from login import limpiar_login

    panel = Toplevel(root)
    panel.title("Panel Administrador - Sistema de Gestión")
    panel.geometry("550x700")
    panel.configure(bg="#f8f9fa")

    header = Frame(panel, bg="#343a40", height=80)
    header.pack(fill="x")
    
    Label(header, text="PANEL DE CONTROL ADMINISTRATIVO", 
          font=("Arial", 14, "bold"), bg="#343a40", fg="white").pack(pady=25)

    body = Frame(panel, bg="#f8f9fa")
    body.pack(expand=True, pady=10)

    # 1. Gestión de Turnos
    Button(
        body, text="🔔 GESTIÓN DE TURNOS (Atención)",
        width=35, height=2, bg="#007bff", fg="white",
        font=("Arial", 10, "bold"), relief="flat",
        command=lambda: abrir_turnos_admin(panel)
    ).pack(pady=10)

    # 2. Agenda Global
    Button(
        body, text="📅 VER AGENDA GLOBAL / ASISTENCIA",
        width=35, height=2, bg="#6f42c1", fg="white",
        font=("Arial", 10, "bold"), relief="flat",
        command=lambda: abrir_agenda_global(panel)
    ).pack(pady=10)

    # 3. Expedientes
    Button(
        body, text="🔎 CONSULTA DE EXPEDIENTES",
        width=35, height=2, bg="#17a2b8", fg="white",
        font=("Arial", 10, "bold"), relief="flat",
        command=lambda: abrir_expedientes(panel)
    ).pack(pady=10)

    # Otros
    Button(body, text="👥 Gestión de Usuarios", width=35, bg="#6c757d", fg="white",
           command=lambda: print("Usuarios")).pack(pady=5)
    
    Button(body, text="📊 Reportes y Estadísticas", width=35, bg="#6c757d", fg="white",
           command=lambda: print("Reportes")).pack(pady=5)

    def cerrar_sesion():
        panel.destroy()
        if entry_user and entry_pass:
            limpiar_login(entry_user, entry_pass)
        root.deiconify()

    Button(panel, text="Cerrar sesión", width=18, bg="#dc3545", fg="white", 
           font=("Arial", 9, "bold"), command=cerrar_sesion).pack(pady=40)