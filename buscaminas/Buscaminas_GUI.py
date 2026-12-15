import tkinter as tk
from tkinter import messagebox
import random

# Tamaño del tablero y número de minas
FILAS = 8
COLUMNAS = 8
MINAS = 10

ventana = tk.Tk()
ventana.title("Buscaminas")

botones = []
minas = []
descubiertas = []
banderas = 0   # cuántas banderas hay puestas

# Barra de arriba: contador y botón de reiniciar
barra = tk.Frame(ventana)
barra.grid(row=0, column=0, sticky="ew")

contador = tk.Label(barra, text="Minas: " + str(MINAS), font=("Arial", 14))
contador.pack(side="left", padx=10, pady=5)

boton_reiniciar = tk.Button(barra, text="Reiniciar", command=lambda: reiniciar())
boton_reiniciar.pack(side="right", padx=10, pady=5)

# Marco donde va el tablero (se estira con la ventana)
tablero = tk.Frame(ventana)
tablero.grid(row=1, column=0, sticky="nsew")
ventana.rowconfigure(1, weight=1)
ventana.columnconfigure(0, weight=1)


def actualizar_contador():
    contador.config(text="Minas: " + str(MINAS - banderas))


def colocar_minas():
    minas.clear()
    while len(minas) < MINAS:
        posicion = (random.randint(0, FILAS - 1), random.randint(0, COLUMNAS - 1))
        if posicion not in minas:
            minas.append(posicion)


def contar_minas(f, c):
    total = 0
    for i in range(f - 1, f + 2):
        for j in range(c - 1, c + 2):
            if (i, j) in minas:
                total = total + 1
    return total


def descubrir(f, c):
    if f < 0 or f >= FILAS or c < 0 or c >= COLUMNAS:
        return

    if (f, c) in descubiertas or botones[f][c]["text"] == "F":
        return

    descubiertas.append((f, c))
    botones[f][c].config(relief="sunken", bg="white")
    numero = contar_minas(f, c)

    if numero > 0:
        botones[f][c].config(text=numero)
    else:
        for i in range(f - 1, f + 2):
            for j in range(c - 1, c + 2):
                descubrir(i, j)


def pulsar(f, c):
    if botones[f][c]["text"] == "F":
        return

    if (f, c) in minas:
        for (i, j) in minas:
            botones[i][j].config(text="*", bg="red")
        messagebox.showinfo("Fin", "¡Boom! Has perdido")
        reiniciar()
    else:
        descubrir(f, c)
        if len(descubiertas) == FILAS * COLUMNAS - MINAS:
            messagebox.showinfo("Fin", "¡Has ganado!")
            reiniciar()


def bandera(f, c):
    global banderas
    if (f, c) not in descubiertas:
        if botones[f][c]["text"] == "F":
            botones[f][c].config(text="")
            banderas = banderas - 1
        else:
            botones[f][c].config(text="F")
            banderas = banderas + 1
        actualizar_contador()


def crear_tablero():
    # Borramos los botones que hubiera de antes
    for widget in tablero.winfo_children():
        widget.destroy()
    botones.clear()

    for f in range(FILAS):
        fila = []
        for c in range(COLUMNAS):
            boton = tk.Button(tablero, width=3, height=1, font=("Arial", 12, "bold"),
                              command=lambda f=f, c=c: pulsar(f, c))
            # sticky="nsew" hace que el botón rellene todo su hueco
            boton.grid(row=f, column=c, sticky="nsew")
            boton.bind("<Button-3>", lambda evento, f=f, c=c: bandera(f, c))
            fila.append(boton)
        botones.append(fila)

    # weight=1 reparte el espacio sobrante entre todas las filas y columnas
    for f in range(FILAS):
        tablero.rowconfigure(f, weight=1)
    for c in range(COLUMNAS):
        tablero.columnconfigure(c, weight=1)


def reiniciar():
    global banderas
    descubiertas.clear()
    banderas = 0
    colocar_minas()
    crear_tablero()
    actualizar_contador()


# Empezamos la primera partida
reiniciar()

ventana.mainloop()