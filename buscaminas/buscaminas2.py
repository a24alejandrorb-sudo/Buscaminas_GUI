"""Interfaz gráfica de un buscaminas (solo UI, sin lógica de juego)."""

import tkinter as tk
import buscaminasmotor as bc

minas, estados, referencias = bc.get_matrices()

# nombre: (filas, columnas, minas)
NIVELES = {
    "Principiante": (9, 9, 10),
    #"Intermedio": (16, 16, 40),
    #"Experto": (16, 30, 99),
}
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

        self._crear_menu()
        self._crear_cabecera()
        self.tablero = tk.Frame(self, bd=3, relief="sunken")
        self.tablero.pack(padx=20)
        self._crear_selector_nivel()
        self._crear_barra_estado()
        self.crear_tablero()

        self.bind("<F2>", lambda _e: self.on_nueva_partida())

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
        self.lbl_minas = tk.Label(cabecera, text="010", **estilo)
        self.lbl_minas.grid(row=0, column=0, sticky="w")

        self.btn_cara = tk.Canvas(cabecera, width=40, height=40, bg="#d9d9d9",
                                  bd=3, relief="raised", highlightthickness=0,
                                  cursor="hand2")
        self.btn_cara.grid(row=0, column=1)
        self._dibujar_cara()
        self.btn_cara.bind("<Button-1>",
                           lambda _e: self.btn_cara.config(relief="sunken"))
        self.btn_cara.bind("<ButtonRelease-1>", self._soltar_cara)

        self.lbl_tiempo = tk.Label(cabecera, text="000", **estilo)
        self.lbl_tiempo.grid(row=0, column=2, sticky="e")

    def _dibujar_cara(self):
        c = self.btn_cara  # el área útil empieza en (3, 3) por el borde
        c.create_oval(7, 7, 39, 39, fill="#ffd54a", outline="#222", width=2)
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
        """(Re)crea la cuadrícula según el nivel seleccionado."""
        for widget in self.tablero.winfo_children():
            widget.destroy()
        self.casillas.clear()

        filas, columnas, minas = NIVELES[self.nivel.get()]
        for f in range(filas):
            for c in range(columnas):
                boton = tk.Button(
                    self.tablero, image=self._pixel, compound="center",
                    width=TAM_CASILLA - 6, height=TAM_CASILLA - 6,
                    padx=0, pady=0, bd=3, highlightthickness=0,
                    bg="#d9d9d9", font=("Segoe UI", 11, "bold"))
                boton.grid(row=f, column=c)
                boton.bind("<ButtonRelease-1>",
                           lambda _e, p=(f, c): self.on_clic_izquierdo(*p))
                # El botón derecho es <Button-2> en macOS
                derecho = ("<Button-2>"
                           if self.tk.call("tk", "windowingsystem") == "aqua"
                           else "<Button-3>")
                boton.bind(derecho,
                           lambda _e, p=(f, c): self.on_clic_derecho(*p))
                self.casillas[f, c] = boton

        self.lbl_minas.config(text=f"{minas:03d}")
        self.lbl_estado.config(
            text=f"{filas} × {columnas} · {minas} minas · "
                 "Clic der.: marcar")

    # ---------- aspecto de las casillas ----------

    def pintar_casilla(self, fila, columna, estado, numero=0):
        """estado: 'oculta', 'bandera', 'duda', 'descubierta' o 'mina'."""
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
        boton.config(text=texto, fg=color, bg=fondo, relief=relieve,
                     activebackground=fondo, activeforeground=color)

    # ---------- eventos: aquí va la lógica del juego ----------

    def on_nueva_partida(self):
        pass

    def on_cambiar_nivel(self):
        self.crear_tablero()  # solo afecta a la interfaz

    def on_clic_izquierdo(self, fila, columna):
        casilla = minas[fila][columna]
        estados [fila][columna] = "descubierta"
        if casilla == -1:
            print("mina")
            self.pintar_casilla(fila, columna,"mina")
            
        elif casilla == 0:
            print("no mina")
            self.pintar_casilla(fila,columna,"descubierta")
        else:
            self.pintar_casilla(fila,columna,"descubierta",casilla)

    def on_clic_derecho(self, fila, columna):
        if estados[fila][columna] != 'oculta':
            return
        print(fila, columna)
        if referencias[fila][columna] == 0:
            self.pintar_casilla(fila,columna,"bandera")
            referencias[fila][columna] = 1
        elif referencias[fila][columna] == 1:
            self.pintar_casilla(fila,columna,"duda")
            referencias[fila][columna] = 2
        elif referencias[fila][columna] == 2:
            self.pintar_casilla(fila,columna,"oculta")
            referencias[fila][columna] = 0

    def on_ayuda(self):
        pass


if __name__ == "__main__":
    BuscaminasUI().mainloop()