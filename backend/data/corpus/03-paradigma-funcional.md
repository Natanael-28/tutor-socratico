---
titulo: Paradigma funcional
paradigma: FN
---

## Idea central del paradigma funcional

Un programa funcional describe *qué* es el resultado en términos de la
composición de funciones, no qué pasos sigue la máquina. El cálculo avanza
evaluando expresiones y sustituyendo, no modificando posiciones de memoria.

El cambio de modelo mental respecto al imperativo es que desaparece la noción de
"el valor actual de x". Una vez que un nombre está ligado a un valor, ese enlace
no cambia, y razonar sobre el programa se parece más a razonar sobre ecuaciones
que a simular una máquina.

## Inmutabilidad

En el paradigma funcional los datos no se modifican: se construyen datos nuevos a
partir de los existentes. Agregar un elemento a una lista no altera la lista
original, devuelve otra lista.

Esto parece costoso y a veces lo es, pero compra tres cosas. El código se puede
leer sin seguir una línea temporal. Las estructuras se pueden compartir entre
partes del programa sin riesgo de que una modifique lo que otra está usando. Y
la concurrencia deja de necesitar bloqueos sobre los datos, porque no hay nada
que proteger de escrituras simultáneas.

## Transparencia referencial y funciones puras

Una función es **pura** cuando su resultado depende únicamente de sus argumentos
y no produce efectos observables fuera de sí misma. Dos llamadas con los mismos
argumentos devuelven siempre lo mismo.

De ahí se sigue la **transparencia referencial**: una expresión puede
reemplazarse por su valor sin cambiar el significado del programa. Esa propiedad
es la que habilita razonamiento ecuacional, memoización y reordenamiento de
evaluaciones por parte del compilador.

Una función que lee la hora del sistema, escribe en un archivo o consulta una
base de datos no es pura. Los lenguajes funcionales no prohíben esas
operaciones: las separan del resto para que el núcleo del programa siga siendo
razonable.

## Recursión y casos base

Sin ciclos imperativos, la repetición se expresa por recursión. Una función
recursiva bien formada tiene dos partes: uno o más **casos base** que se
resuelven sin volver a llamarse, y uno o más **casos recursivos** que reducen el
problema hacia un caso base.

El caso base no es un detalle de borde: determina el valor de toda la cadena de
llamadas. En una suma sobre listas el caso base es la lista vacía y su valor es
el elemento neutro de la suma. Si ese valor está mal, el resultado estará
desplazado para toda entrada no vacía, y el error no se manifiesta como una
excepción sino como un número silenciosamente incorrecto.

Dos preguntas verifican una recursión: ¿el caso base devuelve el valor correcto
para la entrada más pequeña posible? ¿Cada llamada recursiva se acerca al caso
base?

## Recursión de cola

Una llamada recursiva está **en posición de cola** cuando es lo último que hace
la función, sin operaciones pendientes sobre su resultado. En ese caso el
compilador puede reutilizar el marco de pila en lugar de apilar uno nuevo, y la
recursión se ejecuta en espacio constante.

La transformación habitual consiste en introducir un parámetro acumulador que
transporta el resultado parcial. La versión que calcula `x + suma(resto)` no es
de cola, porque la suma queda pendiente; la versión que calcula
`suma(resto, acumulado + x)` sí lo es.

## Funciones de orden superior

Una función de **orden superior** recibe funciones como argumento o devuelve una
función. Son la herramienta con la que el paradigma abstrae patrones de
recorrido que en el imperativo se escriben a mano una y otra vez.

- **map** aplica una función a cada elemento y devuelve una colección del mismo
  tamaño.
- **filter** conserva los elementos que cumplen un predicado.
- **fold** (o *reduce*) colapsa una colección en un único valor combinando sus
  elementos con una operación y un valor inicial.

Identificar cuál de los tres corresponde a un problema es la decisión de diseño
más frecuente del paradigma: si la salida tiene el mismo tamaño que la entrada
es `map`, si es un subconjunto es `filter`, y si es un único valor agregado es
`fold`.

## Composición y currificación

Componer funciones significa encadenarlas de modo que la salida de una sea la
entrada de la siguiente, construyendo transformaciones complejas a partir de
piezas pequeñas y verificables por separado.

La **currificación** convierte una función de varios argumentos en una cadena de
funciones de un argumento. Permite aplicar parcialmente: fijar algunos
argumentos y obtener una función especializada que se puede pasar a `map` o
`filter` sin escribir una función anónima.

## Evaluación perezosa

Bajo **evaluación perezosa** una expresión no se calcula hasta que su valor se
necesita. Esto permite definir estructuras infinitas, como la lista de todos los
números naturales, y trabajar con los primeros elementos sin que el programa se
cuelgue.

El costo es que el momento de evaluación deja de ser evidente al leer el código,
lo que complica razonar sobre el consumo de memoria. Un acumulador perezoso
puede ir reteniendo cálculos sin resolver hasta agotar la memoria disponible.

## Cuándo es la mejor herramienta

El paradigma encaja cuando el problema es una transformación de datos, cuando la
corrección importa más que el control de la memoria, y cuando hay concurrencia
sin estado compartido: procesamiento de colecciones, compiladores e intérpretes,
análisis de datos y sistemas distribuidos.

Pierde ventaja cuando el control fino sobre la representación en memoria es
parte del requisito, o cuando el dominio es intrínsecamente un conjunto de
entidades con identidad y estado que evoluciona.
