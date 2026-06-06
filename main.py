from tkinter import Tk, Label, Entry, Button
from login import login

root = Tk()
root.title("Login AYUDANTÍA")
root.geometry("250x180")

Label(root, text="Usuario").pack(pady=5)
entry_user = Entry(root)
entry_user.pack()

Label(root, text="Contraseña").pack(pady=5)
entry_pass = Entry(root, show="*")
entry_pass.pack()

Button(
    root,
    text="Ingresar",
    command=lambda: login(root, entry_user, entry_pass)
).pack(pady=15)

root.mainloop()
