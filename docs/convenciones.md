# Convenciones del proyecto

## Dominio

El proyecto trabaja con dos vocabularios cerrados que aparecen en el prompt, en
los modelos de datos, en el corpus y en la interfaz. Conviene no inventar
variantes.

**Paradigmas.** `IMP` (imperativo), `OO` (orientado a objetos), `FN`
(funcional), `LOG` (lógico). El corpus admite además `GEN` para material
transversal que aplica a todos.

La interfaz rotula el paradigma lógico como `LÓG`, con tilde, mientras que el
backend usa `LOG`. La traducción ocurre en `frontend/src/App.jsx`, en las
constantes `FRONTEND_A_BACKEND` y `BACKEND_A_FRONTEND`.

**Niveles socráticos.** `N1` pregunta clarificadora, `N2` pista conceptual,
`N3` pista dirigida, `N4` verificación. El tutor no avanza de nivel hasta que
el estudiante intentó el actual.

## Código

- Variables, funciones y comentarios en español. Es un proyecto académico y el
  dominio está en español.
- Los comentarios explican **por qué**, no qué hace la línea siguiente.
- Python: nombres en `snake_case`, docstrings en las funciones públicas.
- React: componentes en `PascalCase`, hooks en `camelCase` con prefijo `use`.
- Clases de Tailwind ordenadas: disposición, espaciado, color, estado.

## Estilo visual

Estas restricciones son fijas y prevalecen sobre cualquier preferencia estética
externa. Un cambio que las contradiga requiere acordarse antes de implementarse.

**Paleta.** `navy-900` (#0a2540) como base oscura y `mint-400` (#10b981) como
acento, con `navy-800` (#0f2d4f), `navy-700` (#1a3a5c) y `mint-500` (#059669)
como apoyos. Definidos en `frontend/tailwind.config.js`. No se introducen otros
colores primarios ni esquemas alternativos.

**Tipografías.** `font-sans` para la interfaz (Inter) y `font-serif` para
títulos y encabezados académicos (Lora).

**Tono.** Académico y sobrio: bordes redondeados moderados, sombras suaves
(`shadow-sm` / `shadow-md`), densidad de información media. Quedan fuera el
brutalismo, los gradientes llamativos, las animaciones decorativas y el plano
extremo sin jerarquía visual.

## Deudas conocidas

- `frontend/src/App.jsx` concentra toda la interfaz en un solo archivo. Partirlo
  por vista es pendiente, y conviene hacerlo acordando antes el plan porque
  toca todas las pantallas a la vez.
- `frontend/src/App.css` conserva estilos residuales de la plantilla de Vite
  (`.hero`, `#center`) que el proyecto no usa. No agregar estilos nuevos ahí:
  todo el estilo va en clases de Tailwind.
- Las vistas de docente y administrador siguen siendo maquetas con datos de
  ejemplo.
