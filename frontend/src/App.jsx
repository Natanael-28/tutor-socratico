import { useState, useRef, useEffect } from 'react';

// =============================================================================
// TUTOR SOCRÁTICO - Paradigmas de Programación
// Universidad de Pamplona
// Prototipo de UI - Sin backend (datos simulados)
// =============================================================================

const BACKEND_URL = "http://localhost:8000";

const PARADIGMAS = [
  { id: 'imp', nombre: 'Imperativo', codigo: 'IMP', desc: 'Estado mutable, instrucciones', color: 'bg-blue-100 text-blue-900 border-blue-300' },
  { id: 'oo', nombre: 'Orient. a Objetos', codigo: 'OO', desc: 'Encapsulamiento, herencia', color: 'bg-purple-100 text-purple-900 border-purple-300' },
  { id: 'fn', nombre: 'Funcional', codigo: 'FN', desc: 'Inmutabilidad, composición', color: 'bg-emerald-100 text-emerald-900 border-emerald-300' },
  { id: 'log', nombre: 'Lógico', codigo: 'LÓG', desc: 'Hechos, reglas, inferencia', color: 'bg-amber-100 text-amber-900 border-amber-300' },
];

// =============================================================================
// LOGIN
// =============================================================================
function LoginView({ onLogin }) {
  const [rol, setRol] = useState('estudiante');
  const [email, setEmail] = useState('');

  const iconosRol = { estudiante: '🎓', docente: '📚', admin: '⚙️' };
  const descripcionRol = {
    estudiante: 'Accede al tutor socrático',
    docente: 'Gestiona materiales del curso',
    admin: 'Administra usuarios y sistema',
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!email.trim()) return;
    onLogin(rol, email);
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-navy-900 via-navy-800 to-navy-900 p-4">
      <div className="w-full max-w-md">
        {/* Cabecera */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 bg-mint-400 rounded-2xl mb-5 shadow-xl ring-2 ring-white/20">
            <span className="text-2xl font-bold text-navy-900">TS</span>
          </div>
          <h1 className="font-serif text-3xl font-bold text-white tracking-tight mb-2">Tutor Socrático</h1>
          <div className="flex flex-col items-center gap-1.5">
            <span className="text-slate-300 text-sm">Paradigmas de Programación</span>
            <span className="bg-white/10 text-white/70 text-xs font-medium px-3 py-1 rounded-full">
              Universidad de Pamplona
            </span>
          </div>
        </div>

        {/* Card */}
        <div className="bg-white rounded-2xl shadow-2xl border-t-4 border-mint-400 p-9">
          <div className="pb-5 mb-1 border-b border-slate-100">
            <h2 className="font-serif text-xl font-bold text-navy-900">Iniciar sesión</h2>
          </div>

          <form onSubmit={handleSubmit} className="space-y-6 mt-6">
            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2">
                Correo institucional
              </label>
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="usuario@unipamplona.edu.co"
                className="w-full px-4 py-3 border border-slate-200 rounded-lg hover:border-slate-400 focus:ring-2 focus:ring-mint-400/30 focus:border-mint-400 outline-none transition-colors duration-150 placeholder:text-slate-300"
                required
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-2">
                Contraseña
              </label>
              <input
                type="password"
                placeholder="••••••••"
                className="w-full px-4 py-3 border border-slate-200 rounded-lg hover:border-slate-400 focus:ring-2 focus:ring-mint-400/30 focus:border-mint-400 outline-none transition-colors duration-150 placeholder:text-slate-300"
                defaultValue="demo1234"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-600 uppercase tracking-wider mb-3">
                Acceder como
              </label>
              <div className="bg-slate-100 rounded-xl p-1.5 flex gap-1">
                {['estudiante', 'docente', 'admin'].map((r) => (
                  <button
                    key={r}
                    type="button"
                    onClick={() => setRol(r)}
                    className={`flex-1 flex flex-col items-center gap-1 py-2.5 rounded-lg text-xs font-semibold capitalize transition-all duration-150 ${
                      rol === r
                        ? 'bg-white text-navy-900 shadow-sm ring-1 ring-slate-200/80'
                        : 'text-slate-500 hover:text-slate-700'
                    }`}
                  >
                    <span className="text-base leading-none">{iconosRol[r]}</span>
                    {r}
                  </button>
                ))}
              </div>
              <p className="text-xs text-slate-400 mt-2 text-center">{descripcionRol[rol]}</p>
            </div>

            <button
              type="submit"
              className="group w-full bg-mint-400 hover:bg-mint-500 active:scale-[0.97] active:shadow-md text-navy-900 font-semibold py-3 rounded-lg transition-all duration-150 shadow-md hover:shadow-lg focus:ring-2 focus:ring-mint-400 focus:ring-offset-2 outline-none"
            >
              <span>Entrar </span>
              <span className="inline-block transition-transform duration-150 group-hover:translate-x-0.5">→</span>
            </button>
          </form>

          <div className="mt-6 bg-slate-50 border border-slate-200 rounded-lg px-4 py-2.5 flex items-center gap-2">
            <span className="text-slate-400 text-sm flex-shrink-0">ℹ</span>
            <p className="text-xs text-slate-500">Demo · usa cualquier correo y elige un rol para explorar</p>
          </div>
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// VISTA ESTUDIANTE - Chat socrático
// =============================================================================
function VistaEstudiante({ usuario, onLogout, onCambiarRol }) {
  const [paradigmaActivo, setParadigmaActivo] = useState(PARADIGMAS[0]);
  const [mensajes, setMensajes] = useState([
    {
      rol: 'tutor',
      texto: '¡Hola! Soy tu tutor de Paradigmas de Programación. No te voy a dar las respuestas, pero te voy a acompañar a encontrarlas. ¿En qué ejercicio estás trabajando hoy?',
      nivel: null,
      fuentes: [],
    },
  ]);
  const [input, setInput] = useState('');
  const [nivelActual, setNivelActual] = useState(1);
  const [pensar, setPensar] = useState(false);
  const chatRef = useRef(null);

  useEffect(() => {
    if (chatRef.current) {
      chatRef.current.scrollTop = chatRef.current.scrollHeight;
    }
  }, [mensajes, pensar]);

  const enviarMensaje = async () => {
    if (!input.trim() || pensar) return;
    const textoActual = input;

    // Construir historial: excluir negaciones y errores (son artefactos visuales, no diálogo socrático)
    const historialParaBackend = mensajes
      .filter(m => m.tipo !== 'negacion' && m.tipo !== 'error')
      .slice(-4)
      .map(m => ({ rol: m.rol === 'tutor' ? 'tutor' : 'estudiante', texto: m.texto }));

    setMensajes(prev => [...prev, { rol: 'estudiante', texto: textoActual }]);
    setInput('');

    // Lógica vieja desactivada en Sub-hito 1.5.C — el Motor de Negación ahora lo decide el backend (Gemini).
    // const peticionSolucion = /\b(dame|dime|escr[íi]beme|hazme|res[uú]elve|c[óo]digo completo|la respuesta|la soluci[óo]n)\b/i.test(textoActual);
    // if (peticionSolucion) {
    //   const respuestaNegacion = generarRespuestaSimulada(textoActual, nivelActual);
    //   setMensajes(prev => [...prev, respuestaNegacion]);
    //   if (respuestaNegacion.nivel && respuestaNegacion.nivel > nivelActual) {
    //     setNivelActual(respuestaNegacion.nivel);
    //   }
    //   return;
    // }

    setPensar(true);
    try {
      const res = await fetch(`${BACKEND_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mensaje: textoActual, historial: historialParaBackend }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const nivelNum = parseInt(data.nivel.slice(1));
      setNivelActual(nivelNum);
      setMensajes(prev => [...prev, {
        rol: 'tutor',
        tipo: data.motor_negacion_activado ? 'negacion' : undefined,
        texto: data.respuesta,
        nivel: nivelNum,
        razonNivel: data.razon_nivel,
        paradigmaDetectado: data.paradigma_detectado,
        fuentes: [],
      }]);
    } catch {
      setMensajes(prev => [...prev, {
        rol: 'tutor',
        tipo: 'error',
        texto: 'No pude conectarme al tutor. Verifica que el servidor esté corriendo y reintenta.',
        nivel: null,
        fuentes: [],
      }]);
    } finally {
      setPensar(false);
    }
  };

  const ultimaRazonNivel = [...mensajes]
    .reverse()
    .find(m => m.rol === 'tutor' && m.razonNivel)
    ?.razonNivel ?? null;

  return (
    <div className="flex h-screen bg-slate-100">
      <Sidebar usuario={usuario} rol="estudiante" onLogout={onLogout} onCambiarRol={onCambiarRol} />

      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-white border-b border-slate-200 px-6 py-4 flex items-center justify-between shadow-md">
          <div>
            <h1 className="font-serif text-xl font-bold text-navy-900 tracking-tight">Sesión de tutoría</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Solo consulta materiales del curso ·{' '}
              <span>
                <span className="inline-block w-1.5 h-1.5 rounded-full bg-mint-400 animate-pulse mr-1 align-middle" />
                Modo socrático activo
              </span>
            </p>
          </div>
          <IndicadorNivel nivel={nivelActual} razonNivel={ultimaRazonNivel} />
        </header>

        {/* Selector paradigma */}
        <div className="bg-slate-50 border-b border-slate-200 px-6 py-3">
          <div className="flex items-center gap-2 overflow-x-auto">
            <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider whitespace-nowrap mr-2">
              Paradigma:
            </span>
            {PARADIGMAS.map((p) => (
              <button
                key={p.id}
                onClick={() => setParadigmaActivo(p)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold border-2 transition-all duration-150 whitespace-nowrap ${
                  paradigmaActivo.id === p.id
                    ? p.color + ' shadow-sm ring-2 ring-offset-1 ring-current/30'
                    : 'bg-white text-slate-500 border-slate-200 hover:border-slate-300 hover:shadow-sm'
                }`}
              >
                <span className="font-mono mr-1.5">{p.codigo}</span>
                {p.nombre}
              </button>
            ))}
          </div>
        </div>

        {/* Chat */}
        <div className="flex-1 relative overflow-hidden">
          <div className="absolute top-0 inset-x-0 h-6 bg-gradient-to-b from-slate-100 to-transparent z-10 pointer-events-none" />
          <div ref={chatRef} className="h-full overflow-y-auto px-6 py-6 space-y-5">
            {mensajes.map((m, i) => (
              <Mensaje key={i} mensaje={m} paradigmaActivo={paradigmaActivo.codigo} />
            ))}
            {pensar && <TypingIndicator />}
          </div>
          <div className="absolute bottom-0 inset-x-0 h-6 bg-gradient-to-t from-slate-100 to-transparent z-10 pointer-events-none" />
        </div>

        {/* Input */}
        <div className="bg-white border-t border-slate-200 px-6 py-4">
          <div className="flex items-end gap-3 max-w-4xl mx-auto">
            <button
              className="p-3 text-slate-400 hover:text-navy-900 hover:bg-slate-100 rounded-lg transition"
              title="Adjuntar código"
            >
              📎
            </button>
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !e.shiftKey) {
                  e.preventDefault();
                  enviarMensaje();
                }
              }}
              placeholder="Escribe tu pregunta o pega tu código..."
              rows={2}
              disabled={pensar}
              className="flex-1 px-4 py-3 border border-slate-200 rounded-lg hover:border-slate-400 focus:ring-2 focus:ring-mint-400/30 focus:border-mint-400 outline-none resize-none text-sm transition-colors duration-150 disabled:opacity-50 disabled:cursor-not-allowed"
            />
            <button
              onClick={enviarMensaje}
              disabled={pensar}
              className="bg-navy-900 hover:bg-navy-800 active:scale-[0.97] text-white px-6 py-3 rounded-lg font-semibold transition-all duration-150 shadow-md focus:ring-2 focus:ring-navy-900/30 focus:ring-offset-2 outline-none disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Enviar
            </button>
          </div>
          <p className="text-xs text-slate-400 text-center mt-2">
            El tutor solo consulta los materiales subidos por tu docente. No usará otras fuentes. ·{' '}
            <kbd className="text-[10px] bg-slate-100 border border-slate-300 rounded px-1">Enter</kbd> envía ·{' '}
            <kbd className="text-[10px] bg-slate-100 border border-slate-300 rounded px-1">Shift+Enter</kbd> nueva línea
          </p>
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// SIMULADOR de respuestas socráticas (sin backend)
// =============================================================================
function generarRespuestaSimulada(textoEstudiante, nivelActual) {
  const txt = textoEstudiante.toLowerCase();

  // Detección de petición de solución completa → Motor de Negación Pedagógica (M5)
  const peticionSolucion = /\b(dame|dime|escr[íi]beme|hazme|res[uú]elve|c[óo]digo completo|la respuesta|la soluci[óo]n)\b/i.test(textoEstudiante);

  if (peticionSolucion) {
    return {
      rol: 'tutor',
      tipo: 'negacion',
      texto: 'Detecto que me estás pidiendo la solución completa. No puedo dártela — no porque no quiera, sino porque copiarla no te enseña a pensar en este paradigma. Lo que sí puedo: ayudarte a llegar tú mismo. Cuéntame, ¿qué parte específica del problema te está bloqueando ahora mismo?',
      nivel: 1,
      fuentes: [],
    };
  }

  // Progresión de niveles socráticos
  const respuestasPorNivel = [
    {
      nivel: 1,
      texto: 'Buena pregunta. Antes de avanzar, ayúdame a entender qué tienes hasta ahora: ¿qué has intentado y qué entiendes del enunciado del ejercicio?',
      fuentes: [{ doc: 'Guía 01 - Introducción a Paradigmas.pdf', pag: 3 }],
    },
    {
      nivel: 2,
      texto: 'Vas bien. Pensemos en términos del paradigma: ¿qué estructura de datos o construcción crees que mejor representa el problema en este enfoque? ¿Hay algún concepto del material de clase que se relacione directamente?',
      fuentes: [{ doc: 'Guía 02 - Conceptos Centrales.pdf', pag: 7 }, { doc: 'Apuntes Unidad 1.md', pag: 2 }],
    },
    {
      nivel: 3,
      texto: 'Excelente progreso. Ahora enfócate en una parte específica: revisa el comportamiento de la función / regla / método que estás definiendo. ¿Qué pasa cuando el caso de entrada es el más simple posible (caso base)? Esa pregunta suele desbloquear el resto.',
      fuentes: [{ doc: 'Guía 03 - Ejercicios resueltos.pdf', pag: 12 }],
    },
    {
      nivel: 4,
      texto: 'Ya casi. Muéstrame tu solución completa y la valido contigo. Te diré qué está bien, qué pulir, y por qué — pero la solución la construiste tú.',
      fuentes: [{ doc: 'Rúbrica de evaluación.pdf', pag: 1 }],
    },
  ];

  const siguienteNivel = Math.min(nivelActual + 1, 4);
  return {
    rol: 'tutor',
    ...respuestasPorNivel[siguienteNivel - 1],
  };
}

