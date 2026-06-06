# turnos_secretaria.py corregido
from tkinter import Toplevel, Label, Entry, Button, Listbox, END, messagebox
import datos_turnos

def abrir_turnos_secretaria(root):
    win = Toplevel(root)
    win.title("Turnos - Secretaría")
    win.geometry("720x720")                 

    Label(win, text="Registro de Ciudadanos", font=("Arial", 13, "bold")).pack(pady=10)

    # Entradas
    Label(win, text="Nombre del ciudadano").pack()
    entry_nombre = Entry(win)
    entry_nombre.pack()

    Label(win, text="Motivo de visita").pack()
    entry_motivo = Entry(win)
    entry_motivo.pack()

    # Lista de turnos
    Label(win, text="Fila actual").pack(pady=5)
    lista = Listbox(win, width=60, height=15) # Aumentamos altura para ver a varios
    lista.pack(pady=10)

    # Función para actualizar lista
    def refrescar_lista(): 
        # Si la ventana se cerró, dejamos de refrescar
        if not win.winfo_exists():
            return
            
        lista.delete(0, END)
        for i, t in enumerate(datos_turnos.cola_turnos, start=1):
            estado = t.get("estado", "esperando")
            lista.insert(END, f"{i}. {t['nombre']} - {t['motivo']} [{estado}]")
        
        # Esto hace que se sincronice con lo que haga el Admin cada 2 segundos
        win.after(2000, refrescar_lista)

    # Función para registrar turno
    def registrar_turno():
        nombre = entry_nombre.get().strip()
        motivo = entry_motivo.get().strip()
        
        if nombre and motivo:
            # Agregamos como diccionario
            nuevo_ciudadano = {
                "nombre": nombre, 
                "motivo": motivo, 
                "estado": "esperando"
            }
            datos_turnos.cola_turnos.append(nuevo_ciudadano)
            
            # Limpiamos campos
            entry_nombre.delete(0, END)
            entry_motivo.delete(0, END)
            
            # FORZAMOS el refresco inmediato para ver al nuevo anotado
            refrescar_lista() 
            
            print(f"DEBUG: Cola actual -> {datos_turnos.cola_turnos}") # Para que veas en consola cuántos hay
        else:
            messagebox.showwarning("Aviso", "Ingrese nombre y motivo")

    def limpiar_fila():
        if messagebox.askyesno("Confirmar", "¿Desea borrar todos los turnos?"):
            datos_turnos.cola_turnos.clear()
            refrescar_lista()

    # Botones
    Button(win, text="Registrar turno", width=20, bg="lightgreen", command=registrar_turno).pack(pady=5)
    Button(win, text="Borrar fila", width=20, command=limpiar_fila).pack(pady=5)
    Button(win, text="Atrás", width=20, command=win.destroy).pack(pady=5)

    # Iniciamos el primer refresco
    refrescar_lista()