---
tags: [proyecto, equipo/backend]
aliases:
  - Home
estado: activo
responsable: "[[Plan]]"
---
# Bienvenida

Texto con **negrita**, *cursiva*, ==resaltado==, ~~tachado~~ y `código`.
Segunda línea del mismo párrafo. %%esto no se ve%%
Link a [[proyectos/alfa/Plan|el plan alfa]], a [[Inicio#Tareas]], a [[Nota que falta]] y a https://example.com.
Etiqueta #importante en el texto y nota al pie[^1].

> [!warning] Cuidado
> Esto es un **aviso** con [[proyectos/beta/Plan]].

> [!info]- Plegado
> Contenido escondido.

> Una cita común.

## Tareas

- [ ] primera tarea
- [x] tarea hecha
- lista normal
    - sub ítem
    - [ ] sub tarea
1. uno
2. dos

| Columna | Enlace | Num |
|:--|:--:|--:|
| a | [[proyectos/alfa/Plan\|alias en tabla]] | 1 |
| b<br>c | `x|y` | 22 |

```python
def hola(nombre):
    return f"hola {nombre}"  # comentario
```

```mermaid
graph TD
  A[Inicio] --> B{Decisión}
  B -->|sí| C[Hacer]
```

```dataview
TABLE estado FROM "proyectos"
```

![[adjuntos/logo.png|200]]

![[proyectos/alfa/Plan#Objetivo]]

<div align="center">html <b>permitido</b></div>
<script>alert("no")</script>

[enlace md](proyectos/alfa/Plan.md) y [roto viejo](viejo/lugar/Plan.md)

[[historias/FE-23-reportes]]

palabra-secreta-del-contenido
