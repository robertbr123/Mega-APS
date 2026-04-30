/* Alertas sonoros do painel — WebAudio API puro, sem dependências.
   3 níveis: positivo (chime alegre) / alerta (2 beeps) / crítico (3 beeps + tom mais grave).
   Throttle: o mesmo "key" não toca 2x em janela de 10 minutos. */

let _ctx: AudioContext | null = null;
const _ultimo: Map<string, number> = new Map();
const JANELA_MS = 10 * 60 * 1000;

function ctx(): AudioContext {
  if (!_ctx) {
    const Ctor = (window as any).AudioContext || (window as any).webkitAudioContext;
    _ctx = new Ctor();
  }
  return _ctx!;
}

/** Liga o áudio (precisa ser chamado em resposta a um clique do usuário). */
export async function unlockSom(): Promise<void> {
  const c = ctx();
  if (c.state === "suspended") {
    try { await c.resume(); } catch { /* noop */ }
  }
}

function tom(freq: number, dur: number, atDelay = 0, gain = 0.18, type: OscillatorType = "sine") {
  const c = ctx();
  const osc = c.createOscillator();
  const g = c.createGain();
  osc.type = type;
  osc.frequency.value = freq;
  const t0 = c.currentTime + atDelay;
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(gain, t0 + 0.02);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  osc.connect(g).connect(c.destination);
  osc.start(t0);
  osc.stop(t0 + dur + 0.05);
}

function podeTocar(key: string): boolean {
  const agora = Date.now();
  const last = _ultimo.get(key);
  if (last && agora - last < JANELA_MS) return false;
  _ultimo.set(key, agora);
  return true;
}

export function tocarPositivo(key = "positivo"): void {
  if (!podeTocar(key)) return;
  tom(659.25, 0.18, 0.00, 0.16);   // E5
  tom(880.00, 0.22, 0.18, 0.18);   // A5
}

export function tocarAlerta(key = "alerta"): void {
  if (!podeTocar(key)) return;
  tom(740.00, 0.16, 0.00, 0.20, "triangle");
  tom(740.00, 0.16, 0.32, 0.20, "triangle");
}

export function tocarCritico(key = "critico"): void {
  if (!podeTocar(key)) return;
  tom(440.00, 0.20, 0.00, 0.22, "sawtooth");
  tom(330.00, 0.20, 0.28, 0.22, "sawtooth");
  tom(440.00, 0.30, 0.56, 0.22, "sawtooth");
}

/** Wrapper que respeita o flag mute global. */
export function tocar(nivel: "positivo" | "alerta" | "critico", key: string, mutado: boolean) {
  if (mutado) return;
  if (nivel === "positivo") tocarPositivo(key);
  else if (nivel === "alerta") tocarAlerta(key);
  else tocarCritico(key);
}