// =============================================================================
// COMPONENTES de chat
// =============================================================================
function Mensaje({ mensaje, paradigmaActivo }) {
  if (mensaje.rol === 'estudiante') {
    return (
      <div className="flex justify-end max-w-4xl mx-auto w-full">
        <div className="max-w-[75%]">
          <p className="text-xs text-slate-400 text-right mb-1 mr-1">Tú</p>
          <div className="bg-navy-900 text-white px-4 py-3.5 rounded-2xl rounded-tr-sm shadow-sm">
            <p className="text-sm leading-relaxed">{mensaje.texto}</p>
          </div>
        </div>
      </div>
    );
  }

  // Tutor con negación pedagógica
  if (mensaje.tipo === 'negacion') {
    return (
      <div className="flex justify-start max-w-4xl mx-auto w-full">
        <div className="max-w-[85%]">
          <p className="text-xs text-amber-600 mb-1 ml-1 font-semibold uppercase tracking-wider">Tutor Socrático</p>
          <div className="bg-amber-100 border border-amber-300 border-l-[6px] border-l-amber-500 px-4 py-4 rounded-2xl rounded-tl-sm shadow-md">
            <div className="flex items-center gap-2 mb-3 pb-2 border-b border-amber-200">
              <span className="bg-amber-200 text-amber-800 px-2.5 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
                🛡️ Negación pedagógica
              </span>
            </div>
            <p className="text-sm leading-relaxed text-amber-900 font-medium">{mensaje.texto}</p>
          </div>
        </div>
      </div>
    );
  }

  // Error de conexión — slate/navy, NO ámbar (ámbar es solo para negación pedagógica)
  if (mensaje.tipo === 'error') {
    return (
      <div className="flex justify-start max-w-4xl mx-auto w-full">
        <div className="max-w-[85%]">
          <p className="text-xs text-slate-400 mb-1 ml-1 font-medium">Tutor Socrático</p>
          <div className="bg-slate-100 border border-slate-300 border-l-[6px] border-l-slate-400 px-4 py-4 rounded-2xl rounded-tl-sm shadow-sm">
            <div className="flex items-center gap-2 mb-2">
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                Error de conexión
              </span>
            </div>
            <p className="text-sm leading-relaxed text-slate-600">{mensaje.texto}</p>
          </div>
        </div>
      </div>
    );
  }

  // Tutor normal
  const BACKEND_A_FRONTEND = { LOG: 'LÓG' };
  const detectadoNorm = mensaje.paradigmaDetectado
    ? (BACKEND_A_FRONTEND[mensaje.paradigmaDetectado] ?? mensaje.paradigmaDetectado)
    : null;
  const mostrarParadigmaTag = detectadoNorm && detectadoNorm !== paradigmaActivo;

  return (
    <div className="flex justify-start max-w-4xl mx-auto w-full">
      <div className="max-w-[85%]">
        <p className="text-xs text-slate-500 mb-1 ml-1 font-medium">Tutor Socrático</p>
        <div className="bg-white border border-slate-200 px-4 py-4 rounded-2xl rounded-tl-sm shadow-sm">
          {mensaje.nivel && (
            <div className="mb-3 pb-2 border-b border-slate-100 flex items-center gap-2 flex-wrap">
              <span className="inline-flex items-center gap-1.5 text-xs font-bold text-mint-500 bg-mint-400/10 px-2.5 py-1 rounded-full border border-mint-400/20">
                N{mensaje.nivel} · {['Pregunta clarificadora', 'Pista conceptual', 'Pista dirigida', 'Verificación'][mensaje.nivel - 1]}
              </span>
              {mostrarParadigmaTag && (
                <span className="text-xs text-slate-400 italic">Tutor detectó: {detectadoNorm}</span>
              )}
            </div>
          )}
          <p className="text-sm leading-relaxed text-slate-700">{mensaje.texto}</p>
        </div>

        {mensaje.fuentes && mensaje.fuentes.length > 0 && (
          <div className="mt-2 flex flex-wrap gap-1.5 ml-1">
            <span className="text-xs text-slate-400 mr-1 self-center">Fuentes:</span>
            {mensaje.fuentes.map((f, i) => (
              <span key={i} className="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded-md border border-slate-200 hover:bg-slate-200 transition-colors">
                📄 {f.doc} {f.pag && `· p.${f.pag}`}
              </span>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function TypingIndicator() {
  return (
    <div className="flex justify-start max-w-4xl mx-auto w-full">
      <div>
        <p className="text-xs text-slate-400 mb-1 ml-1 font-medium">Tutor Socrático</p>
        <div className="bg-white border border-slate-200 px-4 py-3.5 rounded-2xl rounded-tl-sm shadow-sm inline-flex items-center gap-1.5">
          <div className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.3s]" />
          <div className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:-0.15s]" />
          <div className="w-2 h-2 rounded-full bg-slate-400 animate-bounce" />
        </div>
      </div>
    </div>
  );
}

function IndicadorNivel({ nivel, razonNivel }) {
  const nombres = ['Pregunta clarificadora', 'Pista conceptual', 'Pista dirigida', 'Verificación'];
  return (
    <div className="flex items-center gap-2">
      <span className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Nivel</span>
      <div className="flex items-center">
        {[1, 2, 3, 4].map((n) => (
          <div key={n} className="flex items-center">
            <div
              title={n === nivel ? (razonNivel || `N${n} — ${nombres[n - 1]}`) : undefined}
              className={`w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold border-2 transition-all duration-300 cursor-default ${
                n <= nivel
                  ? `bg-mint-400 text-navy-900 border-mint-500${n === nivel ? ' ring-2 ring-mint-400/40 ring-offset-1 scale-110' : ''}`
                  : 'bg-white text-slate-300 border-slate-200'
              }`}
            >
              N{n}
            </div>
            {n < 4 && (
              <div className={`w-4 h-0.5 transition-colors duration-300 ${n < nivel ? 'bg-mint-400' : 'bg-slate-200'}`} />
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

// =============================================================================
// SIDEBAR (común a todas las vistas)
// =============================================================================
function Sidebar({ usuario, rol, onLogout, onCambiarRol }) {
  const sesionesEjemplo = [
    { titulo: 'Recursión en Haskell', fecha: 'Hoy', activa: true },
    { titulo: 'Herencia en Python', fecha: 'Ayer' },
    { titulo: 'Predicados en Prolog', fecha: '28 abr' },
    { titulo: 'Map y filter', fecha: '25 abr' },
  ];

  return (
    <aside className="w-64 bg-navy-900 text-white flex flex-col">
      <div className="p-4 border-b border-navy-800">
        <div className="flex items-center gap-2">
          <div className="w-9 h-9 bg-mint-400 rounded-lg flex items-center justify-center">
            <span className="text-sm font-bold text-navy-900">TS</span>
          </div>
          <div>
            <p className="text-sm font-semibold">Tutor Socrático</p>
            <p className="text-xs text-slate-400">Unipamplona</p>
          </div>
        </div>
      </div>

      {rol === 'estudiante' && (
        <>
          <button className="m-3 bg-mint-400 hover:bg-mint-500 text-navy-900 font-semibold py-2 px-3 rounded-lg text-sm transition">
            + Nueva sesión
          </button>
          <div className="flex-1 overflow-y-auto px-3">
            <p className="text-xs font-semibold text-slate-400 uppercase tracking-wider px-2 mb-2">Recientes</p>
            {sesionesEjemplo.map((s, i) => (
              <button
                key={i}
                className={`w-full text-left px-3 py-2 rounded-lg mb-1 text-sm transition ${
                  s.activa ? 'bg-navy-800 text-white' : 'text-slate-300 hover:bg-navy-800'
                }`}
              >
                <p className="font-medium truncate">{s.titulo}</p>
                <p className="text-xs text-slate-400 mt-0.5">{s.fecha}</p>
              </button>
            ))}
          </div>
        </>
      )}

      {rol === 'docente' && (
        <div className="flex-1 p-3 space-y-1">
          <NavLink icon="📚" label="Materiales" activa />
          <NavLink icon="💬" label="Conversaciones" />
          <NavLink icon="📊" label="Estadísticas" />
          <NavLink icon="⚙️" label="Configuración" />
        </div>
      )}

      {rol === 'admin' && (
        <div className="flex-1 p-3 space-y-1">
          <NavLink icon="📈" label="Panel general" activa />
          <NavLink icon="👥" label="Usuarios" />
          <NavLink icon="🏫" label="Cursos" />
          <NavLink icon="🔧" label="Sistema" />
        </div>
      )}

      <div className="p-3 border-t border-navy-800">
        <div className="flex items-center gap-2 mb-2 px-2 py-2 rounded-lg">
          <div className="w-8 h-8 bg-slate-600 rounded-full flex items-center justify-center text-xs font-bold">
            {usuario.charAt(0).toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-xs font-medium truncate">{usuario}</p>
            <p className="text-xs text-slate-400 capitalize">{rol}</p>
          </div>
        </div>
        <div className="space-y-1">
          <button
            onClick={onCambiarRol}
            className="w-full text-left text-xs text-slate-300 hover:text-white px-2 py-1.5 hover:bg-navy-800 rounded"
          >
            🔄 Cambiar rol (demo)
          </button>
          <button
            onClick={onLogout}
            className="w-full text-left text-xs text-slate-300 hover:text-white px-2 py-1.5 hover:bg-navy-800 rounded"
          >
            ↪ Cerrar sesión
          </button>
        </div>
      </div>
    </aside>
  );
}

function NavLink({ icon, label, activa }) {
  return (
    <button
      className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition ${
        activa ? 'bg-navy-800 text-white' : 'text-slate-300 hover:bg-navy-800'
      }`}
    >
      <span>{icon}</span>
      <span className="font-medium">{label}</span>
    </button>
  );
}

// =============================================================================
// VISTA DOCENTE - Carga y gestión del corpus
// =============================================================================
function VistaDocente({ usuario, onLogout, onCambiarRol }) {
  const [archivos, setArchivos] = useState([
    { nombre: 'Guía 01 - Introducción a Paradigmas.pdf', tamano: '2.3 MB', estado: 'indexado', paradigma: 'Todos' },
    { nombre: 'Guía 02 - Conceptos Centrales.pdf', tamano: '1.8 MB', estado: 'indexado', paradigma: 'Todos' },
    { nombre: 'Apuntes Unidad 1 - Imperativo.md', tamano: '45 KB', estado: 'indexado', paradigma: 'IMP' },
    { nombre: 'Ejercicios Programación Funcional.pdf', tamano: '3.1 MB', estado: 'procesando', paradigma: 'FN' },
  ]);
  const [arrastrando, setArrastrando] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setArrastrando(false);
    const files = Array.from(e.dataTransfer.files);
    const nuevos = files.map((f) => ({
      nombre: f.name,
      tamano: (f.size / 1024 / 1024).toFixed(1) + ' MB',
      estado: 'procesando',
      paradigma: 'Todos',
    }));
    setArchivos([...archivos, ...nuevos]);
  };

  const eliminar = (i) => setArchivos(archivos.filter((_, idx) => idx !== i));

  return (
    <div className="flex h-screen bg-slate-100">
      <Sidebar usuario={usuario} rol="docente" onLogout={onLogout} onCambiarRol={onCambiarRol} />

      <div className="flex-1 overflow-y-auto">
        <header className="bg-white border-b border-slate-200 px-8 py-5">
          <h1 className="font-serif text-2xl font-bold text-navy-900">Materiales del curso</h1>
          <p className="text-sm text-slate-500 mt-1">
            Estos son los únicos documentos que el tutor consultará al responder a tus estudiantes.
          </p>
        </header>

        <div className="p-8 max-w-5xl">
          <div
            onDragOver={(e) => { e.preventDefault(); setArrastrando(true); }}
            onDragLeave={() => setArrastrando(false)}
            onDrop={handleDrop}
            className={`border-2 border-dashed rounded-2xl p-12 text-center transition ${
              arrastrando
                ? 'border-mint-400 bg-mint-400/10'
                : 'border-slate-300 bg-white hover:border-slate-400'
            }`}
          >
            <div className="text-5xl mb-3">📤</div>
            <h3 className="font-serif text-xl font-bold text-navy-900 mb-1">
              Arrastra archivos aquí
            </h3>
            <p className="text-sm text-slate-500 mb-4">o haz clic para seleccionar</p>
            <button className="bg-navy-900 hover:bg-navy-800 text-white px-5 py-2 rounded-lg text-sm font-semibold transition">
              Seleccionar archivos
            </button>
            <p className="text-xs text-slate-400 mt-4">
              Formatos: PDF, Word, Markdown, TXT · Tamaño máximo: 50 MB por archivo
            </p>
          </div>

          <div className="mt-8">
            <div className="flex items-center justify-between mb-4">
              <h2 className="font-serif text-lg font-bold text-navy-900">
                Corpus actual <span className="text-slate-400 font-sans font-normal text-sm">({archivos.length} archivos)</span>
              </h2>
              <div className="flex gap-2">
                <span className="text-xs bg-emerald-100 text-emerald-800 px-2 py-1 rounded-full font-semibold">
                  {archivos.filter(a => a.estado === 'indexado').length} indexados
                </span>
                <span className="text-xs bg-amber-100 text-amber-800 px-2 py-1 rounded-full font-semibold">
                  {archivos.filter(a => a.estado === 'procesando').length} procesando
                </span>
              </div>
            </div>

            <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
              <table className="w-full">
                <thead className="bg-slate-50 border-b border-slate-200">
                  <tr>
                    <th className="text-left px-4 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Archivo</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Tamaño</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Paradigma</th>
                    <th className="text-left px-4 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Estado</th>
                    <th className="text-right px-4 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Acción</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {archivos.map((a, i) => (
                    <tr key={i} className="hover:bg-slate-50">
                      <td className="px-4 py-3">
                        <div className="flex items-center gap-3">
                          <span className="text-2xl">📄</span>
                          <span className="text-sm font-medium text-slate-800">{a.nombre}</span>
                        </div>
                      </td>
                      <td className="px-4 py-3 text-sm text-slate-500">{a.tamano}</td>
                      <td className="px-4 py-3">
                        <span className="text-xs font-semibold bg-slate-100 text-slate-700 px-2 py-1 rounded">
                          {a.paradigma}
                        </span>
                      </td>
                      <td className="px-4 py-3">
                        {a.estado === 'indexado' ? (
                          <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700">
                            <span className="w-2 h-2 bg-emerald-500 rounded-full"></span>
                            Indexado
                          </span>
                        ) : (
                          <span className="inline-flex items-center gap-1 text-xs font-semibold text-amber-700">
                            <span className="w-2 h-2 bg-amber-500 rounded-full animate-pulse"></span>
                            Procesando…
                          </span>
                        )}
                      </td>
                      <td className="px-4 py-3 text-right">
                        <button
                          onClick={() => eliminar(i)}
                          className="text-xs text-red-600 hover:text-red-700 font-medium"
                        >
                          Eliminar
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// VISTA ADMIN - Panel general
// =============================================================================
function VistaAdmin({ usuario, onLogout, onCambiarRol }) {
  const stats = [
    { label: 'Estudiantes activos', valor: '47', cambio: '+12%', color: 'text-emerald-600' },
    { label: 'Sesiones esta semana', valor: '184', cambio: '+8%', color: 'text-emerald-600' },
    { label: 'Fidelidad socrática', valor: '87%', cambio: '+2%', color: 'text-emerald-600' },
    { label: 'Documentos indexados', valor: '23', cambio: 'estable', color: 'text-slate-500' },
  ];

  const usuariosEjemplo = [
    { nombre: 'Ana Martínez', email: 'ana.martinez@unipamplona.edu.co', rol: 'Estudiante', sesiones: 14 },
    { nombre: 'Carlos López', email: 'carlos.lopez@unipamplona.edu.co', rol: 'Estudiante', sesiones: 8 },
    { nombre: 'José O. Maldonado', email: 'jose.maldonado@unipamplona.edu.co', rol: 'Docente', sesiones: 0 },
    { nombre: 'María Rodríguez', email: 'maria.rodriguez@unipamplona.edu.co', rol: 'Estudiante', sesiones: 22 },
  ];

  return (
    <div className="flex h-screen bg-slate-100">
      <Sidebar usuario={usuario} rol="admin" onLogout={onLogout} onCambiarRol={onCambiarRol} />

      <div className="flex-1 overflow-y-auto">
        <header className="bg-white border-b border-slate-200 px-8 py-5">
          <h1 className="font-serif text-2xl font-bold text-navy-900">Panel de administración</h1>
          <p className="text-sm text-slate-500 mt-1">Visión general del sistema y gestión de usuarios.</p>
        </header>

        <div className="p-8 max-w-6xl">
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
            {stats.map((s, i) => (
              <div key={i} className="bg-white p-5 rounded-xl shadow-sm border border-slate-200">
                <p className="text-xs font-semibold text-slate-500 uppercase tracking-wider">{s.label}</p>
                <div className="flex items-baseline gap-2 mt-2">
                  <span className="font-serif text-3xl font-bold text-navy-900">{s.valor}</span>
                  <span className={`text-xs font-semibold ${s.color}`}>{s.cambio}</span>
                </div>
              </div>
            ))}
          </div>

          <div className="bg-white rounded-xl shadow-sm border border-slate-200 overflow-hidden">
            <div className="px-6 py-4 border-b border-slate-200 flex items-center justify-between">
              <h2 className="font-serif text-lg font-bold text-navy-900">Usuarios</h2>
              <button className="bg-navy-900 hover:bg-navy-800 text-white px-4 py-2 rounded-lg text-sm font-semibold transition">
                + Invitar usuario
              </button>
            </div>
            <table className="w-full">
              <thead className="bg-slate-50 border-b border-slate-200">
                <tr>
                  <th className="text-left px-6 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Nombre</th>
                  <th className="text-left px-6 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Correo</th>
                  <th className="text-left px-6 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Rol</th>
                  <th className="text-left px-6 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Sesiones</th>
                  <th className="text-right px-6 py-3 text-xs font-semibold text-slate-600 uppercase tracking-wider">Acciones</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {usuariosEjemplo.map((u, i) => (
                  <tr key={i} className="hover:bg-slate-50">
                    <td className="px-6 py-4 text-sm font-medium text-slate-800">{u.nombre}</td>
                    <td className="px-6 py-4 text-sm text-slate-500">{u.email}</td>
                    <td className="px-6 py-4">
                      <span className={`text-xs font-semibold px-2 py-1 rounded ${
                        u.rol === 'Docente' ? 'bg-purple-100 text-purple-800' : 'bg-blue-100 text-blue-800'
                      }`}>
                        {u.rol}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-slate-600">{u.sesiones}</td>
                    <td className="px-6 py-4 text-right">
                      <button className="text-xs text-navy-900 hover:underline font-medium mr-3">Editar</button>
                      <button className="text-xs text-red-600 hover:underline font-medium">Suspender</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// APP RAÍZ
// =============================================================================
export default function App() {
  const [sesion, setSesion] = useState(null); // { rol, email }

  if (!sesion) {
    return <LoginView onLogin={(rol, email) => setSesion({ rol, email })} />;
  }

  const cambiarRol = () => {
    const orden = ['estudiante', 'docente', 'admin'];
    const siguiente = orden[(orden.indexOf(sesion.rol) + 1) % orden.length];
    setSesion({ ...sesion, rol: siguiente });
  };

  if (sesion.rol === 'estudiante') {
    return <VistaEstudiante usuario={sesion.email} onLogout={() => setSesion(null)} onCambiarRol={cambiarRol} />;
  }
  if (sesion.rol === 'docente') {
    return <VistaDocente usuario={sesion.email} onLogout={() => setSesion(null)} onCambiarRol={cambiarRol} />;
  }
  return <VistaAdmin usuario={sesion.email} onLogout={() => setSesion(null)} onCambiarRol={cambiarRol} />;
}
