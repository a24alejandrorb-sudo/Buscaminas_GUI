import tkinter as tk              # librería para la interfaz gráfica
from tkinter import messagebox    # para mostrar ventanas de aviso
import random                     # para colocar las minas al azar

# Tamaño del tablero y número de minas
FILAS = 8
COLUMNAS = 8
MINAS = 10

# Creamos la ventana principal y le ponemos título
ventana = tk.Tk()
ventana.title("Buscaminas")

botones = []        # guarda los botones del tablero
minas = []          # guarda las posiciones de las minas
descubiertas = []   # guarda las casillas ya abiertas

# Colocamos las minas en posiciones al azar, sin repetir
while len(minas) < MINAS:
    posicion = (random.randint(0, FILAS - 1), random.randint(0, COLUMNAS - 1))
    if posicion not in minas:
        minas.append(posicion)


# Cuenta cuántas minas hay alrededor de una casilla
def contar_minas(f, c):
    total = 0
    for i in range(f - 1, f + 2):          # fila de arriba, actual y de abajo
        for j in range(c - 1, c + 2):      # columna izquierda, actual y derecha
            if (i, j) in minas:
                total = total + 1
    return total


# Abre una casilla que no tiene mina
def descubrir(f, c):
    # Si está fuera del tablero, no hacemos nada
    if f < 0 or f >= FILAS or c < 0 or c >= COLUMNAS:
        return

    # Si ya está abierta o tiene bandera, tampoco
    if (f, c) in descubiertas or botones[f][c]["text"] == "F":
        return

    descubiertas.append((f, c))                        # la marcamos como abierta
    botones[f][c].config(relief="sunken", bg="white")  # cambiamos su aspecto
    numero = contar_minas(f, c)

    if numero > 0:
        botones[f][c].config(text=numero)   # mostramos las minas cercanas
    else:
        # Si no hay minas cerca, abrimos también las casillas vecinas
        for i in range(f - 1, f + 2):
            for j in range(c - 1, c + 2):
                descubrir(i, j)


# Se ejecuta al hacer clic izquierdo
def pulsar(f, c):
    # Una casilla con bandera no se puede pulsar
    if botones[f][c]["text"] == "F":
        return

    if (f, c) in minas:
        # Has pisado una mina: se muestran todas y termina el juego
        for (i, j) in minas:
            botones[i][j].config(text="*", bg="red")
        messagebox.showinfo("Fin", "¡Boom! Has perdido")
        ventana.destroy()
    else:
        descubrir(f, c)
        # Ganas si abres todas las casillas sin mina
        if len(descubiertas) == FILAS * COLUMNAS - MINAS:
            messagebox.showinfo("Fin", "¡Has ganado!")
            ventana.destroy()


# Se ejecuta al hacer clic derecho: pone o quita una bandera
def bandera(f, c):
    if (f, c) not in descubiertas:
        if botones[f][c]["text"] == "F":
            botones[f][c].config(text="")
        else:
            botones[f][c].config(text="F")


# Creamos el tablero de botones
for f in range(FILAS):
    fila = []
    for c in range(COLUMNAS):
        # lambda permite enviar la fila y columna de cada botón a la función
        boton = tk.Button(ventana, width=3, height=1,
                          command=lambda f=f, c=c: pulsar(f, c))
        boton.grid(row=f, column=c)   # lo colocamos en la cuadrícula
        # <Button-3> es el clic derecho
        boton.bind("<Button-3>", lambda evento, f=f, c=c: bandera(f, c))
        fila.append(boton)
    botones.append(fila)

# Mantiene la ventana abierta
ventana.mainloop()