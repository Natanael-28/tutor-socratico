---
titulo: Paradigma orientado a objetos
paradigma: OO
---

## Idea central del paradigma orientado a objetos

El paradigma orientado a objetos organiza el programa alrededor de entidades que
agrupan datos y el comportamiento que opera sobre esos datos. En lugar de
procedimientos que reciben estructuras pasivas, hay objetos que reciben mensajes
y deciden cómo responder.

El cambio de modelo mental respecto al imperativo es la pregunta inicial: no
"¿qué pasos sigo?", sino "¿qué entidades participan y de qué es responsable cada
una?".

## Encapsulamiento

Encapsular es ocultar la representación interna de un objeto y exponer solo las
operaciones que tienen sentido sobre él. Los modificadores de acceso
(`private`, `protected`, `public`) son el mecanismo, no el objetivo.

El objetivo es poder cambiar la implementación sin romper a quien usa la clase.
Una clase que expone todos sus atributos como públicos y añade un *getter* y un
*setter* por cada uno no está encapsulando: está escribiendo una estructura con
más líneas.

La pregunta que distingue un buen encapsulamiento: si mañana cambia la forma
interna de guardar los datos, ¿cuánto código ajeno hay que tocar?

## Abstracción y responsabilidad

Una clase bien definida tiene una responsabilidad que se puede enunciar en una
frase sin usar la palabra "y". Cuando el enunciado necesita una conjunción, lo
más probable es que haya dos clases mezcladas.

La abstracción consiste en decidir qué detalles son relevantes para el problema
y cuáles son ruido. Un mismo objeto del mundo real admite modelos distintos
según el programa: un estudiante en un sistema de notas y un estudiante en un
sistema de transporte comparten el nombre y poco más.

## Herencia

La herencia permite definir una clase a partir de otra, heredando su estado y
comportamiento. Expresa una relación "es un": si `Círculo` hereda de `Figura`,
todo círculo debe poder usarse donde se espera una figura.

El criterio para aceptar una herencia es el **principio de sustitución**: un
objeto de la subclase debe poder reemplazar a uno de la superclase sin que el
programa deje de comportarse correctamente. El contraejemplo clásico es hacer
que `Cuadrado` herede de `Rectángulo`: si el rectángulo permite cambiar alto y
ancho de forma independiente, el cuadrado no puede cumplir ese contrato.

Cuando la relación no es "es un" sino "tiene un", corresponde composición y no
herencia.

## Polimorfismo

El polimorfismo permite que una misma invocación produzca comportamientos
distintos según el tipo real del objeto que la recibe. Es lo que hace que
recorrer una lista de figuras llamando a `area()` funcione sin preguntar de qué
figura se trata.

Se distinguen dos formas principales. El polimorfismo **de subtipo** se resuelve
en tiempo de ejecución según la clase real del objeto. El polimorfismo
**paramétrico**, que aparece como genéricos o plantillas, permite escribir
código que funciona con cualquier tipo que cumpla ciertos requisitos.

Un indicio de polimorfismo mal aprovechado es una cadena larga de condicionales
que pregunta por el tipo del objeto para decidir qué hacer.

## Composición frente a herencia

La composición construye objetos complejos conteniendo otros objetos y delegando
trabajo en ellos. A diferencia de la herencia, la relación puede cambiar en
tiempo de ejecución y no expone la implementación de la clase contenida.

La recomendación habitual es preferir composición cuando ambas opciones son
viables, porque la herencia acopla la subclase a los detalles internos de la
superclase: un cambio en la clase base puede romper descendientes que nadie
revisó.

## Interfaces y contratos

Una interfaz declara qué operaciones debe ofrecer un tipo sin decir cómo las
implementa. Permite que distintas clases sin relación de herencia entre sí sean
intercambiables para quien las consume.

Programar contra interfaces en lugar de contra clases concretas es lo que hace
sustituible una dependencia: el código que recibe un repositorio declarado como
interfaz puede trabajar igual con uno que consulta una base de datos y con uno
que devuelve datos en memoria durante las pruebas.

## Cuándo es la mejor herramienta

El paradigma encaja cuando el dominio se modela naturalmente como entidades con
identidad propia y estado que evoluciona: sistemas de información, interfaces
gráficas, simulaciones y aplicaciones de negocio con reglas asociadas a cada
entidad.

Pierde ventaja en problemas que son esencialmente transformaciones de datos sin
identidad persistente, donde la ceremonia de declarar clases agrega estructura
sin agregar claridad.
