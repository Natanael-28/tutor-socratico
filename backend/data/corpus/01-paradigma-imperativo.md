---
titulo: Paradigma imperativo
paradigma: IMP
---

## Idea central del paradigma imperativo

Un programa imperativo describe *cómo* llegar al resultado: una secuencia de
instrucciones que modifican el estado de la memoria hasta alcanzar la respuesta
buscada. El modelo mental es el de una máquina que ejecuta órdenes una tras
otra, y la unidad básica de trabajo es la asignación.

La consecuencia pedagógica es que para razonar sobre un programa imperativo no
basta con leerlo: hay que seguir mentalmente la evolución del estado paso a
paso. Dos ejecuciones del mismo fragmento pueden dar resultados distintos si el
estado de partida es distinto.

## Estado mutable y efectos secundarios

Una variable imperativa es un nombre para una posición de memoria cuyo contenido
cambia en el tiempo. Cuando una función modifica algo fuera de su propio ámbito
—una variable global, un parámetro por referencia, un archivo— se dice que tiene
un **efecto secundario**.

Los efectos secundarios no son un error: son el mecanismo con el que el
paradigma consigue que las cosas pasen. El problema aparece cuando no están
documentados, porque entonces el comportamiento de una función deja de poder
deducirse de su firma.

Preguntas útiles al revisar código imperativo: ¿qué variables modifica este
bloque? ¿Alguien más depende de ellas? ¿Qué pasaría si dos partes del programa
las tocaran en orden distinto?

## Estructuras de control

El paradigma se construye sobre tres formas de combinar instrucciones:
secuencia, selección e iteración. El teorema de la programación estructurada
establece que esas tres bastan para expresar cualquier algoritmo, lo que explica
por qué el `goto` desapareció de la práctica habitual.

- **Secuencia**: una instrucción después de otra.
- **Selección**: `if`, `else`, `switch`. Divide el flujo según una condición.
- **Iteración**: `while`, `for`, `do-while`. Repite mientras una condición se
  mantenga.

La elección entre `while` y `for` no es estética: `for` conviene cuando el
número de repeticiones se conoce antes de entrar al ciclo, y `while` cuando
depende de algo que ocurre dentro.

## Invariantes de ciclo

Un **invariante de ciclo** es una propiedad que se cumple antes de entrar al
ciclo y sigue cumpliéndose después de cada iteración. Es la herramienta central
para convencerse de que un ciclo hace lo que debe sin ejecutarlo.

Para un ciclo que suma los elementos de un arreglo, el invariante puede
enunciarse así: *al comenzar la iteración i, la variable acumuladora contiene la
suma de los primeros i elementos*. Si el invariante vale al entrar, se preserva
en cada paso y el ciclo termina, entonces al salir la acumuladora contiene la
suma total.

Tres preguntas verifican un ciclo: ¿el invariante vale antes de la primera
iteración? ¿Cada iteración lo preserva? ¿La condición de salida, junto con el
invariante, implica el resultado buscado?

## Errores frecuentes al construir ciclos

El error más común es el **desfase por uno**, en el que el ciclo recorre un
elemento de más o de menos. Suele originarse en confundir el índice del último
elemento con la cantidad de elementos.

El segundo más común es inicializar mal el acumulador. Un acumulador de sumas
empieza en el elemento neutro de la suma, y uno de productos en el neutro del
producto; intercambiarlos produce resultados que parecen aleatorios.

El tercero es modificar dentro del ciclo la variable que controla su
terminación, lo que puede provocar que nunca termine.

## Paso de parámetros

En el paso **por valor** la función recibe una copia del argumento, de modo que
modificarlo no afecta al original. En el paso **por referencia** recibe la
dirección, y cualquier modificación se refleja fuera.

La distinción importa cuando se discute por qué una función "no cambió nada":
muchas veces sí cambió su copia local. En lenguajes como C el paso es siempre
por valor, y el efecto de referencia se consigue pasando punteros de forma
explícita.

## Cuándo es la mejor herramienta

El paradigma imperativo encaja cuando el problema es intrínsecamente secuencial
o cuando el control fino sobre la memoria es parte del objetivo: sistemas
embebidos, controladores de dispositivo, estructuras de datos de bajo nivel y
rutinas donde el rendimiento depende de cómo se recorre la memoria.

Pierde ventaja cuando el problema se expresa mejor como transformación de datos
o cuando la concurrencia es central, porque el estado compartido mutable es
precisamente la fuente de las condiciones de carrera.
