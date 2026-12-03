---
type: project
---
# Alfa

## Deuda técnica

```dataview
TABLE WITHOUT ID file.link AS TD, prioridad AS Prioridad, estado AS Estado, depende-de AS "Depende de"
FROM "proyectos"
WHERE type = "deuda-tecnica" AND project = this.file.link
SORT id ASC
```

## Pendientes

```dataview
TASK FROM "proyectos/alfa" WHERE !completed GROUP BY link(file.link, id + " (" + prioridad + ")")
```

## Notas que me nombran

```dataview
LIST FROM [[alfa]]
```
