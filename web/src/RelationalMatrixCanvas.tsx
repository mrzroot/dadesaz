import { useEffect, useRef } from "react";

interface RowPulse {
  x0: number;
  y0: number;
  t: number;
  sp: number;
  bend: number;
  r: number;
  token: string;
  color: string;
}

interface Props {
  hostRef: React.RefObject<HTMLElement | null>;
  targetRef: React.RefObject<HTMLElement | null>;
}

const TOKENS = ["seed=42", "1:N FK", "1405-09", "TEST-IR", "شبا", "JSONL"];
const COLORS = ["#818cf8", "#fb923c", "#2dd4bf", "#a78bfa", "#38bdf8"];

export function RelationalMatrixCanvas({ hostRef, targetRef }: Props) {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const pulsesRef = useRef<RowPulse[]>([]);
  const glowRef = useRef(0);

  useEffect(() => {
    const canvas = canvasRef.current;
    const host = hostRef.current;
    if (!canvas || !host) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const rm = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let w = 0;
    let h = 0;
    let dpr = 1;
    let raf = 0;
    let last = performance.now();
    let visible = true;

    const spawnEdge = (): RowPulse => {
      const side = Math.random();
      const x0 = side < 0.5 ? Math.random() * w : side < 0.75 ? -14 : w + 14;
      const y0 = side < 0.5 ? -14 : Math.random() * h;
      return {
        x0,
        y0,
        t: Math.random(),
        sp: 0.14 + Math.random() * 0.12,
        bend: (Math.random() - 0.5) * 240,
        r: 1.9 + Math.random() * 1.9,
        token: TOKENS[Math.floor(Math.random() * TOKENS.length)],
        color: COLORS[Math.floor(Math.random() * COLORS.length)],
      };
    };

    const spawnBurst = (x: number, y: number) => {
      for (let i = 0; i < 18; i += 1) {
        pulsesRef.current.push({
          x0: x + (Math.random() - 0.5) * 28,
          y0: y + (Math.random() - 0.5) * 28,
          t: Math.random() * 0.15,
          sp: 0.68 + Math.random() * 0.35,
          bend: (Math.random() - 0.5) * 250,
          r: 2.1 + Math.random() * 2,
          token: TOKENS[i % TOKENS.length],
          color: COLORS[i % COLORS.length],
        });
      }
      glowRef.current = 1;
    };

    const resize = () => {
      const rect = host.getBoundingClientRect();
      w = Math.max(1, rect.width);
      h = Math.max(1, rect.height);
      dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(w * dpr);
      canvas.height = Math.round(h * dpr);
    };

    const targetCenter = () => {
      const hr = host.getBoundingClientRect();
      const tr = targetRef.current?.getBoundingClientRect();
      if (!tr || tr.width === 0) return { tx: w * 0.32, ty: h * 0.5 };
      return {
        tx: tr.left - hr.left + tr.width * 0.5,
        ty: tr.top - hr.top + tr.height * 0.5,
      };
    };

    const draw = (dt: number) => {
      const dark = document.documentElement.getAttribute("data-theme") === "dark";
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      const { tx, ty } = targetCenter();
      glowRef.current *= Math.pow(0.2, dt);

      // Matrix node lattice
      const step = 44;
      ctx.fillStyle = dark ? "rgba(129, 140, 248, 0.14)" : "rgba(55, 48, 163, 0.11)";
      for (let x = 22; x < w; x += step) {
        for (let y = 22; y < h; y += step) {
          ctx.beginPath();
          ctx.arc(x, y, 1.35, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      const aura = ctx.createRadialGradient(tx, ty, 10, tx, ty, Math.max(250, w * 0.38));
      aura.addColorStop(0, dark ? `rgba(129, 140, 248, ${0.2 + glowRef.current * 0.14})` : "rgba(55, 48, 163, 0.12)");
      aura.addColorStop(0.55, dark ? "rgba(251, 146, 60, 0.08)" : "rgba(15, 118, 110, 0.06)");
      aura.addColorStop(1, "rgba(0,0,0,0)");
      ctx.fillStyle = aura;
      ctx.fillRect(0, 0, w, h);

      const want = w < 720 ? 22 : 42;
      while (pulsesRef.current.length < want) {
        pulsesRef.current.push(spawnEdge());
      }

      for (let i = pulsesRef.current.length - 1; i >= 0; i -= 1) {
        const p = pulsesRef.current[i];
        if (!rm) p.t += p.sp * dt;
        if (p.t >= 1) {
          glowRef.current = Math.min(1, glowRef.current + 0.06);
          if (pulsesRef.current.length > want) {
            pulsesRef.current.splice(i, 1);
          } else {
            pulsesRef.current[i] = { ...spawnEdge(), t: 0 };
          }
          continue;
        }
        const u = p.t;
        const k = u * u * (3 - 2 * u);
        const mx = (p.x0 + tx) * 0.5 + p.bend;
        const my = (p.y0 + ty) * 0.5 - p.bend * 0.45;
        const pt = (q: number) => {
          const a = 1 - q;
          return {
            x: a * a * p.x0 + 2 * a * q * mx + q * q * tx,
            y: a * a * p.y0 + 2 * a * q * my + q * q * ty,
          };
        };
        const cur = pt(k);
        const prev = pt(Math.max(0, k - 0.08));
        ctx.strokeStyle = p.color;
        ctx.globalAlpha = (dark ? 0.48 : 0.36) * (1 - u * 0.35);
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(prev.x, prev.y);
        ctx.lineTo(cur.x, cur.y);
        ctx.stroke();

        ctx.globalAlpha = dark ? 0.9 : 0.78;
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(cur.x, cur.y, p.r, 0, Math.PI * 2);
        ctx.fill();

        if (p.r > 2.9 && w > 820) {
          ctx.font = "600 10px ui-monospace, SFMono-Regular, monospace";
          ctx.textAlign = "left";
          ctx.fillStyle = dark ? "#f3f0ea" : "#1c1917";
          ctx.globalAlpha = 0.65;
          ctx.fillText(p.token, cur.x + 6, cur.y + 3);
        }
        ctx.globalAlpha = 1;
      }
    };

    const tick = (now: number) => {
      const dt = Math.min(0.05, (now - last) / 1000 || 0.016);
      last = now;
      if (!document.hidden && visible) draw(dt);
      if (!rm) raf = requestAnimationFrame(tick);
    };

    const onPointerDown = (e: PointerEvent) => {
      if ((e.target as HTMLElement)?.closest("a, button, input, select")) return;
      const hr = host.getBoundingClientRect();
      spawnBurst(e.clientX - hr.left, e.clientY - hr.top);
    };

    resize();
    draw(0);
    if (!rm) raf = requestAnimationFrame(tick);
    window.addEventListener("resize", resize);
    host.addEventListener("pointerdown", onPointerDown);

    const io =
      "IntersectionObserver" in window
        ? new IntersectionObserver((entries) => {
            visible = entries[0]?.isIntersecting ?? true;
          })
        : null;
    io?.observe(host);

    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener("resize", resize);
      host.removeEventListener("pointerdown", onPointerDown);
      io?.disconnect();
    };
  }, [hostRef, targetRef]);

  return <canvas ref={canvasRef} className="ds-hero-canvas" aria-hidden="true" />;
}
