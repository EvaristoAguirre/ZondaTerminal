# Panel

## Por proyecto

```dataview
TABLE length(rows) AS "TD", length(filter(rows, (r) => r.estado != "resuelta")) AS "Abiertas"
FROM "proyectos" WHERE type = "deuda-tecnica"
GROUP BY project SORT length(rows) DESC
```

## Por fecha

```dataview
TABLE WITHOUT ID file.link AS TD, dateformat(fecha, "dd/MM/yyyy") AS Fecha, string(project) + " · " + estado AS Resumen
FROM "proyectos/alfa/td" SORT fecha DESC LIMIT 1
```

## Rota

```dataview
TABLE estado FROM "proyectos" WHERE type = 
```
