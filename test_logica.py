"""Prueba de la lógica del robot sin interfaz gráfica."""

from robot_almacen import (
    ALMACEN,
    INICIO,
    ZONA_ENTREGA,
    PAQUETE,
    VACIO,
    ROBOT,
    DIRECCIONES,
    OBSTACULO,
)
from collections import deque


def buscar_camino(origen, destino, almacen):
    origen_t = tuple(origen)
    destino_t = tuple(destino)
    if origen_t == destino_t:
        return [origen[:]]
    cola = deque([origen_t])
    visitados = {origen_t}
    padres = {origen_t: None}
    while cola:
        actual = cola.popleft()
        if actual == destino_t:
            camino = []
            nodo = actual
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


def buscar_paquete(almacen):
    for fila in range(len(almacen)):
        for col in range(len(almacen[0])):
            if almacen[fila][col] == PAQUETE:
                return [fila, col]
    return None


def simular_entregas():
    almacen = [fila[:] for fila in ALMACEN]
    posicion = INICIO[:]
    if almacen[posicion[0]][posicion[1]] == ROBOT:
        almacen[posicion[0]][posicion[1]] = VACIO
    entregados = 0

    while True:
        paquete = buscar_paquete(almacen)
        if paquete is None:
            break
        camino = buscar_camino(posicion, paquete, almacen)
        assert camino is not None, f"Sin camino al paquete {paquete}"
        posicion = camino[-1][:]
        almacen[paquete[0]][paquete[1]] = VACIO
        camino = buscar_camino(posicion, ZONA_ENTREGA, almacen)
        assert camino is not None, "Sin camino a entrega"
        posicion = camino[-1][:]
        entregados += 1

    assert entregados == 2, f"Se esperaban 2 entregas, hubo {entregados}"
    print(f"✓ Lógica correcta: {entregados} paquetes entregados")


if __name__ == "__main__":
    simular_entregas()
