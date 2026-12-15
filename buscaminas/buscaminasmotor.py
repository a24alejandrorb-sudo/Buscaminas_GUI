import random

ANCHO_TABLERO = 9
ALTO_TABLERO = 9
NUM_MINAS = round(ANCHO_TABLERO * ALTO_TABLERO * 0.15)

def crear_matriz(valor):
    """Crea una lista de listas de ALTO x ANCHO con el valor indicado."""
    matriz = []
    for _ in range(ALTO_TABLERO):
        fila = []
        for _ in range(ANCHO_TABLERO):
            fila.append(valor)
        matriz.append(fila)
    return matriz


def colocar_minas(minas):
    """Coloca NUM_MINAS minas aleatorias sin repetir casilla."""
    colocadas = 0
    while colocadas < NUM_MINAS:
        fila = random.randint(0, ALTO_TABLERO - 1)
        columna = random.randint(0, ANCHO_TABLERO - 1)
        if not minas[fila][columna]:
            minas[fila][columna] = -1
            colocadas += 1


def mostar_matriz(matriz):
    """Mostrar matriz (solo debug)"""
    for i in matriz:
        for j in i:
            if j == -1:
                print("X",end="")
            else:
                print(j,end="")
        print()
    print("-----------------------------")


def mostar_matriz_estados(matriz):
    """Mostrar matriz de estados (solo debug)"""
    for i in matriz:
        for j in i:
            if j == "oculta":
                print("-",end="")
            else:
                print("O",end="")
        print()
    print("-----------------------------")



def contar_adyacentes_de_casilla_con_mina(minas, fila, columna):
    """Cuenta las minas en las 8 casillas que rodean a la casilla."""
    for f in range(fila - 1, fila + 2):
        for c in range(columna - 1, columna + 2):
            # comprueba si la casilla seleccionada (fila,columna) está dentro de la matriz
            dentro = (0 <= f < ALTO_TABLERO) and (0 <= c < ANCHO_TABLERO)
            if dentro and (f != fila or c != columna) and minas[f][c] >= 0:
                minas[f][c] = minas[f][c] + 1



def asignar_adyacentes_tablero(minas):
    """Completar tableron con los números adyacentes"""
    for f in range(ALTO_TABLERO):
        for c in range(ANCHO_TABLERO):
            # contamos adyacentes para casillas con minas
            if minas[f][c] == -1:
                contar_adyacentes_de_casilla_con_mina(minas, f, c)

# número (>=0) / mina (-1)


def get_matrices():
    minas = crear_matriz(0) #matriz minas+números
    colocar_minas(minas)

    print("Matriz con minas")
    #mostar_matriz(minas) # debug (Verificación matriz)
    
    
    print("Matriz con minas + adyancentes")
    asignar_adyacentes_tablero(minas)
    mostar_matriz(minas) # debug (Verificación matriz)


    estados = crear_matriz('oculta') # matriz para oculta/descubierta
    referencias = crear_matriz(0) # matriz para banderas, interrogaciones, nada

    return (minas, estados, referencias)

0,1,2

# 0 => nada
# 1 = > bandera
# 2 => duda
