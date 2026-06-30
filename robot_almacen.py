"""
Simulador de robot en almacén.
El robot localiza paquetes, evita obstáculos y los transporta a la zona de entrega.
Interfaz gráfica con tkinter y panel de consola integrado.
"""

from collections import deque
import time

try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext

    TKINTER_DISPONIBLE = True
except ImportError:
    TKINTER_DISPONIBLE = False

# Constantes del almacén
VACIO = 0
OBSTACULO = 1
ROBOT = 2
PAQUETE = 3
ZONA_ENTREGA_CELDA = 4

ALMACEN = [
    [0, 0, 0, 1, 0],
    [0, 2, 0, 1, 3],
    [0, 0, 0, 0, 3],  # Segundo paquete para demostrar entregas múltiples
    [1, 1, 0, 1, 0],
    [0, 0, 0, 0, 4],
]

INICIO = [1, 1]
ZONA_ENTREGA = [4, 4]

DIRECCIONES = [(-1, 0), (1, 0), (0, -1), (0, 1)]


class RobotAlmacen:
    """Controla la lógica del robot y la visualización en tkinter."""

    def __init__(self, root: "tk.Tk"):
        self.root = root
        self.root.title("Robot en Almacén")
        self.root.geometry("720x620")
        self.root.resizable(False, False)

        self.almacen = [fila[:] for fila in ALMACEN]
        self.posicion_robot = INICIO[:]
        self.zona_entrega = ZONA_ENTREGA[:]
        self.llevando_paquete = False
        self.ejecutando = False
        self.tamano_celda = 80

        # El robot se rastrea por coordenadas; la celda inicial queda vacía en el mapa
        if self.almacen[self.posicion_robot[0]][self.posicion_robot[1]] == ROBOT:
            self.almacen[self.posicion_robot[0]][self.posicion_robot[1]] = VACIO

        self._crear_interfaz()
        self._log("Sistema iniciado. Presione 'Iniciar entrega' para comenzar.")
        self._actualizar_canvas()

    def _crear_interfaz(self) -> None:
        marco_principal = ttk.Frame(self.root, padding=10)
        marco_principal.pack(fill=tk.BOTH, expand=True)

        marco_superior = ttk.Frame(marco_principal)
        marco_superior.pack(fill=tk.X)

        titulo = ttk.Label(
            marco_superior,
            text="Simulador de Robot en Almacén",
            font=("Helvetica", 14, "bold"),
        )
        titulo.pack(side=tk.LEFT)

        self.btn_iniciar = ttk.Button(
            marco_superior,
            text="Iniciar entrega",
            command=self._iniciar_simulacion,
        )
        self.btn_iniciar.pack(side=tk.RIGHT, padx=5)

        self.btn_reiniciar = ttk.Button(
            marco_superior,
            text="Reiniciar",
            command=self._reiniciar,
        )
        self.btn_reiniciar.pack(side=tk.RIGHT)

        marco_central = ttk.Frame(marco_principal)
        marco_central.pack(fill=tk.BOTH, expand=True, pady=10)

        self.canvas = tk.Canvas(
            marco_central,
            width=len(self.almacen[0]) * self.tamano_celda,
            height=len(self.almacen) * self.tamano_celda,
            bg="white",
            highlightthickness=1,
            highlightbackground="#cccccc",
        )
        self.canvas.pack(side=tk.LEFT, padx=(0, 10))

        marco_leyenda = ttk.LabelFrame(marco_central, text="Leyenda", padding=8)
        marco_leyenda.pack(side=tk.LEFT, fill=tk.Y)

        leyendas = [
            ("Espacio vacío", "#f5f5f5"),
            ("Obstáculo", "#555555"),
            ("Robot", "#2196F3"),
            ("Paquete", "#FF9800"),
            ("Zona de entrega", "#4CAF50"),
        ]
        for texto, color in leyendas:
            fila = ttk.Frame(marco_leyenda)
            fila.pack(anchor=tk.W, pady=2)
            tk.Canvas(fila, width=16, height=16, bg=color, highlightthickness=1).pack(
                side=tk.LEFT, padx=(0, 6)
            )
            ttk.Label(fila, text=texto).pack(side=tk.LEFT)

        marco_consola = ttk.LabelFrame(marco_principal, text="Consola", padding=5)
        marco_consola.pack(fill=tk.BOTH, expand=True)

        self.consola = scrolledtext.ScrolledText(
            marco_consola,
            height=10,
            font=("Courier", 10),
            state=tk.DISABLED,
            wrap=tk.WORD,
        )
        self.consola.pack(fill=tk.BOTH, expand=True)

    def _log(self, mensaje: str) -> None:
        """Escribe un mensaje en el panel de consola."""
        self.consola.config(state=tk.NORMAL)
        self.consola.insert(tk.END, f"{mensaje}\n")
        self.consola.see(tk.END)
        self.consola.config(state=tk.DISABLED)
        self.root.update_idletasks()

    def _celda_es_transitable(self, fila: int, col: int) -> bool:
        if not (0 <= fila < len(self.almacen) and 0 <= col < len(self.almacen[0])):
            return False
        valor = self.almacen[fila][col]
        return valor != OBSTACULO

    def buscar_camino(
        self, origen: list[int], destino: list[int], almacen: list[list[int]]
    ) -> list[list[int]] | None:
        """
        Busca un camino desde origen hasta destino usando BFS.
        Retorna la lista de posiciones del camino o None si no existe.
        """
        origen_t = tuple(origen)
        destino_t = tuple(destino)

        if origen_t == destino_t:
            return [origen[:]]

        cola: deque[tuple[int, int]] = deque([origen_t])
        visitados: set[tuple[int, int]] = {origen_t}
        padres: dict[tuple[int, int], tuple[int, int] | None] = {origen_t: None}

        while cola:
            actual = cola.popleft()

            if actual == destino_t:
                camino: list[list[int]] = []
                nodo: tuple[int, int] | None = actual
                while nodo is not None:
                    camino.append([nodo[0], nodo[1]])
                    nodo = padres[nodo]
                camino.reverse()
                return camino

            fila, col = actual
            for df, dc in DIRECCIONES:
                nf, nc = fila + df, col + dc
                vecino = (nf, nc)

                if vecino in visitados:
                    continue
                if not (0 <= nf < len(almacen) and 0 <= nc < len(almacen[0])):
                    continue
                if almacen[nf][nc] == OBSTACULO:
                    continue

                visitados.add(vecino)
                padres[vecino] = actual
                cola.append(vecino)

        return None

    def buscar_paquete(self, almacen: list[list[int]]) -> list[int] | None:
        """Identifica la posición del primer paquete encontrado en el almacén."""
        for fila in range(len(almacen)):
            for col in range(len(almacen[0])):
                if almacen[fila][col] == PAQUETE:
                    return [fila, col]
        return None

    def mover_robot(self, camino: list[list[int]]) -> None:
        """Mueve el robot paso a paso siguiendo el camino indicado."""
        for paso in camino[1:]:
            self.posicion_robot = paso[:]
            self._log(f"  → Robot se mueve a [{paso[0]}, {paso[1]}]")
            self._actualizar_canvas()
            time.sleep(0.4)

    def recoger_paquete(self, posicion_paquete: list[int]) -> None:
        """Recoge el paquete en la posición actual del robot."""
        fila, col = posicion_paquete
        self.almacen[fila][col] = VACIO
        self.llevando_paquete = True
        self._log(f"  ✓ Paquete recogido en [{fila}, {col}]")
        self._actualizar_canvas()

    def dejar_paquete(self) -> None:
        """Deposita el paquete en la zona de entrega."""
        fila, col = self.posicion_robot
        self.llevando_paquete = False
        self._log(f"  ✓ Paquete entregado en zona [{fila}, {col}]")
        self._actualizar_canvas()

    def principal(self) -> str:
        """
        Función principal: busca paquetes, los recoge y los entrega
        repitiendo el proceso mientras existan paquetes.
        """
        paquetes_entregados = 0

        while True:
            paquete = self.buscar_paquete(self.almacen)

            if paquete is None:
                if paquetes_entregados == 0:
                    self._log("No hay más paquetes.")
                    return "No hay más paquetes"
                self._log("Todos los paquetes han sido entregados.")
                return "Todos los paquetes han sido entregados"

            self._log(f"\n--- Paquete encontrado en [{paquete[0]}, {paquete[1]}] ---")

            origen = self.posicion_robot[:]
            camino_paquete = self.buscar_camino(origen, paquete, self.almacen)

            if camino_paquete is None:
                self._log("No se pudo encontrar el camino al paquete.")
                return "No se pudo encontrar el camino al paquete"

            self._log(f"Camino al paquete ({len(camino_paquete) - 1} pasos):")
            self.mover_robot(camino_paquete)
            self.recoger_paquete(paquete)

            camino_entrega = self.buscar_camino(
                self.posicion_robot[:], self.zona_entrega, self.almacen
            )

            if camino_entrega is None:
                self._log("No se pudo encontrar el camino a la zona de entrega.")
                return "No se pudo encontrar el camino a la zona de entrega"

            self._log(
                f"Camino a zona de entrega ({len(camino_entrega) - 1} pasos):"
            )
            self.mover_robot(camino_entrega)
            self.dejar_paquete()
            paquetes_entregados += 1

    def _actualizar_canvas(self) -> None:
        """Dibuja la cuadrícula del almacén en el canvas."""
        self.canvas.delete("all")
        colores = {
            VACIO: "#f5f5f5",
            OBSTACULO: "#555555",
            ROBOT: "#2196F3",
            PAQUETE: "#FF9800",
            ZONA_ENTREGA_CELDA: "#4CAF50",
        }
        simbolos = {
            ROBOT: "🤖",
            PAQUETE: "📦",
            ZONA_ENTREGA_CELDA: "🏁",
            OBSTACULO: "█",
        }

        for fila in range(len(self.almacen)):
            for col in range(len(self.almacen[0])):
                x1 = col * self.tamano_celda
                y1 = fila * self.tamano_celda
                x2 = x1 + self.tamano_celda
                y2 = y1 + self.tamano_celda

                valor = self.almacen[fila][col]
                color = colores.get(valor, "#ffffff")
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#999999")

                simbolo = simbolos.get(valor, "")
                if simbolo:
                    self.canvas.create_text(
                        (x1 + x2) / 2,
                        (y1 + y2) / 2,
                        text=simbolo,
                        font=("Helvetica", 22),
                    )

        rf, rc = self.posicion_robot
        rx1 = rc * self.tamano_celda
        ry1 = rf * self.tamano_celda
        rx2 = rx1 + self.tamano_celda
        ry2 = ry1 + self.tamano_celda
        self.canvas.create_rectangle(rx1, ry1, rx2, ry2, fill="#2196F3", outline="#1565C0", width=2)
        self.canvas.create_text(
            (rx1 + rx2) / 2,
            (ry1 + ry2) / 2,
            text="🤖",
            font=("Helvetica", 22),
        )
        if self.llevando_paquete:
            self.canvas.create_text(
                (rx1 + rx2) / 2 + 18,
                (ry1 + ry2) / 2 - 12,
                text="📦",
                font=("Helvetica", 14),
            )

        self.root.update_idletasks()

    def _iniciar_simulacion(self) -> None:
        if self.ejecutando:
            return
        self.ejecutando = True
        self.btn_iniciar.config(state=tk.DISABLED)
        self._log("\n=== Iniciando proceso de entrega ===")
        resultado = self.principal()
        self._log(f"\nResultado: {resultado}")
        self.ejecutando = False
        self.btn_iniciar.config(state=tk.NORMAL)

    def _reiniciar(self) -> None:
        self.almacen = [fila[:] for fila in ALMACEN]
        self.posicion_robot = INICIO[:]
        if self.almacen[self.posicion_robot[0]][self.posicion_robot[1]] == ROBOT:
            self.almacen[self.posicion_robot[0]][self.posicion_robot[1]] = VACIO
        self.llevando_paquete = False
        self.ejecutando = False
        self.btn_iniciar.config(state=tk.NORMAL)
        self.consola.config(state=tk.NORMAL)
        self.consola.delete("1.0", tk.END)
        self.consola.config(state=tk.DISABLED)
        self._log("Almacén reiniciado.")
        self._actualizar_canvas()


def main() -> None:
    if not TKINTER_DISPONIBLE:
        print("Error: tkinter no está instalado.")
        print("En Linux instale con: sudo apt install python3-tk")
        return
    root = tk.Tk()
    RobotAlmacen(root)
    root.mainloop()


if __name__ == "__main__":
    main()
