# Programa_robot

## Cursor Cloud specific instructions

### Project overview
This repository is a small Python project: a warehouse-robot simulator with a
Tkinter GUI.

- `robot_almacen.py` — Tkinter GUI app. The robot uses BFS pathfinding to locate
  packages, avoid obstacles, and carry them to the delivery zone.
- `test_logica.py` — headless logic test (no GUI) that asserts the robot delivers
  all packages.

Note: the `main` branch is currently a placeholder containing only this file /
the README. The runnable code lives on feature branches (e.g. PR #1,
`cursor/robot-almacen-tkinter-fd67`). When that work is merged the files above
will be present on `main`.

### Runtime / dependencies
- Python 3.12 (system `python3`). The project uses only the standard library, so
  there are no `pip` packages to install and no dependency manifest.
- Tkinter requires the `python3-tk` system package. It is preinstalled in the
  Cursor Cloud snapshot; verify with `python3 -c "import tkinter"`.

### Running and testing
- Headless logic test (no display needed): `python3 test_logica.py`.
- GUI app: a display is available at `DISPLAY=:1` in Cursor Cloud, so run
  `DISPLAY=:1 python3 robot_almacen.py`, then click "Iniciar entrega". In a
  truly headless shell, wrap with `xvfb-run -a python3 robot_almacen.py`.

### Gotchas
- The GUI runs the simulation synchronously on the Tk main thread (it calls
  `time.sleep` between steps). The window is unresponsive during a run and the
  grid may appear to jump to the end state rather than animate smoothly — this is
  expected behavior of the current code, not an environment problem.
