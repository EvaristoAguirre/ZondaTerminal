"""Orquesta: tus proyectos, cada uno con sus terminales y su agente de código (Claude Code,
Codex o Gemini CLI), en una sola ventana.

La sesión se guarda sola. Al volver a abrir (aunque hayas apagado la PC), cada proyecto
vuelve con sus paneles, cada agente retoma su conversación y cada terminal vuelve a su
carpeta con lo que tenía en pantalla.

Tareas: en un proyecto git, cada tarea es un `git worktree` con su propia rama, su agente
y su terminal. Así varios agentes trabajan a la vez sin pisarse. Cuando una tarea está
lista, se fusiona en la rama base y se borra.

Datos en ~/.config/orquesta/ (o $ORQUESTA_DIR):
  proyectos.json   proyectos y sus tareas (compartido con el comando `orq`)
  sesion.json      lo que tenías abierto: paneles, carpetas, conversaciones de los agentes
  scroll/          lo que había en pantalla en cada terminal
  eventos/         lo que reporta cada agente (trabajando, te espera, pide permiso)
Las carpetas de las tareas van en ~/orquesta-tareas/<proyecto>/<tarea> (o $ORQUESTA_TAREAS).
"""

__version__ = "0.5.0"
