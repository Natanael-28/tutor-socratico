# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# Proyecto: Tutor Socrático

Asistente académico para la materia "Paradigmas de Programación"
de Ingeniería de Sistemas en la Universidad de Pamplona.

## Principio pedagógico INVIOLABLE

El tutor NUNCA entrega soluciones directas. Guía con preguntas y pistas
progresivas (niveles N1–N4). Si el estudiante insiste en la respuesta,
se activa el "Motor de Negación Pedagógica" con un escudo ambar.

## Estructura del repositorio

```
tutor-socratico/
├── frontend/          # React + Vite + Tailwind CSS
│   ├── src/
│   ├── public/
│   ├── index.html
│   └── package.json
├── backend/           # FastAPI + Python (por implementar)
├── CLAUDE.md
├── .gitignore
└── README.md
```

## Comandos del proyecto

Los comandos de frontend se ejecutan desde la carpeta `frontend/`:

```
cd frontend
npm run dev        # servidor de desarrollo (localhost:5173)
npm run build      # build de producción
npm run lint       # ESLint sobre src/**/*.{js,jsx}
```

## Arquitectura

Todo el frontend vive en un único archivo `frontend/src/App.jsx` (~770 líneas). No hay backend aún — todos los datos son simulados.

**Flujo de estado raíz:** `App` gestiona `sesion` (`{ rol, email } | null`). Según el rol enruta a una de tres vistas; sin sesión muestra `LoginView`.

**Vistas:**
- `LoginView` — formulario de email + selector de rol (estudiante / docente / admin)
- `VistaEstudiante` — chat socrático con selector de paradigma e indicador de nivel N1–N4
- `VistaDocente` — gestión de corpus (drag-and-drop de archivos, tabla de estado)
- `VistaAdmin` — panel de estadísticas y tabla de usuarios

**Componentes compartidos:** `Sidebar` (navegación lateral por rol), `Mensaje` (burbuja de chat o escudo de negación), `IndicadorNivel` (cuatro círculos N1–N4), `NavLink`.

**Motor de Negación Pedagógica (`generarRespuestaSimulada`):** función pura en `App.jsx` que detecta peticiones de solución completa mediante regex y devuelve una respuesta de negación (`tipo: 'negacion'`) o avanza el nivel socrático (`nivelActual` 0→4). Este es el corazón pedagógico del prototipo.

**Nota:** `src/App.css` contiene estilos residuales de la plantilla Vite (`.hero`, `#center`, etc.) que el proyecto no usa. No añadir estilos nuevos ahí; todo el estilo va en clases Tailwind.

## Stack técnico

- React + Vite + Tailwind CSS v3 (NO v4)
- Colores personalizados en `tailwind.config.js`:
  - `navy-900` (#0a2540), `navy-800` (#0f2d4f), `navy-700` (#1a3a5c)
  - `mint-400` (#10b981), `mint-500` (#059669)
- Tipografías: `font-sans` → Inter, `font-serif` → Lora

## Convenciones

- Componentes en PascalCase, hooks en camelCase con prefijo `use`
- Clases Tailwind ordenadas: layout → spacing → color → estado
- Variables y comentarios en español (proyecto académico)
- 4 paradigmas: `IMP` (imperativo), `OO` (objetos), `FN` (funcional), `LÓG` (lógico)
- 4 niveles socráticos: N1 (clarificadora), N2 (pista conceptual), N3 (pista dirigida), N4 (verificación)

## Restricciones de diseño

Estas reglas prevalecen sobre cualquier sugerencia estética externa, skill de diseño o preferencia del modelo:

- **Paleta fija:** `navy-900` (#0a2540) como base oscura y `mint-400` (#10b981) como acento. No introducir otros colores primarios ni esquemas alternativos (no pasteles, no monocromáticos, no alto contraste negro puro).
- **Tipografías fijas:** `font-sans` → Inter para UI, `font-serif` → Lora para títulos y encabezados académicos. No sustituir por otras fuentes.
- **Tono visual:** académico-sobrio. Bordes redondeados moderados, sombras suaves (`shadow-sm`/`shadow-md`), densidad de información media. Prohibido brutalismo (bordes crudos, tipografía masiva), maximalismo (gradientes llamativos, animaciones decorativas) y flat extremo (sin jerarquía visual).
- Cualquier cambio de UI que contradiga estos puntos requiere aprobación explícita antes de implementarse.

## Reglas para Claude

- Cuando refactorices `App.jsx`, propón primero el plan en modo Plan.
- No agregues dependencias sin avisarme primero.
- Antes de hacer cambios grandes, lee el archivo completo.
- Si tocas la lógica de `generarRespuestaSimulada`, doble verificación: ese componente es el corazón pedagógico del proyecto.
