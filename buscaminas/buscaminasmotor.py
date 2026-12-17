"""Motor del buscaminas: aquí está toda la lógica, sin nada de interfaz."""

import random


def crear_matriz(filas, columnas, valor):
    """Crea una lista de listas de filas x columnas con el valor indicado."""
    matriz = []
    for _ in range(filas):
        fila = []
        for _ in range(columnas):
            fila.append(valor)
        matriz.append(fila)
    return matriz


def vecinos(matriz, fila, columna):
    """Devuelve las coordenadas de las casillas que rodean a una casilla
    (hasta 8), sin salirse del tablero."""
    alto = len(matriz)
    ancho = len(matriz[0])
    lista = []
    for f in range(fila - 1, fila + 2):
        for c in range(columna - 1, columna + 2):
            dentro = (0 <= f < alto) and (0 <= c < ancho)
            # la propia casilla no cuenta como vecina
            if dentro and (f != fila or c != columna):
                lista.append((f, c))
    return lista


def colocar_minas(minas, num_minas):
    """Coloca num_minas minas (-1) al azar sin repetir casilla."""
    alto = len(minas)
    ancho = len(minas[0])
    colocadas = 0
    while colocadas < num_minas:
        fila = random.randint(0, alto - 1)
        columna = random.randint(0, ancho - 1)
        if minas[fila][columna] != -1:
            minas[fila][columna] = -1
            colocadas += 1


def mostar_matriz(matriz):
    """Muestra la matriz por consola (solo para depurar)."""
    for i in matriz:
        for j in i:
            if j == -1:
                print("X", end="")
            else:
                print(j, end="")
        print()
    print("-----------------------------")


def mostar_matriz_estados(matriz):
    """Muestra la matriz de estados por consola (solo para depurar)."""
    for i in matriz:
        for j in i:
            if j == "oculta":
                print("-", end="")
            else:
                print("O", end="")
        print()
    print("-----------------------------")


def contar_adyacentes_de_casilla_con_mina(minas, fila, columna):
    """Suma 1 a todas las casillas que rodean a una mina (menos a otras minas)."""
    for f, c in vecinos(minas, fila, columna):
        if minas[f][c] >= 0:
            minas[f][c] = minas[f][c] + 1


def asignar_adyacentes_tablero(minas):
    """Rellena todo el tablero con los números de minas cercanas."""
    for f in range(len(minas)):
        for c in range(len(minas[0])):
            if minas[f][c] == -1:
                contar_adyacentes_de_casilla_con_mina(minas, f, c)


def mover_mina(minas, fila, columna):
    """Quita la mina de una casilla y la pone en otra libre.
    Se usa para que el primer clic nunca sea una mina."""
    alto = len(minas)
    ancho = len(minas[0])

    minas[fila][columna] = 0

    # buscamos otra casilla libre para la mina
    while True:
        f = random.randint(0, alto - 1)
        c = random.randint(0, ancho - 1)
        if (f, c) != (fila, columna) and minas[f][c] != -1:
            minas[f][c] = -1
            break

    # ponemos a 0 todos los números y los volvemos a calcular
    for f in range(alto):
        for c in range(ancho):
            if minas[f][c] != -1:
                minas[f][c] = 0
    asignar_adyacentes_tablero(minas)


def casillas_a_abrir(minas, estados, referencias, fila, columna):
    """Devuelve la lista de casillas que se abren al pulsar una casilla.
    Si la casilla es un 0, se abren también sus vecinas, y así seguido."""
    por_revisar = [(fila, columna)]
    abiertas = []
    while len(por_revisar) > 0:
        f, c = por_revisar.pop()
        # saltamos las ya abiertas, las que tienen bandera y las repetidas
        if estados[f][c] != "oculta" or referencias[f][c] == 1:
            continue
        if (f, c) in abiertas:
            continue
        abiertas.append((f, c))
        # si no hay minas cerca, revisamos también sus vecinas
        if minas[f][c] == 0:
            for vecina in vecinos(minas, f, c):
                por_revisar.append(vecina)
    return abiertas


def comprobar_victoria(minas, estados):
    """Se gana cuando todas las casillas sin mina están descubiertas."""
    for f in range(len(minas)):
        for c in range(len(minas[0])):
            if minas[f][c] != -1 and estados[f][c] != "descubierta":
                return False
    return True


def get_matrices(filas, columnas, num_minas):
    """Crea las 3 matrices de una partida nueva."""
    # minas: -1 si hay mina, o el número de minas alrededor (0-8)
    minas = crear_matriz(filas, columnas, 0)
    colocar_minas(minas, num_minas)
    asignar_adyacentes_tablero(minas)
    # mostar_matriz(minas)  # quita el # para ver el tablero por consola

    # estados: "oculta" o "descubierta"
    estados = crear_matriz(filas, columnas, "oculta")

    # referencias: 0 = nada, 1 = bandera, 2 = duda (?)
    referencias = crear_matriz(filas, columnas, 0)

    return (minas, estados, referencias)