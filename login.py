from tkinter import messagebox
from panel_admin import abrir_panel_admin
from panel_secretaria import abrir_panel_secretaria

def limpiar_login(entry_user, entry_pass):
    entry_user.delete(0, "end")
    entry_pass.delete(0, "end")

def login(root, entry_user, entry_pass):
    user = entry_user.get()
    password = entry_pass.get()

    if user == "admin" and password == "1234":
        messagebox.showinfo("Login", "Bienvenido Administrador")
        root.withdraw()
        abrir_panel_admin(root)

    elif user == "secretaria" and password == "1234":
        messagebox.showinfo("Login", "Bienvenida Secretaría")
        root.withdraw()
        abrir_panel_secretaria(root)

    else:
        messagebox.showerror("Error", "Usuario o contraseña incorrectos")
                                                                                        