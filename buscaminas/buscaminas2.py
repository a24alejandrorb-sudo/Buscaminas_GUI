"""Interfaz gráfica del buscaminas (tkinter). La lógica está en buscaminasmotor."""

import tkinter as tk
from tkinter import messagebox
import buscaminasmotor as bc

# nombre: (filas, columnas, minas)
NIVELES = {
    "Principiante": (9, 9, 10),
    "Intermedio": (16, 16, 40),
    "Experto": (16, 30, 99),
}

# color de cada número
COLORES_NUMEROS = {
    1: "#1746c7", 2: "#1f6f24", 3: "#b71c1c", 4: "#4a148c",
    5: "#7b3f00", 6: "#00695c", 7: "#000000", 8: "#555555",
}
FONDO = "#e4e4e4"
TAM_CASILLA = 32  # píxeles


class BuscaminasUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Buscaminas")
        self.configure(bg=FONDO)
        self.resizable(False, False)

        self.nivel = tk.StringVar(value="Principiante")
        self.casillas = {}  # (fila, columna) -> Button

        # Imagen transparente: permite dar el tamaño de los botones en píxeles
        self._pixel = tk.PhotoImage(width=1, height=1)

        # Datos de la partida (se rellenan en on_nueva_partida)
        self.minas = []
        self.estados = []
        self.referencias = []
        self.filas = 0
        self.columnas = 0
        self.num_minas = 0
        self.terminada = False     # True cuando ganas o pierdes
        self.primer_clic = True    # el primer clic nunca es mina
        self.segundos = 1
        self.reloj = None          # guarda el temporizador para poder pararlo

        self._crear_menu()
        self._crear_cabecera()
        self.tablero = tk.Frame(self, bd=3, relief="sunken")
        self.tablero.pack(padx=20)
        self._crear_selector_nivel()
        self._crear_barra_estado()

        # F2 empieza una partida nueva
        self.bind("<F2>", lambda _e: self.on_nueva_partida())

        self.on_nueva_partida()

    # ---------- construcción de la interfaz ----------

    def _crear_menu(self):
        barra = tk.Menu(self)

        juego = tk.Menu(barra, tearoff=False)
        juego.add_command(label="Nueva partida", accelerator="F2",
                          command=self.on_nueva_partida)
        juego.add_separator()
        juego.add_command(label="Salir", command=self.destroy)

        nivel = tk.Menu(barra, tearoff=False)
        for nombre in NIVELES:
            nivel.add_radiobutton(label=nombre, variable=self.nivel,
                                  value=nombre, command=self.on_cambiar_nivel)

        ayuda = tk.Menu(barra, tearoff=False)
        ayuda.add_command(label="Cómo jugar", command=self.on_ayuda)

        barra.add_cascade(label="Juego", menu=juego)
        barra.add_cascade(label="Nivel", menu=nivel)
        barra.add_cascade(label="Ayuda", menu=ayuda)
        self.config(menu=barra)

    def _crear_cabecera(self):
        cabecera = tk.Frame(self, bg=FONDO, bd=3, relief="sunken",
                            padx=8, pady=6)
        cabecera.pack(fill="x", padx=20, pady=12)
        cabecera.columnconfigure((0, 1, 2), weight=1, uniform="col")

        estilo = dict(font=("Courier New", 22, "bold"), fg="#ff5a4f",
                      bg="#171717", width=3, bd=2, relief="sunken")

        # contador de minas (a la izquierda)
        self.lbl_minas = tk.Label(cabecera, text="000", **estilo)
        self.lbl_minas.grid(row=0, column=0, sticky="w")

        # carita para reiniciar (en el centro)
        self.btn_cara = tk.Canvas(cabecera, width=40, height=40, bg="#d9d9d9",
                                  bd=3, relief="raised", highlightthickness=0,
                                  cursor="hand2")
        self.btn_cara.grid(row=0, column=1)
        self._dibujar_cara("normal")
        self.btn_cara.bind("<Button-1>",
                           lambda _e: self.btn_cara.config(relief="sunken"))
        self.btn_cara.bind("<ButtonRelease-1>", self._soltar_cara)

        # cronómetro (a la derecha)
        self.lbl_tiempo = tk.Label(cabecera, text="000", **estilo)
        self.lbl_tiempo.grid(row=0, column=2, sticky="e")

    def _dibujar_cara(self, tipo):
        """tipo: 'normal', 'ganado' o 'perdido'."""
        c = self.btn_cara
        c.delete("all")  # borramos la cara anterior
        c.create_oval(7, 7, 39, 39, fill="#ffd54a", outline="#222", width=2)

        if tipo == "perdido":
            # ojos en forma de X y boca triste
            for x in (18, 29):
                c.create_line(x - 3, 14, x + 3, 20, width=2)
                c.create_line(x - 3, 20, x + 3, 14, width=2)
            c.create_arc(15, 28, 31, 44, start=20, extent=140,
                         style="arc", width=2)
        elif tipo == "ganado":
            # gafas de sol y sonrisa
            c.create_rectangle(12, 14, 22, 21, fill="#222")
            c.create_rectangle(24, 14, 34, 21, fill="#222")
            c.create_line(22, 16, 24, 16, width=2)
            c.create_arc(15, 17, 31, 33, start=200, extent=140,
                         style="arc", width=2)
        else:
            # cara normal
            c.create_oval(16, 16, 20, 20, fill="#222")
            c.create_oval(27, 16, 31, 20, fill="#222")
            c.create_arc(15, 17, 31, 33, start=200, extent=140,
                         style="arc", width=2)

    def _soltar_cara(self, _evento):
        self.btn_cara.config(relief="raised")
        self.on_nueva_partida()

    def _crear_selector_nivel(self):
        marco = tk.Frame(self, bg=FONDO)
        marco.pack(pady=10)
        for nombre in NIVELES:
            tk.Radiobutton(marco, text=nombre, value=nombre,
                           variable=self.nivel, bg=FONDO,
                           activebackground=FONDO, highlightthickness=0,
                           command=self.on_cambiar_nivel
                           ).pack(side="left", padx=4)

    def _crear_barra_estado(self):
        self.lbl_estado = tk.Label(self, anchor="w", bd=1, relief="sunken",
                                   bg=FONDO, padx=8, pady=3)
        self.lbl_estado.pack(fill="x", side="bottom")

    def crear_tablero(self):
        """(Re)crea la cuadrícula de botones según el nivel seleccionado."""
        for widget in self.tablero.winfo_children():
            widget.destroy()
        self.casillas.clear()

        for f in range(self.filas):
            for c in range(self.columnas):
                boton = tk.Button(
                    self.tablero, image=self._pixel, compound="center",
                    width=TAM_CASILLA - 6, height=TAM_CASILLA - 6,
                    padx=0, pady=0, bd=3, highlightthickness=0,
                    bg="#d9d9d9", font=("Segoe UI", 11, "bold"))
                boton.grid(row=f, column=c)

                # clic izquierdo: abrir casilla
                boton.bind("<ButtonRelease-1>",
                           lambda _e, p=(f, c): self.on_clic_izquierdo(*p))
                # doble clic sobre un número: abrir las casillas de alrededor
                boton.bind("<Double-Button-1>",
                           lambda _e, p=(f, c): self.on_doble_clic(*p))
                # El botón derecho es <Button-2> en macOS
                derecho = ("<Button-2>"
                           if self.tk.call("tk", "windowingsystem") == "aqua"
                           else "<Button-3>")
                boton.bind(derecho,
                           lambda _e, p=(f, c): self.on_clic_derecho(*p))
                self.casillas[f, c] = boton

        self.lbl_estado.config(
            text=f"{self.filas} × {self.columnas} · {self.num_minas} minas · "
                 "Clic der.: marcar · Doble clic en un número: abrir alrededor")

    # ---------- aspecto de las casillas ----------

    def pintar_casilla(self, fila, columna, estado, numero=0):
        """estado: 'oculta', 'bandera', 'duda', 'descubierta', 'mina',
        'explotada' (la mina que pisas) o 'bandera_mal' (bandera sin mina)."""
        boton = self.casillas[fila, columna]
        texto, color, fondo, relieve = "", "#000000", "#d9d9d9", "raised"
        if estado == "bandera":
            texto, color = "⚑", "#c62828"
        elif estado == "duda":
            texto = "?"
        elif estado == "descubierta":
            texto = str(numero) if numero else ""
            color = COLORES_NUMEROS.get(numero, color)
            fondo, relieve = "#ececec", "flat"
        elif estado == "mina":
            texto, fondo, relieve = "✱", "#ef7b72", "flat"
        elif estado == "explotada":
            texto, fondo, relieve = "✱", "#e53935", "flat"
        elif estado == "bandera_mal":
            texto, color = "✘", "#c62828"
        boton.config(text=texto, fg=color, bg=fondo, relief=relieve,
                     activebackground=fondo, activeforeground=color)

    # ---------- contador y cronómetro ----------

    def _actualizar_contador(self):
        """Minas totales menos banderas puestas (puede salir negativo)."""
        banderas = 0
        for fila in self.referencias:
            banderas = banderas + fila.count(1)
        self.lbl_minas.config(text=f"{self.num_minas - banderas:03d}")

    def _tic(self):
        """Suma un segundo cada vez que pasa 1000 ms."""
        self.lbl_tiempo.config(text=f"{min(self.segundos, 999):03d}")
        self.segundos = self.segundos + 1
        self.reloj = self.after(1000, self._tic)

    def _parar_reloj(self):
        if self.reloj is not None:
            self.after_cancel(self.reloj)
            self.reloj = None

    # ---------- lógica de abrir casillas y terminar la partida ----------

    def _abrir(self, fila, columna):
        """Abre una casilla: si es mina pierdes; si no, se abre (y las vecinas si es 0)."""
        if self.minas[fila][columna] == -1:
            self._perder(fila, columna)
            return

        lista = bc.casillas_a_abrir(self.minas, self.estados,
                                    self.referencias, fila, columna)
        for f, c in lista:
            self.estados[f][c] = "descubierta"
            self.referencias[f][c] = 0   # por si tenía un "?"
            self.pintar_casilla(f, c, "descubierta", self.minas[f][c])
        self._actualizar_contador()

    def _comprobar_final(self):
        if not self.terminada and bc.comprobar_victoria(self.minas, self.estados):
            self._ganar()

    def _perder(self, fila_pisada, col_pisada):
        self.terminada = True
        self._parar_reloj()
        for f in range(self.filas):
            for c in range(self.columnas):
                es_mina = self.minas[f][c] == -1
                tiene_bandera = self.referencias[f][c] == 1
                if (f, c) == (fila_pisada, col_pisada):
                    self.pintar_casilla(f, c, "explotada")
                elif es_mina and not tiene_bandera:
                    self.pintar_casilla(f, c, "mina")
                elif tiene_bandera and not es_mina:
                    self.pintar_casilla(f, c, "bandera_mal")
        self._dibujar_cara("perdido")
        self.lbl_estado.config(text="¡Boom! Has perdido. Pulsa la carita o F2 para jugar otra vez.")

    def _ganar(self):
        self.terminada = True
        self._parar_reloj()
        # ponemos bandera en todas las minas
        for f in range(self.filas):
            for c in range(self.columnas):
                if self.minas[f][c] == -1:
                    self.referencias[f][c] = 1
                    self.pintar_casilla(f, c, "bandera")
        self._actualizar_contador()
        self._dibujar_cara("ganado")
        self.lbl_estado.config(text="¡Has ganado! Pulsa la carita o F2 para jugar otra vez.")

    # ---------- eventos ----------

    def on_nueva_partida(self):
        self._parar_reloj()
        self.filas, self.columnas, self.num_minas = NIVELES[self.nivel.get()]
        self.minas, self.estados, self.referencias = bc.get_matrices(
            self.filas, self.columnas, self.num_minas)
        self.terminada = False
        self.primer_clic = True
        self.segundos = 1
        self.lbl_tiempo.config(text="000")
        self._dibujar_cara("normal")
        self.crear_tablero()
        self._actualizar_contador()

    def on_cambiar_nivel(self):
        self.on_nueva_partida()  # cambiar de nivel empieza partida nueva

    def on_clic_izquierdo(self, fila, columna):
        # no hacemos nada si la partida acabó, si ya está abierta o tiene bandera
        if (self.terminada or self.estados[fila][columna] != "oculta"
                or self.referencias[fila][columna] == 1):
            return

        if self.primer_clic:
            self.primer_clic = False
            # el primer clic nunca puede ser una mina
            if self.minas[fila][columna] == -1:
                bc.mover_mina(self.minas, fila, columna)
            self._tic()  # arranca el cronómetro

        self._abrir(fila, columna)
        self._comprobar_final()

    def on_doble_clic(self, fila, columna):
        """Doble clic en un número: si ya tiene sus banderas, abre las demás vecinas."""
        if self.terminada or self.estados[fila][columna] != "descubierta":
            return
        numero = self.minas[fila][columna]
        if numero == 0:
            return

        vecinas = bc.vecinos(self.minas, fila, columna)
        banderas = 0
        for f, c in vecinas:
            if self.referencias[f][c] == 1:
                banderas = banderas + 1
        if banderas != numero:
            return

        for f, c in vecinas:
            if self.estados[f][c] == "oculta" and self.referencias[f][c] != 1:
                self._abrir(f, c)
                if self.terminada:
                    return
        self._comprobar_final()

    def on_clic_derecho(self, fila, columna):
        if self.terminada or self.estados[fila][columna] != "oculta":
            return
        # cada clic cambia: nada -> bandera -> duda -> nada
        if self.referencias[fila][columna] == 0:
            self.pintar_casilla(fila, columna, "bandera")
            self.referencias[fila][columna] = 1
        elif self.referencias[fila][columna] == 1:
            self.pintar_casilla(fila, columna, "duda")
            self.referencias[fila][columna] = 2
        else:
            self.pintar_casilla(fila, columna, "oculta")
            self.referencias[fila][columna] = 0
        self._actualizar_contador()

    def on_ayuda(self):
        messagebox.showinfo(
            "Cómo jugar",
            "Descubre todas las casillas que no tienen mina.\n\n"
            "Clic izquierdo: abrir una casilla.\n"
            "Clic derecho: bandera, luego ?, luego nada.\n"
            "Doble clic en un número: abre las casillas de alrededor "
            "si ya has puesto tantas banderas como indica el número.\n"
            "El primer clic nunca es una mina.\n"
            "Carita o F2: partida nueva.")


if __name__ == "__main__":
    BuscaminasUI().mainloop()