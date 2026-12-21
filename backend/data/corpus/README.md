# Corpus del curso

Material de referencia que el tutor consulta antes de formular sus preguntas.
Cada documento se trocea por secciones y se indexa en el almacén vectorial con
`python backend/scripts/indexar_corpus.py`.

## Qué contiene

Los cuatro documentos de este directorio son **apuntes base** de los paradigmas
del curso, escritos para que el pipeline de recuperación tenga material real con
el cual trabajar desde la primera ejecución. Están pensados para ser
reemplazados o ampliados con las notas, diapositivas y guías de laboratorio del
docente del curso.

## Formato esperado

Markdown con un bloque de metadatos al inicio y secciones de nivel `##`:

```markdown
---
titulo: Nombre del documento
paradigma: FN
---

## Primera sección

Contenido de la sección.
```

El campo `paradigma` admite `IMP`, `OO`, `FN`, `LOG` o `GEN` para material
transversal. Cada sección `##` se convierte en una unidad de recuperación
independiente, así que conviene que cada una desarrolle una sola idea.

## Al agregar material

Reindexe después de cada cambio:

```bash
python backend/scripts/indexar_corpus.py
```

El indexador solo recalcula los documentos cuyo contenido cambió, así que
agregar un archivo nuevo no vuelve a consumir cuota por los anteriores.
