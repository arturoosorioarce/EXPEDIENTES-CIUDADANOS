from tkinter import Toplevel, Label, Button, Listbox, END, messagebox, Text
import datos_turnos
import datetime
# Importamos la lista global y la función de detalle
from expedientes import expedientes_guardados, abrir_expediente_detalle

def abrir_turnos_admin(root):
    """
    Ventana de Gestión de Turnos para el Administrador.
    Diferencia entre 'Cita agendada' y 'Visita por turno'.
    """
    win = Toplevel(root)
    win.title("Gestión de Turnos - Atención Ciudadana")
    win.geometry("720x720")

    Label(win, text="Panel de Control de Turnos", font=("Arial", 14, "bold")).pack(pady=10)

    # Etiqueta de estado de atención actual
    lbl_atencion = Label(win, text="ATENDIENDO A: Ningún ciudadano", font=("Arial", 11, "italic"), fg="blue")
    lbl_atencion.pack(pady=5)

    # Lista visual de ciudadanos en espera
    Label(win, text="Fila de espera (Ciudadanos):").pack(pady=5)
    lista = Listbox(win, width=60, height=15, font=("Arial", 10))
    lista.pack(pady=10)

    def refrescar_lista():
        lista.delete(0, END)
        for i, t in enumerate(datos_turnos.cola_turnos, start=1):
            estado = t.get("estado", "en espera")
            prefijo = ">>> " if t == datos_turnos.turno_actual else f"{i}. "
            lista.insert(END, f"{prefijo}{t['nombre']} - Motivo: {t['motivo']} [{estado}]")
        
        if datos_turnos.turno_actual:
            lbl_atencion.config(text=f"EN ATENCIÓN: {datos_turnos.turno_actual['nombre']}")
        else:
            lbl_atencion.config(text="ATENDIENDO A: Ningún ciudadano")

    def llamar_siguiente():
        if datos_turnos.cola_turnos:
            if datos_turnos.turno_actual:
                messagebox.showwarning("Atención", "Concluya el trámite actual antes de llamar al siguiente.")
                return
            
            turno = datos_turnos.cola_turnos[0]
            datos_turnos.turno_actual = turno
            turno["estado"] = "en ventanilla"
            
            # ELIMINADO: Ya no registra cita automática aquí, 
            # porque es una VISITA por turno, no una cita agendada.
            
            messagebox.showinfo("Llamado", f"Favor de pasar: {turno['nombre']}")
            refrescar_lista()
        else:
            messagebox.showinfo("Turnos", "No hay ciudadanos en la fila.")

    def ver_expediente_ciudadano():
        if not datos_turnos.turno_actual:
            messagebox.showwarning("Atención", "No hay una atención activa.")
            return
        
        nombre_turno = datos_turnos.turno_actual['nombre'].strip().lower()
        encontrado = None

        for exp in expedientes_guardados:
            nombre_completo_exp = f"{exp.get('Nombre','')} {exp.get('Apellido','')}".strip().lower()
            if nombre_turno in nombre_completo_exp or nombre_completo_exp in nombre_turno:
                encontrado = exp
                break
        
        if encontrado:
            abrir_expediente_detalle(win, encontrado)
        else:
            if messagebox.askyesno("Registro no encontrado", f"¿Crear nuevo expediente para '{datos_turnos.turno_actual['nombre']}'?"):
                nuevo_exp = {
                    "Nombre": datos_turnos.turno_actual['nombre'], 
                    "Apellido": "",
                    "Citas": [], 
                    "Notas": [],
                    "Movimientos": [] 
                }
                expedientes_guardados.append(nuevo_exp)
                abrir_expediente_detalle(win, nuevo_exp)

    def concluir_atencion():
        if not datos_turnos.turno_actual:
            messagebox.showwarning("Atención", "No hay ninguna gestión activa.")
            return

        win_nota = Toplevel(win)
        win_nota.title("Registro de Visita")
        win_nota.geometry("400x400")
        
        Label(win_nota, text=f"Detalle de la Visita: {datos_turnos.turno_actual['nombre']}", 
              font=("Arial", 10, "bold")).pack(pady=10)
        
        txt_resumen = Text(win_nota, height=10, width=40)
        txt_resumen.pack(pady=5, padx=10)

        def confirmar_finalizar():
            nota_texto = txt_resumen.get("1.0", "end-1c").strip()
            
            # Datos para el historial
            fecha_hoy = datetime.datetime.now().strftime("%d/%m/%Y %H:%M")
            asunto_orig = datos_turnos.turno_actual.get('motivo', 'Visita Espontánea')
            
            nombre_ciudadano = datos_turnos.turno_actual['nombre'].strip().lower()
            for exp in expedientes_guardados:
                nombre_completo = f"{exp.get('Nombre','')} {exp.get('Apellido','')}".lower()
                if nombre_ciudadano in nombre_completo:
                    if "Notas" not in exp: exp["Notas"] = []
                    
                    # REGISTRAMOS COMO VISITA EN EL HISTORIAL (NO EN CITAS)
                    registro = (f"--- VISITA POR TURNO ---\n"
                                f"FECHA: {fecha_hoy}\n"
                                f"ASUNTO: {asunto_orig}\n"
                                f"LO QUE SE HIZO: {nota_texto if nota_texto else 'Sin observaciones'}\n")
                    exp["Notas"].append(registro)
                    break
            
            datos_turnos.turno_actual["estado"] = "concluido"
            datos_turnos.cola_turnos.pop(0)
            datos_turnos.turno_actual = None
            
            win_nota.destroy()
            refrescar_lista()
            messagebox.showinfo("Éxito", "Visita registrada correctamente en el historial.")

        Button(win_nota, text="Finalizar y Guardar Visita", bg="#28a745", fg="white", 
               command=confirmar_finalizar, font=("Arial", 9, "bold")).pack(pady=10)

    # --- BOTONES PRINCIPALES ---
    Button(win, text="LLAMAR SIGUIENTE", width=35, bg="#007bff", fg="white", font=("bold"), command=llamar_siguiente).pack(pady=5)
    Button(win, text="🔎 CONSULTAR EXPEDIENTE", width=35, bg="#17a2b8", fg="white", command=ver_expediente_ciudadano).pack(pady=5)
    Button(win, text="CONCLUIR VISITA", width=35, bg="#28a745", fg="white", command=concluir_atencion).pack(pady=5)
    
    Button(win, text="Actualizar Fila", width=20, command=refrescar_lista).pack(pady=15)
    Button(win, text="Cerrar", width=20, command=win.destroy).pack(pady=5)

    refrescar_lista()