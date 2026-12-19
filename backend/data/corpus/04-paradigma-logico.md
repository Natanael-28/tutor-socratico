---
titulo: Paradigma lógico
paradigma: LOG
---

## Idea central del paradigma lógico

Un programa lógico no describe un procedimiento: describe *qué se sabe* sobre un
dominio mediante hechos y reglas, y deja que el motor de inferencia encuentre las
respuestas. El programador declara relaciones; la búsqueda la hace el sistema.

El cambio de modelo mental es el más grande de los cuatro paradigmas. No se
escribe "recorre la lista y acumula", sino "este es el significado de que una
lista tenga cierta propiedad", y la máquina deduce las soluciones que satisfacen
esa definición.

## Hechos, reglas y consultas

Un **hecho** afirma algo incondicionalmente sobre el dominio: que una persona es
progenitora de otra, que un curso pertenece a un semestre.

Una **regla** afirma algo bajo condiciones. Se lee de derecha a izquierda: la
cabeza es cierta *si* el cuerpo es cierto. La definición de abuelo se expresa
como una regla que encadena dos relaciones de progenitor.

Una **consulta** pregunta si algo se deduce de los hechos y reglas disponibles.
El sistema responde si existe, y con qué valores de las variables, una forma de
satisfacer la consulta.

## Unificación

La **unificación** es el mecanismo central: dados dos términos, busca la
asignación de variables más general que los hace idénticos. No es asignación ni
comparación, es resolver una ecuación entre estructuras.

Una variable unifica con cualquier término. Dos átomos unifican solo si son el
mismo. Dos estructuras compuestas unifican si tienen el mismo functor, la misma
cantidad de argumentos, y sus argumentos unifican entre sí dos a dos.

La consecuencia práctica es que una misma relación sirve en varias direcciones.
Una relación que concatena dos listas puede usarse para unir dos listas
conocidas, para encontrar qué falta para completar una lista, o para enumerar
todas las formas de partirla.

## Resolución y retroceso

Para responder una consulta, el motor busca una cláusula cuya cabeza unifique
con el objetivo y reemplaza ese objetivo por el cuerpo de la cláusula. El
proceso se repite hasta que no quedan objetivos pendientes, lo que constituye
una respuesta.

Cuando un objetivo falla, el motor **retrocede**: deshace la última elección,
libera las variables que había ligado y prueba la siguiente alternativa. Ese
retroceso es lo que permite enumerar todas las soluciones en lugar de una sola.

El orden de las cláusulas y el orden de los objetivos dentro de una regla no
cambian el significado declarativo, pero sí el comportamiento operativo: pueden
convertir una consulta que responde de inmediato en una que no termina.

## Recursión sobre listas

En el paradigma lógico una lista se descompone en cabeza y cola, y las
definiciones recursivas siguen el mismo patrón que en el funcional: un caso para
la lista vacía y otro que relaciona la lista con su cola.

La diferencia es que no se devuelve un valor, se relaciona un argumento adicional
con el resultado. En lugar de una función que recibe una lista y devuelve su
longitud, hay una relación entre una lista y un número que se satisface cuando
ese número es su longitud.

Esa diferencia explica por qué el caso base se escribe como un hecho: no calcula
nada, afirma la relación para la entrada más pequeña.

## El corte y el control de la búsqueda

El **corte** descarta las alternativas pendientes del objetivo actual. Sirve para
evitar que el motor explore ramas que el programador sabe inútiles, y para
expresar que una vez elegida una cláusula no tiene sentido probar las demás.

Es una herramienta operativa, no declarativa: cambia qué encuentra el motor sin
cambiar qué es verdadero según el programa. Un corte mal colocado elimina
soluciones legítimas, y el síntoma típico es una consulta que devuelve una sola
respuesta cuando debería devolver varias.

## Negación por fallo

El paradigma no dispone de negación lógica plena. Lo que ofrece es **negación por
fallo**: se considera falso aquello que no se puede demostrar con los hechos y
reglas disponibles.

Esto equivale a suponer que todo lo relevante está declarado, un supuesto
conocido como mundo cerrado. La diferencia con la negación clásica importa
cuando hay variables sin ligar: negar un objetivo con variables libres no
pregunta "¿existe algo que no cumpla?", sino que falla si encuentra algún caso
que sí cumpla.

## Cuándo es la mejor herramienta

El paradigma encaja cuando el problema es de búsqueda, restricciones o inferencia
sobre relaciones: sistemas expertos, análisis sintáctico, planificación,
verificación de configuraciones y acertijos combinatorios donde enunciar las
reglas es sencillo y encontrar la solución a mano no.

Pierde ventaja cuando el algoritmo eficiente ya se conoce y lo que se necesita es
ejecutarlo, o cuando el rendimiento depende de controlar el orden exacto de las
operaciones.
