from tkinter import Toplevel, Label, Entry, Button, StringVar, messagebox
from tkcalendar import DateEntry

def abrir_citas(expediente, refrescar, master=None):
    """
    Ventana para registrar una nueva cita con calendario y motivo.
    expediente: diccionario donde se guardan las citas
    refrescar: función que refresca la tabla de citas en expediente_detalle.py
    master: ventana principal que controla esta ventana (opcional)
    """
    # Creamos la ventana hija correctamente usando master
    win = Toplevel(master)
    win.title("Registrar nueva cita")
    win.geometry("350x200")
    win.resizable(False, False)

    # ======================
    # Fecha de la cita
    # ======================
    Label(win, text="Fecha de la cita:").pack(pady=(20,5))
    fecha_var = StringVar()
    calendario = DateEntry(win, textvariable=fecha_var, date_pattern='yyyy-mm-dd', width=12)
    calendario.pack()

    # ======================
    # Motivo de la cita
    # ======================
    Label(win, text="Motivo:").pack(pady=(10,5))
    motivo_var = StringVar()
    Entry(win, textvariable=motivo_var, width=30).pack()

    # ======================
    # Guardar cita
    # ======================
    def guardar_cita():
        fecha = fecha_var.get()
        motivo = motivo_var.get()
        if not fecha or not motivo:
            messagebox.showwarning("Atención", "Debes ingresar fecha y motivo")
            return
        # Guardar en expediente
        if "Citas" not in expediente:
            expediente["Citas"] = []
        expediente["Citas"].append({"Fecha": fecha, "Motivo": motivo})
        # Refrescar la tabla en expediente_detalle.py
        if refrescar:
            refrescar()
        messagebox.showinfo("Éxito", "Cita registrada correctamente")
        win.destroy()  # Cierra la ventana de nueva cita

    Button(win, text="Guardar cita", width=20, command=guardar_cita).pack(pady=20)

    # Hacer que la ventana aparezca encima de la principal
    win.transient(master)
    win.grab_set()
    win.focus()
