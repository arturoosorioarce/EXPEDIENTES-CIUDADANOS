from tkinter import Toplevel, Label, Button, Frame
import tkinter as tk

def abrir_panel_secretaria(root, entry_user=None, entry_pass=None):
    """
    Panel principal de Secretaría.
    Sincronizado con la lógica de expedientes y agenda global.
    """
    # --- IMPORTACIONES INTERNAS ---
    from turnos_secretaria import abrir_turnos_secretaria
    from login import limpiar_login
    from expedientes import abrir_expedientes 
    
    # Importamos la agenda desde panel_admin. 
    # Al ser la misma función, la secretaria también podrá abrir expedientes 
    # y marcar estatus (Atendida/No asistió) desde la tabla.
    from panel_admin import abrir_agenda_global 

    # Configuración de la ventana
    panel = Toplevel(root)
    panel.title("Panel Secretaría - Recepción y Control")
    panel.geometry("550x700") 
    panel.configure(bg="#f4f7f6") # Color gris azulado profesional

    # --- ENCABEZADO ---
    header = Frame(panel, bg="#2c3e50", height=85)
    header.pack(fill="x")
    
    Label(
        header, 
        text="MÓDULO DE SECRETARÍA", 
        font=("Arial", 16, "bold"), 
        bg="#2c3e50", 
        fg="white"
    ).pack(pady=25)

    # --- CUERPO DE OPERACIONES ---
    body = Frame(panel, bg="#f4f7f6")
    body.pack(expand=True, pady=10)

    Label(
        body, 
        text="Seleccione una tarea de gestión:", 
        font=("Arial", 11, "italic"), 
        bg="#f4f7f6", 
        fg="#7f8c8d"
    ).pack(pady=10)

    # 1. GESTIÓN DE AGENDA (Citas programadas)
    # Abre la tabla donde puede ver quién viene hoy, abrir su expediente y marcar asistencia.
    Button(
        body, 
        text="📅 GESTIONAR AGENDA (Citas)", 
        width=35, 
        height=2,
        bg="#6f42c1", # Púrpura para Agenda
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        command=lambda: abrir_agenda_global(panel)
    ).pack(pady=10)

    # 2. TURNOS (Ciudadanos en ventanilla ahora mismo)
    Button(
        body, 
        text="🎟️ REGISTRAR TURNO (Fila)", 
        width=35, 
        height=2,
        bg="#007bff", # Azul para Turnos
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        command=lambda: abrir_turnos_secretaria(panel)
    ).pack(pady=10)

    # 3. BUSCADOR DE EXPEDIENTES (Para nuevas altas o agendar citas)
    Button(
        body, 
        text="🔎 EXPEDIENTES / NUEVO REGISTRO", 
        width=35, 
        height=2,
        bg="#17a2b8", # Cian para Archivos
        fg="white",
        font=("Arial", 10, "bold"),
        relief="flat",
        command=lambda: abrir_expedientes(panel)
    ).pack(pady=10)

    # 4. BOTÓN DE APOYO
    Button(
        body, 
        text="📓 Notas Rápidas / Pendientes", 
        width=35, 
        height=1,
        bg="#6c757d", 
        fg="white",
        font=("Arial", 9),
        relief="flat",
        command=lambda: print("Abrir notas temporales")
    ).pack(pady=10)

    # --- CIERRE DE SESIÓN ---
    def cerrar_sesion():
        panel.destroy()
        if entry_user and entry_pass:
            limpiar_login(entry_user, entry_pass)
        root.deiconify() 

    Button(
        panel, 
        text="Cerrar sesión", 
        width=18, 
        bg="#dc3545", # Rojo para salida segura
        fg="white", 
        font=("Arial", 9, "bold"),
        command=cerrar_sesion
    ).pack(pady=45)