import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Inter";
import data from "./data.json";

// Ett FO03-fönster genom kedjan, i simbanor som steg 1-processkartan.
// Värden och XML/STEP-utdrag kommer från data.json (extract_data.py). Offert, mBOM och accept är skisser
// (handskriven XML i QUOTE_XML och ACCEPT_XML): de meddelandena finns inte genererade i testfallet ännu.

const { fontFamily: FONT } = loadFont("normal", { weights: ["400", "600", "700"], subsets: ["latin", "latin-ext"] });
const MONO = "'Cascadia Code', Consolas, 'Courier New', monospace";

// Färger med syfte: blått = utskick, grönt = svar och godkänt, rött = fel/gap,
// gul överstrykning = ID. Aktörerna syns som tunn kant och ljust tonad bana. Resten är gråskala.
const ID_HL = "#fde68a";
const C = {
  bg: "#ffffff",
  panel: "#f8fafc",
  code: "#f8fafc",
  line: "#d1d5db",
  text: "#111827",
  muted: "#6b7280",
  guid: "#111827",
  elementId: "#111827",
  lot: "#111827",
  orderLine: "#111827",
  gtin: "#111827",
  quote: "#111827",
  warn: "#dc2626",
  ok: "#16a34a",
  envelope: "#2563eb",
  done: "#9ca3af",
};
const S = 30;
const d = data;
const LOT = d.catalogue.lot;
const QUOTE_ID = `QUOTE-${LOT}`; // samma referens som make_messages.py skriver i Order
const RADIUS = "8px";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

const Rise: React.FC<{ delay?: number; children: React.ReactNode; style?: React.CSSProperties }> = ({ delay = 0, children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - delay, fps, config: { damping: 200 } });
  return <div style={{ opacity: p, transform: `translateY(${(1 - p) * 18}px)`, ...style }}>{children}</div>;
};

// ---------------------------------------------------------------- former

type ShapeOpts = { seed?: number; stroke?: string; fill?: string; strokeWidth?: number; roughness?: number; dash?: number[] };
const RRect: React.FC<{ x: number; y: number; w: number; h: number; opacity?: number } & ShapeOpts> = ({ x, y, w, h, opacity, stroke, fill, strokeWidth, dash }) => (
  <rect x={x} y={y} width={w} height={h} rx={6} opacity={opacity} fill={fill ?? "none"} stroke={stroke ?? C.line} strokeWidth={strokeWidth ?? 1.5} strokeDasharray={dash?.join(" ")} />
);
const RLine: React.FC<{ x1: number; y1: number; x2: number; y2: number; opacity?: number } & ShapeOpts> = ({ x1, y1, x2, y2, opacity, stroke, strokeWidth, dash }) => (
  <line x1={x1} y1={y1} x2={x2} y2={y2} opacity={opacity} stroke={stroke ?? C.line} strokeWidth={strokeWidth ?? 1.5} strokeDasharray={dash?.join(" ")} strokeLinecap="round" />
);
const RArrowHead: React.FC<{ x: number; y: number; down: boolean; color: string; seed: number }> = ({ x, y, down, color }) => {
  const s = down ? -1 : 1;
  return <polygon points={`${x - 8},${y + s * 13} ${x + 8},${y + s * 13} ${x},${y}`} fill={color} />;
};

// ---------------------------------------------------------------- simbanekartan (som steg 1-processkartan)

// aktör (bana): tunn kant och ljus ton visar avsändaren. Blått/grönt på linjerna = skickar/svar
const ACTOR = ["#7c3aed", "#0891b2", "#ea580c", "#db2777"];
const ACTOR_TINT = ["#faf8ff", "#f5fcfe", "#fffaf5", "#fef7fa"];
const ACTOR_BOX = ["#ffffff", "#ffffff", "#ffffff", "#ffffff"];
const WHO: Record<string, number> = { Projektör: 0, CDE: 1, Köpare: 2, Leverantör: 3 };

const LANES = [
  { title: "1. Designdata", sub: "BIM-modell · projektör" },
  { title: "2. Gemensam datamiljö", sub: "CDE · Interaxo BIM Data" },
  { title: "3. Inköpssystem", sub: "Buying system · köpare" },
  { title: "4. Säljsystem", sub: "Selling system · leverantör" },
];
const LAYERS = [
  { title: "A. Transaktionslager", color: "#9ca3af" },
  { title: "B. Transaktionslager", color: "#9ca3af" },
  { title: "C. Transaktionslager · Peppol eller fil", color: "#9ca3af" },
];
const LANE_H = 72;
const GAP = 28;
const LABEL_W = 300;
const MAP_LEFT = 50;
const MAP_RIGHT = 1870;
const laneTop = (i: number) => 14 + i * (LANE_H + GAP);
const laneMid = (i: number) => laneTop(i) + LANE_H / 2;
const layerMid = (i: number) => laneTop(i) + LANE_H + GAP / 2;
const MAP_H = laneTop(LANES.length) + 6;

// reply: svar från motparten (grönt). Övriga är utskick (gult)
type Col = { doc: string; ref: string; path: number[]; hops: string[]; bom?: string; reply?: boolean };
const COLS: Col[] = [
  { doc: "IFC4", ref: "1.2–2.7", path: [0, 1], hops: ["IFC 1:1"] },
  { doc: "eBOM", ref: "T19 · 2.8", path: [1, 2], hops: ["API"], bom: "eBOM" },
  { doc: "Paket", ref: "3.10–3.11", path: [2], hops: [] },
  { doc: "Förfrågan", ref: "T19 · 3.12", path: [2, 3], hops: ["Peppol XML"] },
  { doc: "mBOM", ref: "4.14", path: [3], hops: [], bom: "mBOM", reply: true },
  { doc: "Offert", ref: "T19 · 4.15", path: [3, 2], hops: ["Peppol XML"], reply: true },
  { doc: "Accept", ref: "T58 · 3.17", path: [2, 3], hops: ["Peppol XML"], reply: true },
  { doc: "Order", ref: "T01", path: [2, 3], hops: ["Peppol XML"] },
  { doc: "Ordersvar", ref: "T76", path: [3, 2], hops: ["Peppol XML"], reply: true },
  { doc: "Följesedel", ref: "T16", path: [3, 2], hops: ["Peppol XML"], reply: true },
  { doc: "Produktdata", ref: "2.19 · ej byggt", path: [2, 1, 0], hops: ["API", "IFC/API"] },
];
const COL = Object.fromEntries(COLS.map((c, i) => [c.doc, i])) as Record<string, number>;
const COL_W = (MAP_RIGHT - MAP_LEFT - LABEL_W) / COLS.length;
const BOX_W = COL_W - 14;
const BOX_H = 48;
const colX = (i: number) => MAP_LEFT + LABEL_W + COL_W * (i + 0.5);

type MapProps = { active?: number; lane?: number; play?: boolean; start?: number; hopLen?: number; spacing?: number };
// när kolumn i skickas och når fram (frame inom scenen); används av kartan och av ljudet
const mapTiming = ({ active = -1, play, start = 12, hopLen = 30, spacing = 60 }: MapProps) => {
  const send = (i: number) => (play ? start + i * spacing : i === active ? start : -1);
  const arrive = (i: number) => send(i) + Math.max(COLS[i].path.length - 1, 1) * hopLen;
  return { send, arrive };
};

const LaneMap: React.FC<MapProps> = ({
  active = -1,
  lane = -1,
  play,
  start = 12,
  hopLen = 30,
  spacing = 60,
}) => {
  const frame = useCurrentFrame();
  const { send, arrive } = mapTiming({ active, play, start, hopLen, spacing });
  const arrival = (i: number) => arrive(i);
  const progress = (i: number) => {
    const len = Math.max(COLS[i].path.length - 1, 1);
    if (play || i === active) return interpolate(frame, [send(i), arrive(i)], [0, len], clamp);
    return i < active ? len : 0;
  };
  return (
    <svg width={1920} height={MAP_H} style={{ display: "block", fontFamily: FONT }}>
      {LANES.map((l, i) => (
        <g key={l.title}>
          <RRect x={MAP_LEFT} y={laneTop(i)} w={MAP_RIGHT - MAP_LEFT} h={LANE_H} seed={11 + i} fill={ACTOR_TINT[i]} stroke={i === lane ? ACTOR[i] : C.line} strokeWidth={i === lane ? 2.6 : 1.6} />
          <rect x={MAP_LEFT + 4} y={laneTop(i) + 6} width={6} height={LANE_H - 12} rx={3} fill={ACTOR[i]} />
          <text x={MAP_LEFT + 20} y={laneTop(i) + 32} fill={C.text} fontSize={24} fontWeight={700}>
            {l.title}
          </text>
          <text x={MAP_LEFT + 20} y={laneTop(i) + 56} fill={C.muted} fontSize={17}>
            {l.sub}
          </text>
        </g>
      ))}
      {LAYERS.map((t, i) => (
        <g key={t.title}>
          <RLine x1={MAP_LEFT + LABEL_W - 10} y1={layerMid(i)} x2={MAP_RIGHT} y2={layerMid(i)} seed={21 + i} stroke={t.color} dash={[10, 8]} strokeWidth={1.8} />
          <rect x={MAP_LEFT + 10} y={layerMid(i) - 11} width={t.title.length * 8.6 + 14} height={22} fill={C.bg} />
          <text x={MAP_LEFT + 16} y={layerMid(i) + 6} fill={t.color} fontSize={16} fontStyle="italic">
            {t.title}
          </text>
        </g>
      ))}
      {COLS.map((c, i) => {
        const hops = c.path.length - 1;
        const t = progress(i);
        const isActive = i === active;
        const reached = play ? t > 0 : i <= active;
        const x = colX(i);
        const y0 = laneMid(c.path[0]);
        const yEnd = laneMid(c.path[hops]);
        const down = yEnd > y0;
        // pilspetsen möter kuvertets kant; kuvertet landar mitt i mottagarens bana
        const tipY = yEnd + (down ? -17 : 17);
        const hot = c.reply ? C.ok : C.envelope;
        const seg = Math.min(Math.floor(t), Math.max(hops - 1, 0));
        const frac = t - seg;
        const ey = hops ? laneMid(c.path[seg]) + (laneMid(c.path[seg + 1]) - laneMid(c.path[seg])) * frac : y0;
        const clipId = `clip-${i}`;
        const pulse = isActive && !hops ? 0.5 + 0.5 * Math.sin(frame / 6) : 0;
        return (
          <g key={c.doc}>
            {hops > 0 && (
              <>
                <RLine x1={x} y1={y0} x2={x} y2={tipY + (down ? -12 : 12)} seed={40 + i} stroke={C.line} strokeWidth={1.4} dash={[4, 6]} opacity={0.6} />
                <clipPath id={clipId}>
                  <rect x={x - 20} y={Math.min(y0, ey)} width={40} height={Math.abs(ey - y0)} />
                </clipPath>
                <g clipPath={`url(#${clipId})`}>
                  <RLine x1={x} y1={y0} x2={x} y2={tipY + (down ? -12 : 12)} seed={60 + i} stroke={hot} strokeWidth={3.2} />
                </g>
                {t >= hops && <RArrowHead x={x} y={tipY} down={down} color={hot} seed={80 + i} />}
                {/* format på varje passage genom ett transaktionslager, ligger kvar */}
                {c.path.slice(0, -1).map((from, h) => {
                  const o = interpolate(t, [h + 0.35, h + 0.65], [0, 1], clamp);
                  const ly = layerMid(Math.min(from, c.path[h + 1]));
                  return (
                    <g key={h} opacity={o}>
                      <rect x={x + 6} y={ly - 12} width={c.hops[h].length * 8.4 + 10} height={22} rx={5} fill={C.bg} />
                      <text x={x + 11} y={ly + 4} fontSize={15} fill={hot}>
                        {c.hops[h]}
                      </text>
                    </g>
                  );
                })}
              </>
            )}
            {/* avsändarens ruta */}
            <g opacity={reached ? 1 : 0.35}>
              {pulse > 0 && <rect x={x - BOX_W / 2 - 6} y={y0 - BOX_H / 2 - 6} width={BOX_W + 12} height={BOX_H + 12} rx={12} fill={hot} opacity={0.15 + pulse * 0.25} />}
              <RRect
                x={x - BOX_W / 2}
                y={y0 - BOX_H / 2}
                w={BOX_W}
                h={BOX_H}
                seed={100 + i}
                fill={ACTOR_BOX[c.path[0]]}
                stroke={reached ? hot : C.done}
                strokeWidth={isActive ? 3.4 : 2.2}
              />
              <text x={x} y={y0 - 2} textAnchor="middle" fontSize={c.doc.length > 9 ? 16 : 19} fontWeight={700} fill={C.text}>
                {c.doc}
              </text>
              <text x={x} y={y0 + 17} textAnchor="middle" fontSize={14} fill={C.muted}>
                {c.ref}
              </text>
            </g>
            {/* kuvert i rörelse; efter ankomst ligger det kvar vid pilspetsen i mottagarens bana */}
            {hops > 0 && t > 0 && (isActive || play || t >= hops) && (() => {
              const landed = t >= hops;
              const cy = landed ? yEnd : ey;
              const pop = landed && (isActive || play) ? 1 + 0.12 * Math.max(0, 1 - (frame - arrival(i)) / 8) : 1;
              return (
                <g transform={`translate(${x} ${cy}) scale(${pop})`}>
                  <RRect x={-62} y={-17} w={124} h={34} seed={120 + i} fill={hot} stroke={hot} />
                  <text x={0} y={6} textAnchor="middle" fontSize={c.doc.length > 9 ? 15 : 18} fontWeight={700} fill="#ffffff">
                    ✉ {c.doc}
                  </text>
                </g>
              );
            })()}
          </g>
        );
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- kodpanel

type Hl = { match: string; color: string };
const HL: Hl[] = [
  { match: d.guid, color: C.guid },
  { match: d.ifc.tag, color: C.elementId },
  { match: LOT, color: C.lot },
  { match: d.despatch.gtin, color: C.gtin },
  { match: QUOTE_ID, color: C.quote },
  { match: `<cbc:ID>${d.catalogue.id}<`, color: C.envelope },
  { match: "S-1042", color: C.elementId },
  { match: `<cbc:ID>${d.order.lineId}</cbc:ID>`, color: C.orderLine },
  { match: `<cbc:LineID>${d.order.lineId}<`, color: C.orderLine },
  { match: `>${d.orderResponse.code}<`, color: C.ok },
  { match: `<cbc:ID>${d.order.id}<`, color: C.orderLine },
];

const CodePanel: React.FC<{ title: string; code: string; start?: number; height?: number; wrapFirst?: boolean; sketch?: boolean }> = ({
  title,
  code,
  start = 20,
  height = 580,
  wrapFirst,
  sketch,
}) => {
  const frame = useCurrentFrame();
  const lines = code.trimEnd().split("\n");
  const lh = Math.min(28, (height - 64) / (lines.length + (wrapFirst ? 2 : 0)));
  const fs = Math.min(20, lh * 0.74);
  const shown = interpolate(frame, [start, start + 45], [0, lines.length], clamp);
  return (
    <div style={{ background: C.code, border: `2px ${sketch ? "dashed" : "solid"} ${sketch ? C.quote : C.line}`, borderRadius: RADIUS, height, overflow: "hidden" }}>
      <div style={{ padding: "10px 22px", borderBottom: `1px solid ${C.line}`, fontSize: 21, color: sketch ? C.quote : C.muted }}>{title}</div>
      <div style={{ padding: "10px 22px", fontFamily: MONO, fontSize: fs, fontVariantLigatures: "none" }}>
        {lines.map((l, i) => {
          const hl = HL.find((h) => l.includes(h.match));
          return (
            <div
              key={i}
              style={{
                lineHeight: `${lh}px`,
                whiteSpace: wrapFirst && i === 0 ? "pre-wrap" : "pre",
                overflow: "hidden",
                textOverflow: "ellipsis",
                color: hl ? C.text : "#374151",
                fontWeight: hl ? 700 : 400,
                background: hl ? ID_HL : undefined,
                borderLeft: "4px solid transparent",
                paddingLeft: 8,
                opacity: i < shown ? 1 : 0,
              }}
            >
              {l}
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ---------------------------------------------------------------- vänsterpanel

type Field = { label: string; value: string; color?: string; missing?: boolean };

const Fields: React.FC<{ fields: Field[]; delay: number }> = ({ fields, delay }) => (
  <div>
    {fields.map((f, i) => (
      <Rise key={f.label} delay={delay + i * 6}>
        <div style={{ display: "flex", alignItems: "baseline", padding: "6px 0", borderBottom: `1.5px dashed ${C.line}` }}>
          <div style={{ width: 280, fontSize: 24, color: C.muted, flexShrink: 0 }}>{f.label}</div>
          <div style={{ fontSize: 23, fontFamily: MONO, color: f.missing ? C.warn : f.color === C.ok ? C.ok : C.text, fontWeight: f.color ? 600 : 400, background: f.color && f.color !== C.ok ? ID_HL : undefined, padding: f.color && f.color !== C.ok ? "0 6px" : undefined, borderRadius: 4 }}>{f.value}</div>
        </div>
      </Rise>
    ))}
  </div>
);

const FormatCard: React.FC<{ fmt: { root: string; customization: string; profile: string }; status: React.ReactNode; delay: number }> = ({ fmt, status, delay }) => (
  <Rise delay={delay}>
    <div style={{ background: C.panel, border: `2px solid ${C.line}`, borderRadius: RADIUS, padding: "10px 20px", fontSize: 22, lineHeight: 1.4 }}>
      <div>
        <span style={{ color: C.muted }}>Format </span>UBL 2.1 XML, rot <span style={{ fontFamily: MONO }}>&lt;{fmt.root}&gt;</span>
      </div>
      <div style={{ fontFamily: MONO, color: C.muted, fontSize: 15 }}>{fmt.customization}</div>
      <div style={{ fontFamily: MONO, color: C.muted, fontSize: 15 }}>{fmt.profile}</div>
      <div>{status}</div>
    </div>
  </Rise>
);

const valid = (bis: string) => (
  <>
    <span style={{ color: C.muted }}>Peppol-validator </span>
    <span style={{ color: C.ok, fontWeight: 700 }}>VALID</span> · {bis}
  </>
);
const profile = (bis: string) => <span style={{ color: C.muted }}>{bis}</span>;

// kartan ritas i ett eget lager ovanför scenerna (se Kedjan), här lämnas bara plats för den
const StepLayout: React.FC<{ heading: string; left: React.ReactNode; right: React.ReactNode }> = ({ heading, left, right }) => (
  <AbsoluteFill>
    <div style={{ height: MAP_H }} />
    <div style={{ display: "flex", gap: 50, padding: "4px 50px 0" }}>
      <div style={{ width: 800, flexShrink: 0 }}>
        <Rise delay={20}>
          <div style={{ fontSize: 40, fontWeight: 700, marginBottom: 4 }}>{heading}</div>
        </Rise>
        {left}
      </div>
      <div style={{ flex: 1, minWidth: 0 }}>{right}</div>
    </div>
  </AbsoluteFill>
);

const Note: React.FC<{ children: React.ReactNode; color?: string; delay: number }> = ({ children, color = C.guid, delay }) => (
  <Rise delay={delay} style={{ marginTop: 14 }}>
    <div style={{ fontSize: 23, lineHeight: 1.35, padding: "10px 18px", border: `2px solid ${color}`, background: C.panel, borderRadius: RADIUS }}>
      {children}
    </div>
  </Rise>
);

// ---------------------------------------------------------------- fönstret

const mm = (v: string | number) => Math.round(Number(v));

const WindowDrawing: React.FC<{ scale?: number }> = ({ scale = 0.33 }) => {
  const frame = useCurrentFrame();
  const w = mm(d.ifc.width);
  const h = mm(d.ifc.height);
  const W = w * scale;
  const H = h * scale;
  const x0 = 80;
  const y0 = 20;
  const f = 18;
  const draw = interpolate(frame, [5, 40], [0, 1], clamp);
  const sym = interpolate(frame, [40, 60], [0, 1], clamp);
  const sash = (x: number, sw: number, hingeLeft: boolean, seed: number) => {
    const hx = hingeLeft ? x : x + sw;
    const ox = hingeLeft ? x + sw : x;
    return (
      <g>
        <RRect x={x} y={y0 + f} w={sw} h={H - 2 * f} seed={seed} stroke={C.text} strokeWidth={2.4} />
        <RRect x={x + 12} y={y0 + f + 12} w={sw - 24} h={H - 2 * f - 24} seed={seed + 1} stroke={C.muted} fill="rgba(37,99,235,0.08)" />
        <g opacity={sym}>
          <RLine x1={ox} y1={y0 + f} x2={hx} y2={y0 + H / 2} seed={seed + 2} stroke={C.envelope} dash={[10, 7]} />
          <RLine x1={hx} y1={y0 + H / 2} x2={ox} y2={y0 + H - f} seed={seed + 3} stroke={C.envelope} dash={[10, 7]} />
        </g>
      </g>
    );
  };
  return (
    <svg width={W + 140} height={H + 100} style={{ fontFamily: FONT }}>
      <g opacity={draw}>
        <RRect x={x0} y={y0} w={W} h={H} seed={201} stroke={C.text} strokeWidth={3.4} />
        {sash(x0 + f, W / 2 - f, true, 210)}
        {sash(x0 + W / 2, W / 2 - f, false, 220)}
        <RLine x1={x0 + W / 2} y1={y0} x2={x0 + W / 2} y2={y0 + H} seed={230} stroke={C.text} strokeWidth={3} />
      </g>
      <g opacity={interpolate(frame, [30, 50], [0, 1], clamp)}>
        <RLine x1={x0} y1={y0 + H + 30} x2={x0 + W} y2={y0 + H + 30} seed={240} stroke={C.muted} />
        <RLine x1={x0 - 30} y1={y0} x2={x0 - 30} y2={y0 + H} seed={241} stroke={C.muted} />
        <text x={x0 + W / 2} y={y0 + H + 64} textAnchor="middle" fill={C.text} fontSize={26}>
          {w} mm
        </text>
        <text x={x0 - 44} y={y0 + H / 2} textAnchor="middle" fill={C.text} fontSize={26} transform={`rotate(-90 ${x0 - 44} ${y0 + H / 2})`}>
          {h} mm
        </text>
      </g>
    </svg>
  );
};

const STEP: string[] = d.step?.lines ?? [];
const stepValue = (re: RegExp) => STEP.map((l) => l.match(re)?.[1]).find(Boolean) ?? "0";
const overallH = mm(stepValue(/IFCWINDOW\(.*?,'\d+',([\d.]+),/));
const overallW = mm(stepValue(/IFCWINDOW\(.*?,'\d+',[\d.]+,([\d.]+),/));

const WindowScene = () => (
  <StepLayout
    heading={`Fönstret: ${d.ifc.typeId}, 2-luft ${d.ifc.typeName.toLowerCase()}`}
    left={
      <>
        <Fields
          delay={26}
          fields={[
            { label: "IFC-klass", value: `${d.ifc.class} (.WINDOW.)` },
            { label: "OverallWidth × Height", value: `${overallW} × ${overallH} mm` },
            { label: "Qto Width × Height", value: `${mm(d.ifc.width)} × ${mm(d.ifc.height)} mm` },
            { label: "Area", value: `${Number(d.ifc.area).toFixed(2).replace(".", ",")} m²` },
            { label: "BSAB · AMA", value: `${d.ifc.bsab} · ${d.ifc.bsabwr}` },
            { label: "Placering", value: `${d.ifc.storey}, lgh ${d.ifc.apartment}` },
            { label: "MMI", value: "375" },
          ]}
        />
        <Note delay={80} color={C.envelope}>
          Projektörens krav i TB 11.1 (42.DB), finns inte i modellen: Uw ≤ 0,9 W/m²K, trä med utvändig aluminiumbeklädnad, prestandadeklaration enligt SS-EN 14351-1, säkerhetsbeslag.
        </Note>
      </>
    }
    right={
      <div style={{ display: "flex", justifyContent: "center" }}>
        <WindowDrawing />
      </div>
    }
  />
);

const IfcScene = () => (
  <StepLayout
    heading="IFC-exporten till CDE"
    left={
      <>
        <Fields
          delay={26}
          fields={[
            { label: "GlobalId", value: d.guid, color: C.guid },
            { label: "AuthoringToolId (Tag)", value: d.ifc.tag, color: C.elementId },
            { label: "BIP.TypeID", value: d.ifc.typeId },
            { label: "BIP.LotNumberID", value: LOT, color: C.lot },
          ]}
        />
        <Note delay={70}>
          IFC4 Reference View ur BIM-modellen, STEP-format (ISO 10303-21). Modellens element-ID skrivs till <span style={{ fontFamily: MONO }}>IfcWindow.Tag</span> och blir
          AuthoringToolId. Pset <b>BIP</b> bär typ, BSAB, våning, MMI och inköpspaket.
        </Note>
      </>
    }
    right={<CodePanel title="A-40-V-00_Hus2_klassisk.ifc (utdrag)" code={STEP.join("\n")} wrapFirst start={30} />}
  />
);

// ---------------------------------------------------------------- översikt och titel

const Title = () => (
  <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", textAlign: "center" }}>
    <Rise>
      <div style={{ fontSize: 34, color: C.muted, letterSpacing: 3 }}>BIM2BOM STEG 2 · SBUF HUS 2 · TESTFALL TF1</div>
    </Rise>
    <Rise delay={8}>
      <div style={{ fontSize: 104, fontWeight: 700, marginTop: 16 }}>Ett fönster genom BIM2BOM</div>
    </Rise>
    <Rise delay={18}>
      <div style={{ fontSize: 40, color: C.muted, marginTop: 20 }}>Från BIM-modellen via inköp och leverantör till leverans, och tillbaka</div>
    </Rise>
  </AbsoluteFill>
);

// exempel på leverantörens recept med pris per receptrad
const MBOM_CHILDREN = [
  { name: "Karm och båge, furu/alu", id: "S-10421", qty: "1 st", price: 6200 },
  { name: "Isolerglas, 3-glas Ug 0,5", id: "S-10422", qty: "2 st", price: 3900 },
  { name: "Beslag, säkerhetsbeslag", id: "S-10423", qty: "1 sats", price: 1350 },
  { name: "Droppbleck 16M (DPB02)", id: "S-10424", qty: "1,6 m", price: 1000 },
];
const kr = (n: number) => n.toLocaleString("sv-SE").replace(/\u00a0/g, " ");
const PRICE_TOTAL = kr(MBOM_CHILDREN.reduce((n, c) => n + c.price, 0));

// ---------------------------------------------------------------- fönstret som nav: data läggs på i takt med meddelandena

const RPoly: React.FC<{ pts: [number, number][]; opacity?: number } & ShapeOpts> = ({ pts, opacity, stroke, fill, strokeWidth }) => (
  <polygon points={pts.map((q) => q.join(",")).join(" ")} opacity={opacity} fill={fill ?? "none"} stroke={stroke ?? C.line} strokeWidth={strokeWidth ?? 1.5} strokeLinejoin="round" />
);

// fönster i 3D, något vridet kring lodaxeln: u = bredd, v = höjd, w = djup (meter)
const IsoWindow: React.FC<{ cx: number; cy: number; s: number; glow: number }> = ({ cx, cy, s, glow }) => {
  const L = Number(d.ifc.width) / 1000;
  const H = Number(d.ifc.height) / 1000;
  const D = 0.16;
  const f = 0.07;
  const th = 0.45;
  const P = (u: number, v: number, w: number): [number, number] => {
    const x = (u - L / 2) * Math.cos(th) + w * Math.sin(th);
    const z = -(u - L / 2) * Math.sin(th) + w * Math.cos(th);
    return [cx + x * s, cy - v * s + z * s * 0.28];
  };
  const face = (pts: [number, number, number][]) => pts.map(([u, v, w]) => P(u, v, w));
  const quad = (u0: number, u1: number, v0: number, v1: number): [number, number][] => face([[u0, v0, 0], [u1, v0, 0], [u1, v1, 0], [u0, v1, 0]]);
  const [gx, gy] = P(L / 2, H / 2, 0);
  // sidan som syns beror på vridningen
  const sideU = Math.sin(th) > 0 ? 0 : L;
  const pane = (u0: number, u1: number, hingeLeft: boolean, seed: number) => {
    const hu = hingeLeft ? u0 : u1;
    const ou = hingeLeft ? u1 : u0;
    const [a1, a2, a3] = [P(ou, f, 0), P(hu, H / 2, 0), P(ou, H - f, 0)];
    return (
      <g>
        <RPoly pts={quad(u0, u1, f, H - f)} seed={seed} stroke={C.text} fill="rgba(37,99,235,0.08)" strokeWidth={2} />
        <RLine x1={a1[0]} y1={a1[1]} x2={a2[0]} y2={a2[1]} seed={seed + 1} stroke={C.envelope} dash={[8, 6]} />
        <RLine x1={a2[0]} y1={a2[1]} x2={a3[0]} y2={a3[1]} seed={seed + 2} stroke={C.envelope} dash={[8, 6]} />
      </g>
    );
  };
  return (
    <g>
      <ellipse cx={gx} cy={gy} rx={150 + glow * 30} ry={160 + glow * 30} fill={C.envelope} opacity={0.04 + glow * 0.1} />
      <RPoly pts={face([[sideU, 0, 0], [sideU, H, 0], [sideU, H, D], [sideU, 0, D]])} seed={501} stroke={C.text} fill="#e5e7eb" />
      <RPoly pts={face([[0, H, 0], [L, H, 0], [L, H, D], [0, H, D]])} seed={502} stroke={C.text} fill="#f3f4f6" />
      <RPoly pts={quad(0, L, 0, H)} seed={503} stroke={C.text} fill="#ffffff" strokeWidth={2.6} />
      {pane(f, L / 2 - f / 3, true, 510)}
      {pane(L / 2 + f / 3, L - f, false, 520)}
    </g>
  );
};

type HubTag = { col: string; who: string; label: string; value: string[] };
const HUB_TAGS: HubTag[] = [
  { col: "IFC4", who: "Projektör", label: "Identitet", value: [`GlobalId ${d.guid}`, `AuthoringToolId ${d.ifc.tag}`] },
  { col: "IFC4", who: "Projektör", label: "Typ och mått", value: [`${d.ifc.typeId} · ${mm(d.ifc.width)} × ${mm(d.ifc.height)}`, `BSAB ${d.ifc.bsab} · ${d.ifc.storey}`] },
  { col: "eBOM", who: "CDE", label: "eBOM-rad", value: ["CatalogueLine", "ID = GlobalId"] },
  { col: "Paket", who: "Köpare", label: "Inköpspaket", value: [LOT] },
  { col: "Paket", who: "Köpare", label: "Recept", value: ["+ droppbleck DPB02", "kopplat till fönstret"] },
  { col: "IFC4", who: "Projektör", label: "Krav (TB 11.1)", value: ["Uw ≤ 0,9 W/m²K", "trä/alu · SS-EN 14351-1"] },
  { col: "mBOM", who: "Leverantör", label: "mBOM med recept", value: ["karm · 3-glas · beslag", "+ droppbleck 16M"] },
  { col: "Offert", who: "Leverantör", label: "Offert", value: [`${PRICE_TOTAL} kr/st · Uw 0,8`, `GTIN ${d.despatch.gtin}`] },
  { col: "Accept", who: "Köpare", label: "Accepterad", value: [QUOTE_ID] },
  { col: "Order", who: "Köpare", label: "Order", value: [d.order.id, `orderrad ${d.order.lineId}`] },
  { col: "Ordersvar", who: "Leverantör", label: "Ordersvar", value: [`${d.orderResponse.code} accepterad`] },
  { col: "Följesedel", who: "Leverantör", label: "Levererad", value: [d.despatch.date, `GTIN ${d.despatch.gtin}`] },
  { col: "Produktdata", who: "CDE", label: "Till modellen", value: ["GTIN och status", "på objektet (ej byggt)"] },
];

const HUB_H = 560;
const TAG_W = 330;
const TAG_H = 92;
// en kolumn per bidragare, i tidsordning uppifrån och ned
const HUB_COLS = ["Projektör", "CDE", "Köpare", "Leverantör"];
const HUB_COL_X = [60, 430, 1160, 1530];
const HUB_ROW0 = 44;
const HUB_ROW = 124;
const hubSlot = (i: number): [number, number] => {
  const who = HUB_TAGS[i].who;
  const row = HUB_TAGS.slice(0, i).filter((t) => t.who === who).length;
  return [HUB_COL_X[HUB_COLS.indexOf(who)], HUB_ROW0 + row * HUB_ROW];
};

const WindowHub: React.FC<{ start: number; spacing: number; hopLen: number }> = ({ start, spacing, hopLen }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const arrive = (col: string) => {
    const i = COL[col];
    return start + i * spacing + Math.max(COLS[i].path.length - 1, 1) * hopLen;
  };
  const shown = HUB_TAGS.filter((t) => frame >= arrive(t.col)).length;
  const cx = 960; // fönstrets mittlinje
  const cy = 420;
  const target: [number, number] = [cx, cy - 110];
  return (
    <svg width={1920} height={HUB_H} style={{ display: "block", fontFamily: FONT }}>
      {HUB_COLS.map((who, k) => {
        const first = HUB_TAGS.find((t) => t.who === who)!;
        const o = interpolate(frame, [arrive(first.col) - 10, arrive(first.col)], [0, 1], clamp);
        const x = HUB_COL_X[k];
        const rows = HUB_TAGS.filter((t) => t.who === who).length;
        return (
          <g key={who} opacity={o}>
            <rect x={x - 10} y={6} width={TAG_W + 20} height={HUB_ROW0 + rows * HUB_ROW - 18} rx={10} fill={ACTOR_TINT[WHO[who]]} stroke={ACTOR[WHO[who]]} strokeOpacity={0.35} />
            <text x={x + 4} y={32} fontSize={20} fontWeight={700} fill={ACTOR[WHO[who]]}>
              {who}
            </text>
          </g>
        );
      })}
      {HUB_TAGS.map((t, i) => {
        const [x, y] = hubSlot(i);
        const p = spring({ frame: frame - arrive(t.col), fps, config: { damping: 200 } });
        const ex = x < 960 ? x + TAG_W : x;
        const ey = y + TAG_H / 2;
        const kind = COLS[COL[t.col]].reply ? C.ok : C.envelope;
        return (
          <g key={`l-${i}`} opacity={p}>
            <clipPath id={`hub-${i}`}>
              <rect x={Math.min(ex, target[0]) - 10} y={0} width={Math.abs(target[0] - ex) * p + 20} height={HUB_H} transform={x < 960 ? undefined : `translate(${(1 - p) * Math.abs(target[0] - ex)} 0)`} />
            </clipPath>
            <g clipPath={`url(#hub-${i})`}>
              <RLine x1={ex} y1={ey} x2={target[0]} y2={target[1] + ((i % 5) - 2) * 22} seed={600 + i} stroke={C.done} strokeWidth={1.5} opacity={0.8} />
            </g>
          </g>
        );
      })}
      <IsoWindow cx={cx} cy={cy} s={140} glow={shown / HUB_TAGS.length} />
      <text x={960} y={HUB_H - 36} textAnchor="middle" fontSize={22} fontWeight={700} fill={C.text}>
        {d.ifc.typeId} · lgh {d.ifc.apartment}
      </text>
      <text x={960} y={HUB_H - 14} textAnchor="middle" fontSize={17} fontFamily={MONO} fill={C.guid}>
        {d.guid}
      </text>
      {HUB_TAGS.map((t, i) => {
        const [x, y] = hubSlot(i);
        const p = spring({ frame: frame - arrive(t.col), fps, config: { damping: 14, mass: 0.6 } });
        const kind = COLS[COL[t.col]].reply ? C.ok : C.envelope;
        return (
          <g key={`t-${i}`} opacity={Math.min(p, 1)} transform={`translate(${x + TAG_W / 2} ${y + TAG_H / 2}) scale(${0.85 + 0.15 * Math.min(p, 1.05)}) translate(${-(x + TAG_W / 2)} ${-(y + TAG_H / 2)})`}>
            <RRect x={x} y={y} w={TAG_W} h={TAG_H} seed={700 + i} fill="#ffffff" stroke={C.line} strokeWidth={1.5} />
            <rect x={x + 3} y={y + 6} width={5} height={TAG_H - 12} rx={2.5} fill={ACTOR[WHO[t.who]]} />
            <text x={x + 18} y={y + 26} fontSize={16} fontWeight={700} fill={ACTOR[WHO[t.who]]}>
              <tspan fontSize={20} fontWeight={700} fill={C.text}>
                {t.label}
              </tspan>
            </text>
            {t.value.map((v, j) => (
              <text key={j} x={x + 18} y={y + 52 + j * 24} fontSize={15} fontFamily={MONO} fill={C.text}>
                {v}
              </text>
            ))}
          </g>
        );
      })}
    </svg>
  );
};

const OVERVIEW_SPACING = 62;
const OVERVIEW_MAP: MapProps = { play: true, start: 30, spacing: OVERVIEW_SPACING, hopLen: 26 };
const Overview = () => (
  <AbsoluteFill>
    <div style={{ padding: "28px 50px 6px" }}>
      <Rise>
        <div style={{ display: "flex", alignItems: "baseline", gap: 40 }}>
          <div style={{ fontSize: 50, fontWeight: 700 }}>Systemen och meddelandena mellan dem</div>
          <div style={{ fontSize: 26 }}>
            <span style={{ color: C.envelope }}>■ blått = skickar</span> &nbsp; <span style={{ color: C.ok }}>■ grönt = svar</span>
          </div>
        </div>
      </Rise>
    </div>
    <LaneMap {...OVERVIEW_MAP} />
    <WindowHub start={30} spacing={OVERVIEW_SPACING} hopLen={26} />
  </AbsoluteFill>
);

// ---------------------------------------------------------------- inköpssystemet

const windowsTotal = d.lots.reduce((n, l) => n + l.windows, 0);
const dripTotal = d.lots.reduce((n, l) => n + l.drip, 0);

const EbomScene = () => (
  <StepLayout
    heading="eBOM till inköpssystemet"
    left={
      <>
        <Fields
          delay={26}
          fields={[
            { label: "Från", value: "CDE, IFC-revisionen" },
            { label: "Rader", value: `${d.catalogue.lines}, en per objekt` },
            { label: "Varav", value: `${windowsTotal} fönster, ${dripTotal} droppbleck` },
            { label: "Filter", value: "BIP.MMI ≥ 375" },
            { label: "Radens ID", value: d.catalogue.lineId, color: C.guid },
            { label: "AuthoringToolId", value: d.catalogue.authoringToolId, color: C.elementId },
          ]}
        />
        <Note delay={74} color={C.quote}>
          <b>eBOM (Engineering BOM):</b> köparens lista över vad modellen innehåller. Formatet är en Catalogue (T19), och varje rad pekar tillbaka på objektet.
        </Note>
      </>
    }
    right={<CodePanel title="TF1-fonster-MTO/xml/catalogue.xml · CatalogueLine" code={d.xml.catalogue} start={50} />}
  />
);

// trädet: eBOM -> paket per material och tillverkare -> avrop per plan
const LotTree: React.FC = () => {
  const frame = useCurrentFrame();
  const W = 960;
  const step = (i: number) => interpolate(frame, [30 + i * 25, 50 + i * 25], [0, 1], clamp);
  const groups = [
    { title: "Fönster och fönsterdörrar", sub: `trä/alu · ${windowsTotal} rader`, who: "→ fönstertillverkare (MTO)", key: "windows" as const, x: 20 },
    { title: "Droppbleck", sub: `plåt RAL 8004 · ${dripTotal} rader`, who: "→ plåtleverantör (MTS)", key: "drip" as const, x: W / 2 + 10 },
  ];
  const gw = W / 2 - 30;
  return (
    <svg width={W} height={580} style={{ fontFamily: FONT }}>
      <g opacity={step(0)}>
        <RRect x={W / 2 - 170} y={10} w={340} h={64} seed={301} fill="#ffffff" stroke={C.quote} strokeWidth={2.4} />
        <text x={W / 2} y={40} textAnchor="middle" fontSize={26} fontWeight={700} fill={C.text}>
          eBOM · TF1
        </text>
        <text x={W / 2} y={64} textAnchor="middle" fontSize={19} fill={C.muted}>
          {d.catalogue.lines} rader från CDE
        </text>
      </g>
      {groups.map((g, gi) => (
        <g key={g.key} opacity={step(1 + gi * 0.5)}>
          <RLine x1={W / 2} y1={74} x2={g.x + gw / 2} y2={136} seed={310 + gi} stroke={C.done} strokeWidth={2} />
          <RRect x={g.x} y={136} w={gw} h={96} seed={320 + gi} fill="#ffffff" stroke={C.done} strokeWidth={2} />
          <text x={g.x + gw / 2} y={168} textAnchor="middle" fontSize={25} fontWeight={700} fill={C.text}>
            {g.title}
          </text>
          <text x={g.x + gw / 2} y={194} textAnchor="middle" fontSize={19} fill={C.muted}>
            {g.sub}
          </text>
          <text x={g.x + gw / 2} y={220} textAnchor="middle" fontSize={19} fill={C.envelope}>
            {g.who}
          </text>
        </g>
      ))}
      {groups.map((g, gi) =>
        d.lots.map((l, li) => {
          const cw = (gw - 5 * 8) / 6;
          const cx = g.x + li * (cw + 8);
          const mine = l.lot === LOT && g.key === "windows";
          const plan = l.lot.split("-").pop();
          return (
            <g key={`${g.key}-${l.lot}`} opacity={step(3 + li * 0.25)}>
              <RLine x1={g.x + gw / 2} y1={232} x2={cx + cw / 2} y2={306} seed={340 + gi * 10 + li} stroke={C.line} strokeWidth={1.3} />
              <RRect x={cx} y={306} w={cw} h={74} seed={360 + gi * 10 + li} fill={mine ? ID_HL : "#ffffff"} stroke={mine ? C.lot : C.line} strokeWidth={mine ? 2.8 : 1.4} />
              <text x={cx + cw / 2} y={336} textAnchor="middle" fontSize={19} fontWeight={700} fontFamily={MONO} fill={mine ? C.lot : C.text}>
                {plan}
              </text>
              <text x={cx + cw / 2} y={364} textAnchor="middle" fontSize={18} fill={C.muted}>
                {l[g.key]} st
              </text>
            </g>
          );
        }),
      )}
      <g opacity={step(1)}>
        <rect x={W / 2 - 170} y={94} width={340} height={28} rx={6} fill={C.bg} />
        <text x={W / 2} y={115} textAnchor="middle" fontSize={22} fill={C.envelope}>
          delas per material och tillverkare
        </text>
      </g>
      <g opacity={step(2.5)}>
        <rect x={W / 2 - 160} y={258} width={320} height={28} rx={6} fill={C.bg} />
        <text x={W / 2} y={279} textAnchor="middle" fontSize={22} fill={C.envelope}>
          avropas per plan (leveransetapp)
        </text>
      </g>
      <g opacity={step(5)}>
        <text x={groups[0].x + gw / 6} y={420} fontSize={22} fill={C.lot}>
          ↑ vårt fönster: <tspan fontFamily={MONO}>{LOT}</tspan>
        </text>
      </g>
      <g opacity={step(6)}>
        <RRect x={20} y={450} w={W - 40} h={110} seed={390} stroke={C.warn} dash={[8, 6]} strokeWidth={2} />
        <text x={40} y={488} fontSize={22} fill={C.text}>
          I testdatan är LotNumberID satt per plan och omfattar både fönster och droppbleck
        </text>
        <text x={40} y={518} fontSize={22} fill={C.text}>
          (<tspan fontFamily={MONO}>{LOT}</tspan>: 72 rader). Förslag till AP1: ett paket per tillverkare och plan,
        </text>
        <text x={40} y={548} fontSize={22} fill={C.text}>
          t.ex. <tspan fontFamily={MONO}>TF1-FONSTER-P11</tspan> och <tspan fontFamily={MONO}>TF1-PLAT-P11</tspan>.
        </text>
      </g>
    </svg>
  );
};

const LotScene = () => (
  <StepLayout
    heading="Inköpssystemet skapar inköpspaket"
    left={
      <>
        <Fields
          delay={26}
          fields={[
            { label: "Indelning", value: "material och tillverkare" },
            { label: "Därefter", value: "avrop per plan" },
            { label: "Nyckel", value: "LotNumberID", color: C.lot },
            { label: "Bärs i", value: "ItemInstance/LotIdentification" },
            { label: "Recept", value: "köparens tillägg (3.10)" },
          ]}
        />
        <Note delay={74} color={C.envelope}>
          Exempel på hur ett inköpssystem arbetar (processkartan 3.10–3.11): eBOM kompletteras med recept och delas i paket som går till olika tillverkare. Varje paket blir en
          egen förfrågan.
        </Note>
      </>
    }
    right={<LotTree />}
  />
);

// Förfrågan som hel Catalogue: rubrik, hopfällda parter, vår rad och resten som kommentar
const NL = String.fromCharCode(10);
const REQUEST_XML = (() => {
  const head = d.xml.catalogueHeader
    .trimEnd()
    .split(NL)
    .filter((l) => !/CustomizationID|ProfileID|IssueDate|ValidityPeriod|StartDate|EndDate/.test(l) && l.trim() !== "</Catalogue>");
  const line = d.xml.catalogue
    .trimEnd()
    .split(NL)
    .filter((l) => !/Orderable|Keyword/.test(l));
  // SellersItemIdentification-blocket tas bort, det är samma TypeID som BuyersItemIdentification
  const i = line.findIndex((l) => l.includes("<cac:SellersItemIdentification>"));
  if (i >= 0) line.splice(i, 3);
  return [
    ...head,
    "  <cac:ProviderParty>…</cac:ProviderParty>",
    "  <cac:ReceiverParty>…</cac:ReceiverParty>",
    ...line.map((l) => "  " + l),
    `  <!-- ${d.catalogue.lines - 1} rader till -->`,
    "</Catalogue>",
  ].join(NL);
})();

const RequestScene = () => (
  <StepLayout
    heading={`Offertförfrågan ${d.catalogue.id}`}
    left={
      <>
        <FormatCard fmt={d.format.catalogue} status={valid("BIS Catalogue 3.2")} delay={24} />
        <Fields
          delay={34}
          fields={[
            { label: "Till", value: "fönstertillverkaren" },
            { label: "Rader", value: `${d.catalogue.lines} i ${d.lots.length} paket` },
            { label: "ActionCode", value: "Add" },
            { label: "Vårt fönster", value: LOT, color: C.lot },
          ]}
        />
        <Note delay={70}>Förfrågan är en Catalogue med köparens rader och projektörens krav ur TB. Leverantören svarar med en offert i samma format.</Note>
      </>
    }
    right={<CodePanel title="TF1-fonster-MTO/xml/catalogue.xml (utdrag)" code={REQUEST_XML} start={55} height={620} />}
  />
);

// ---------------------------------------------------------------- leverantören: mBOM och offert


const MbomTree: React.FC = () => {
  const frame = useCurrentFrame();
  const step = (i: number) => interpolate(frame, [30 + i * 22, 50 + i * 22], [0, 1], clamp);
  return (
    <svg width={960} height={580} style={{ fontFamily: FONT }}>
      <g opacity={step(0)}>
        <RRect x={10} y={20} w={360} h={150} seed={401} fill="#ffffff" stroke={C.quote} strokeWidth={2.2} />
        <text x={30} y={56} fontSize={24} fontWeight={700} fill={C.text}>
          eBOM-rad (från köparen)
        </text>
        <text x={30} y={90} fontSize={21} fill={C.text}>
          {d.ifc.typeId} · 1 st
        </text>
        <text x={30} y={120} fontSize={18} fontFamily={MONO} fill={C.guid}>
          {d.guid}
        </text>
        <text x={30} y={148} fontSize={18} fontFamily={MONO} fill={C.elementId}>
          AuthoringToolId {d.ifc.tag}
        </text>
      </g>
      <g opacity={step(1)}>
        <RLine x1={370} y1={95} x2={450} y2={95} seed={402} stroke={C.envelope} strokeWidth={2.6} />
        <text x={410} y={196} textAnchor="middle" fontSize={17} fill={C.envelope}>
          bryts ned
        </text>
        <RRect x={450} y={20} w={490} h={110} seed={403} fill="#ffffff" stroke={C.quote} strokeWidth={2.6} />
        <text x={470} y={56} fontSize={25} fontWeight={700} fill={C.text}>
          mBOM: fönster {d.ifc.typeId}, 1580 × 1680
        </text>
        <text x={470} y={86} fontSize={18} fontFamily={MONO} fill={C.guid}>
          samma GlobalId/CDEGuid
        </text>
        <text x={470} y={112} fontSize={18} fontFamily={MONO} fill={C.gtin}>
          GTIN {d.despatch.gtin}
        </text>
      </g>
      {MBOM_CHILDREN.map((c, i) => (
        <g key={c.id} opacity={step(2 + i * 0.6)}>
          <RLine x1={490} y1={130} x2={490} y2={200 + i * 72} seed={410 + i} stroke={C.done} strokeWidth={1.6} />
          <RLine x1={490} y1={200 + i * 72} x2={520} y2={200 + i * 72} seed={420 + i} stroke={C.done} strokeWidth={1.6} />
          <RRect x={520} y={172 + i * 72} w={420} h={58} seed={430 + i} fill="#ffffff" stroke={C.line} />
          <text x={538} y={198 + i * 72} fontSize={21} fill={C.text}>
            {c.name}
          </text>
          <text x={538} y={220 + i * 72} fontSize={16} fontFamily={MONO} fill={C.elementId}>
            {c.qty} · AuthoringToolId {c.id}
          </text>
          <text x={926} y={198 + i * 72} textAnchor="end" fontSize={21} fontFamily={MONO} fill={C.text}>
            {kr(c.price)} kr
          </text>
        </g>
      ))}
      <g opacity={step(4.6)}>
        <RLine x1={720} y1={464} x2={940} y2={464} seed={450} stroke={C.text} strokeWidth={1.6} />
        <text x={538} y={496} fontSize={22} fontWeight={700} fill={C.text}>
          Pris i offerten
        </text>
        <text x={926} y={496} textAnchor="end" fontSize={23} fontFamily={MONO} fontWeight={700} fill={C.ok}>
          {PRICE_TOTAL} kr/st
        </text>
      </g>
      <text x={520} y={160} fontSize={18} fill={ACTOR[3]} opacity={step(2)}>
        Leverantörens recept
      </text>
      <g opacity={step(5)}>
        {["Barnraderna har samma", "GlobalId och CDEGuid som", "fönstret, men eget", "AuthoringToolId från säljsystemet.", "", "Så kan mBOM spåras tillbaka", "mot eBOM och modellen."].map(
          (t, i) => (
            <text key={i} x={10} y={240 + i * 28} fontSize={22} fill={C.muted}>
              {t}
            </text>
          ),
        )}
      </g>
    </svg>
  );
};

const MbomScene = () => (
  <StepLayout
    heading="Leverantören bygger sin mBOM"
    left={
      <>
        <Fields
          delay={26}
          fields={[
            { label: "Var", value: "säljsystemet (4.14)" },
            { label: "Utgår från", value: "förfrågans eBOM-rader" },
            { label: "Barnrader", value: "egna AuthoringToolId" },
            { label: "Koppling", value: "ComponentRelatedItem" },
            { label: "Gemensam nyckel", value: "GlobalId / CDEGuid", color: C.guid },
          ]}
        />
        <Note delay={74} color={C.quote}>
          <b>mBOM (Manufacturing BOM):</b> leverantörens nedbrytning i det som faktiskt tillverkas och levereras, med recept. Den följer med i offerten tillbaka till köparen.
        </Note>
      </>
    }
    right={<MbomTree />}
  />
);

const QUOTE_XML = `<cac:CatalogueLine>
  <cbc:ID>${d.guid}</cbc:ID>
  <cbc:ActionCode>Add</cbc:ActionCode>
  <cbc:OrderableUnit>C62</cbc:OrderableUnit>
  <cac:ComponentRelatedItem>
    <cbc:ID>S-10422</cbc:ID>
    <cbc:Quantity unitCode="C62">1</cbc:Quantity>
  </cac:ComponentRelatedItem>
  <cac:RequiredItemLocationQuantity>
    <cac:Price>
      <cbc:PriceAmount currencyID="SEK">${MBOM_CHILDREN.reduce((n, c) => n + c.price, 0)}.00</cbc:PriceAmount>
    </cac:Price>
  </cac:RequiredItemLocationQuantity>
  <cac:Item>
    <cbc:Name>Fönster 2-luft 16x14 inåtgående</cbc:Name>
    <cac:SellersItemIdentification>
      <cbc:ID>…</cbc:ID>
    </cac:SellersItemIdentification>
    <cac:StandardItemIdentification>
      <cbc:ID schemeID="0160">${d.despatch.gtin}</cbc:ID>
    </cac:StandardItemIdentification>
    <cac:AdditionalItemProperty>
      <cbc:Name>CDEGuid</cbc:Name>
      <cbc:Value>${d.guid}</cbc:Value>
    </cac:AdditionalItemProperty>
    <cac:AdditionalItemProperty>
      <cbc:Name>Uw</cbc:Name>
      <cbc:Value>0,8</cbc:Value>
    </cac:AdditionalItemProperty>
  </cac:Item>
</cac:CatalogueLine>`;

const QuoteScene = () => (
  <StepLayout
    heading={`Offert ${QUOTE_ID}`}
    left={
      <>
        <FormatCard fmt={{ root: "Catalogue", customization: d.format.catalogue.customization, profile: d.format.catalogue.profile }} status={profile("BIS Catalogue 3.2")} delay={24} />
        <Fields
          delay={34}
          fields={[
            { label: "Från", value: "fönstertillverkaren" },
            { label: "Innehåll", value: "recept, GTIN, Uw 0,8" },
            { label: "Pris", value: `${PRICE_TOTAL} kr/st`, color: C.ok },
            { label: "Raden", value: d.guid, color: C.guid },
            { label: "Offert-ID", value: QUOTE_ID, color: C.quote },
          ]}
        />
        <Note delay={74}>Offerten är också en Catalogue. Raden behåller köparens GlobalId, så offerten kan matchas mot eBOM och modellen.</Note>
      </>
    }
    right={<CodePanel title="Offert · CatalogueLine" code={QUOTE_XML} start={55} />}
  />
);

const ACCEPT_XML = `<ApplicationResponse>
  <cbc:CustomizationID>urn:fdc:peppol.eu:poacc:trns:catalogue_response:3</cbc:CustomizationID>
  <cbc:ProfileID>${d.format.catalogue.profile}</cbc:ProfileID>
  <cbc:ID>CR-${QUOTE_ID}</cbc:ID>
  <cbc:IssueDate>…</cbc:IssueDate>
  <cac:DocumentResponse>
    <cac:Response>
      <cbc:ResponseCode>AP</cbc:ResponseCode>
    </cac:Response>
    <cac:DocumentReference>
      <cbc:ID>${QUOTE_ID}</cbc:ID>
    </cac:DocumentReference>
  </cac:DocumentResponse>
</ApplicationResponse>`;

const AcceptScene = () => (
  <StepLayout
    heading="Köparen accepterar offerten"
    left={
      <>
        <FormatCard
          fmt={{ root: "ApplicationResponse", customization: "urn:fdc:peppol.eu:poacc:trns:catalogue_response:3", profile: d.format.catalogue.profile }}
          status={profile("BIS Catalogue Response 3.0")}
          delay={24}
        />
        <Fields
          delay={34}
          fields={[
            { label: "Svarskod", value: "AP (accepterad)", color: C.ok },
            { label: "Avser", value: QUOTE_ID, color: C.quote },
            { label: "Steg", value: "3.16a–3.17" },
          ]}
        />
        <Note delay={66}>Först när offerten är accepterad läggs ordern. Ordern pekar sedan på offerten med QuotationDocumentReference.</Note>
      </>
    }
    right={<CodePanel title="Catalogue Response · ApplicationResponse" code={ACCEPT_XML} start={55} height={470} />}
  />
);

// ---------------------------------------------------------------- order, ordersvar, följesedel

const OrderScene = () => (
  <StepLayout
    heading={`Order ${d.order.id}`}
    left={
      <>
        <FormatCard fmt={d.format.order} status={valid("BIS Order 3.4")} delay={24} />
        <Fields
          delay={34}
          fields={[
            { label: "Avser offert", value: QUOTE_ID, color: C.quote },
            { label: "Orderrad", value: `${d.order.lineId} av ${d.order.lines}`, color: C.orderLine },
            { label: "Antal", value: `${d.order.quantity} ${d.order.unit} (styck)` },
            { label: "CDEGuid", value: d.guid, color: C.guid },
            { label: "AuthoringToolId", value: d.catalogue.authoringToolId, color: C.elementId },
          ]}
        />
        <Note delay={74}>En order per inköpspaket ({LOT}). ID:na följer med som AdditionalItemProperty.</Note>
      </>
    }
    right={<CodePanel title="meddelanden/TF1-FONSTER-P11/order.xml · OrderLine" code={d.xml.order} start={60} />}
  />
);

const OrsScene = () => (
  <StepLayout
    heading={`Ordersvar ${d.orderResponse.id}`}
    left={
      <>
        <FormatCard fmt={d.format.orderResponse} status={valid("BIS Order Response 3.2")} delay={24} />
        <Fields
          delay={34}
          fields={[
            { label: "Svarskod", value: `${d.orderResponse.code} (accepterad)`, color: C.ok },
            { label: "Orderrader", value: "inga", missing: true },
            { label: "CDEGuid", value: "bärs inte", missing: true },
          ]}
        />
        <Note delay={70} color={C.warn}>
          Peppol tillåter inga rader i ett AP-svar (T76-R008) och ingen AdditionalItemProperty i T76. Här bryts kopplingen till modellen.
        </Note>
      </>
    }
    right={<CodePanel title="meddelanden/TF1-FONSTER-P11/order_response.xml (utan parter)" code={d.xml.orderResponse} start={60} height={420} />}
  />
);

const DespatchScene = () => (
  <StepLayout
    heading={`Följesedel ${d.despatch.id}`}
    left={
      <>
        <FormatCard fmt={d.format.despatch} status={valid("BIS Despatch Advice 3.2")} delay={24} />
        <Fields
          delay={34}
          fields={[
            { label: "Pekar på orderrad", value: d.despatch.orderLineRef, color: C.orderLine },
            { label: "GTIN (0160)", value: d.despatch.gtin, color: C.gtin },
            { label: "CDEGuid", value: d.guid, color: C.guid },
            { label: "AuthoringToolId", value: d.catalogue.authoringToolId, color: C.elementId },
            { label: "LotNumberID", value: d.despatch.lot, color: C.lot },
          ]}
        />
        <Note delay={74}>Följesedeln bär ID:na tillbaka. GTIN är en platshållare tills leverantören svarar.</Note>
      </>
    }
    right={<CodePanel title="meddelanden/TF1-FONSTER-P11/despatch_advice.xml · DespatchLine" code={d.xml.despatch} start={60} />}
  />
);

// återskrivningen (processkartan 2.19) steg för steg: vad som finns och vad som saknas
const WRITE_BACK: { who: number; title: string; text: string; built: boolean | "key" }[] = [
  {
    who: 2,
    title: "Följesedeln tas emot",
    text: `T16 är VALID och bär CDEGuid, AuthoringToolId, GTIN och ${LOT} på rad ${d.despatch.lineId}.`,
    built: true,
  },
  {
    who: 2,
    title: "Inköpssystemet skickar leveransdatan till CDE",
    text: "Saknas: inget API och inget format är bestämt för flödet inköp → CDE.",
    built: false,
  },
  {
    who: 1,
    title: "CDE hittar objektet",
    text: `Nyckeln finns: DespatchLine CDEGuid = IfcWindow GlobalId ${d.guid}. Matchningen är inte byggd.`,
    built: "key",
  },
  {
    who: 1,
    title: "CDE skriver produktdata på objektet",
    text: "Saknas: egenskaper för GTIN, leveransdatum, LotNumberID och deklarerat Uw, t.ex. i Pset BIP (förslag, inte överenskommet).",
    built: false,
  },
  {
    who: 0,
    title: "Projektören får in datan i BIM-modellen",
    text: `Nyckeln finns: AuthoringToolId ${d.ifc.tag} = element-ID i Revit. Import eller plugin saknas.`,
    built: "key",
  },
];

const WriteBack = () => (
  <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
    <Rise delay={24}>
      <div style={{ fontSize: 24, fontWeight: 700 }}>Återskrivningen steg för steg</div>
    </Rise>
    {WRITE_BACK.map((s, i) => {
      const mark = s.built === true ? { sign: "✓", color: C.ok, label: "finns" } : s.built === "key" ? { sign: "◐", color: C.lot, label: "nyckel finns" } : { sign: "✕", color: C.warn, label: "saknas" };
      return (
        <Rise key={s.title} delay={36 + i * 22}>
          <div style={{ display: "flex", gap: 16, alignItems: "flex-start", background: C.panel, border: `1.5px ${s.built === true ? "solid" : "dashed"} ${C.line}`, borderRadius: RADIUS, padding: "10px 16px" }}>
            <div style={{ width: 34, fontSize: 30, fontWeight: 700, color: mark.color === C.lot ? "#ca8a04" : mark.color, textAlign: "center", lineHeight: "34px" }}>{mark.sign}</div>
            <div style={{ flex: 1 }}>
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                <span style={{ fontSize: 22, fontWeight: 700 }}>
                  {i + 1}. {s.title}
                </span>
                <span style={{ fontSize: 16, color: ACTOR[s.who] }}>
                  {Object.keys(WHO)[s.who]} · {mark.label}
                </span>
              </div>
              <div style={{ fontSize: 19, color: "#374151", marginTop: 2 }}>{s.text}</div>
            </div>
          </div>
        </Rise>
      );
    })}
  </div>
);

const TwinScene = () => (
  <StepLayout
    heading="Tillbaka till modellen"
    left={
      <>
        <Fields
          delay={30}
          fields={[
            { label: "GlobalId (IFC)", value: d.guid, color: C.guid },
            { label: "AuthoringToolId", value: `${d.ifc.tag} = element-ID i BIM-modellen`, color: C.elementId },
            { label: "GTIN att skriva in", value: d.despatch.gtin, color: C.gtin },
            { label: "Levererat", value: d.despatch.date },
          ]}
        />
        <Note delay={70} color={C.warn}>
          <b>Ej byggt</b> betyder att kedjan stannar vid följesedeln. Nycklarna finns hela vägen, men inget skickar leveransdatan vidare till CDE eller BIM-modellen. Stegen till höger visar vad
          som finns och vad som saknas.
        </Note>
      </>
    }
    right={<WriteBack />}
  />
);

// ---------------------------------------------------------------- sammanfattning

const IDS: { label: string; sub?: string; color: string; cells: (boolean | string)[] }[] = [
  { label: "GlobalId (CDEGuid)", sub: "IFC GlobalId", color: C.guid, cells: [true, "rad-ID", true, false, true, false, true] },
  { label: "AuthoringToolId", sub: "BIM-modellens element-ID · IFC: Tag", color: C.elementId, cells: [true, true, "eget per barn", false, true, false, true] },
  { label: "LotNumberID", sub: "inköpspaket", color: C.lot, cells: [true, true, true, false, "i order-ID", false, true] },
  { label: "Offert-ID", sub: "QUOTE-…", color: C.quote, cells: ["–", "–", true, true, true, "–", "–"] },
  { label: "Orderradens nr", color: C.orderLine, cells: ["–", "–", "–", "–", true, "–", true] },
  { label: "GTIN", sub: "leverantörens", color: C.gtin, cells: ["–", "–", true, "–", "–", false, true] },
];

const Matrix = () => {
  const cols = ["IFC", "eBOM/förfrågan", "Offert (mBOM)", "Accept", "Order", "Ordersvar", "Följesedel"];
  return (
    <AbsoluteFill style={{ padding: "40px 60px" }}>
      <Rise>
        <div style={{ fontSize: 56, fontWeight: 700 }}>Var bärs ID:na?</div>
      </Rise>
      <div style={{ marginTop: 20, display: "grid", gridTemplateColumns: `360px repeat(${cols.length}, 1fr)`, rowGap: 6 }}>
        <div />
        {cols.map((c) => (
          <div key={c} style={{ fontSize: 24, color: C.muted, textAlign: "center", paddingBottom: 8 }}>
            {c}
          </div>
        ))}
        {IDS.map((r, i) => (
          <React.Fragment key={r.label}>
            <Rise delay={10 + i * 8}>
              <div style={{ height: 76, display: "flex", flexDirection: "column", justifyContent: "center" }}>
                <div style={{ fontSize: 30, color: r.color, fontWeight: 700 }}>{r.label}</div>
                {r.sub && <div style={{ fontSize: 19, color: C.muted }}>{r.sub}</div>}
              </div>
            </Rise>
            {r.cells.map((v, j) => (
              <Rise key={j} delay={10 + i * 8 + j * 3}>
                <div
                  style={{
                    height: 76,
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    fontSize: v === true || v === false ? 40 : 22,
                    color: v === true ? C.ok : v === false ? C.warn : C.muted,
                    background: C.panel,
                    border: `1.5px solid ${C.line}`,
                    margin: "0 4px",
                    borderRadius: RADIUS,
                  }}
                >
                  {v === true ? "✓" : v === false ? "✕" : v}
                </div>
              </Rise>
            ))}
          </React.Fragment>
        ))}
      </div>
      <Rise delay={70} style={{ marginTop: 26 }}>
        <div style={{ fontSize: 28 }}>
          <span style={{ color: C.ok, fontWeight: 700 }}>VALID i Peppols validator:</span> förfrågan (T19), order (T01), ordersvar (T76) och följesedel (T16).
        </div>
        <div style={{ fontSize: 28, color: C.muted, marginTop: 10 }}>Förslag till AP1: GlobalId som orderradens ID, så att nyckeln följer med även genom ordersvaret.</div>
      </Rise>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- fönstrets data efter hela kedjan

const stepProp = (name: string) => stepValue(new RegExp(`'${name}',\\$,IFC\\w+\\('([^']*)'`));
const perimeter = mm(stepValue(/'Perimeter','',\$,([\d.]+),/));
const LOT_ROW = d.lots.find((l) => l.lot === LOT);

type Row = { label: string; value: string; hl?: boolean; ok?: boolean; warn?: boolean };
type Card = { who: number; src: string; title: string; rows?: Row[]; sketch?: boolean; mbom?: boolean };

const SHEET: Card[][] = [
  [
    {
      who: 0,
      src: "IFC4",
      title: "Identitet",
      rows: [
        { label: "GlobalId", value: d.guid, hl: true },
        { label: "AuthoringToolId", value: d.ifc.tag, hl: true },
        { label: "IFC-klass", value: `${d.ifc.class} .WINDOW.` },
        { label: "Revit-typ", value: d.ifc.typeName },
      ],
    },
    {
      who: 0,
      src: "IFC4 · Pset BIP",
      title: "Klassning och placering",
      rows: [
        { label: "TypeID", value: d.ifc.typeId },
        { label: "Beskrivning", value: stepProp("TypeDescription") },
        { label: "BSAB · AMA", value: `${d.ifc.bsab} · ${d.ifc.bsabwr}` },
        { label: "Status · MMI", value: `${stepProp("StatusConstruction")} · ${stepProp("MMI")}` },
        { label: "Placering", value: `${d.ifc.storey} · lgh ${d.ifc.apartment}` },
      ],
    },
    {
      who: 0,
      src: "IFC4 · Qto",
      title: "Mått",
      rows: [
        { label: "Bredd × höjd", value: `${mm(d.ifc.width)} × ${mm(d.ifc.height)} mm` },
        { label: "Overall", value: `${overallW} × ${overallH} mm` },
        { label: "Area", value: `${Number(d.ifc.area).toFixed(2).replace(".", ",")} m²` },
        { label: "Omkrets", value: `${kr(perimeter)} mm` },
      ],
    },
    {
      who: 0,
      src: "TB 11.1 (42.DB)",
      title: "Projektörens krav",
      rows: [
        { label: "Uw", value: "≤ 0,9 W/m²K" },
        { label: "Material", value: "trä, utv. aluminium" },
        { label: "Standard", value: "SS-EN 14351-1" },
        { label: "Beslag", value: "säkerhetsbeslag" },
      ],
    },
  ],
  [
    {
      who: 1,
      src: "eBOM · T19",
      title: "eBOM till inköp",
      rows: [
        { label: "Catalogue", value: d.catalogue.id },
        { label: "Radens ID", value: "= GlobalId" },
        { label: "Rader", value: `${d.catalogue.lines} (MMI ≥ 375)` },
        { label: "Validering", value: "VALID", ok: true },
      ],
    },
    {
      who: 2,
      src: "Inköpssystem",
      title: "Inköpspaket",
      rows: [
        { label: "LotNumberID", value: LOT, hl: true },
        { label: "I paketet", value: `${LOT_ROW?.windows} fönster, ${LOT_ROW?.drip} bleck` },
        { label: "Köparens tillägg", value: "+ droppbleck DPB02" },
        { label: "Leverantör", value: "fönstertillverkare (MTO)" },
      ],
    },
    {
      who: 2,
      src: "Catalogue Response · T58",
      title: "Accept",
      sketch: true,
      rows: [
        { label: "ID", value: `CR-${QUOTE_ID}` },
        { label: "Svarskod", value: "AP (accepterad)", ok: true },
      ],
    },
    {
      who: 2,
      src: "Order · T01",
      title: "Order",
      rows: [
        { label: "Order-ID", value: d.order.id, hl: true },
        { label: "Orderrad", value: `${d.order.lineId} av ${d.order.lines}`, hl: true },
        { label: "Antal", value: `${d.order.quantity} ${d.order.unit} (styck)` },
        { label: "Leveransdatum", value: d.order.delivery },
        { label: "Validering", value: "VALID", ok: true },
      ],
    },
  ],
  [
    {
      who: 3,
      src: "Offert · T19",
      title: "Offert",
      sketch: true,
      rows: [
        { label: "Offert-ID", value: QUOTE_ID, hl: true },
        { label: "GTIN (0160)", value: d.despatch.gtin, hl: true },
        { label: "Uw", value: "0,8 W/m²K (krav ≤ 0,9)", ok: true },
        { label: "Pris", value: `${PRICE_TOTAL} kr/st`, ok: true },
      ],
    },
    { who: 3, src: "Säljsystem · 4.14", title: "mBOM med recept", sketch: true, mbom: true },
  ],
  [
    {
      who: 3,
      src: "Order Response · T76",
      title: "Ordersvar",
      rows: [
        { label: "ID", value: d.orderResponse.id },
        { label: "Svarskod", value: `${d.orderResponse.code} (accepterad)`, ok: true },
        { label: "Orderrader", value: "inga i AP-svar", warn: true },
        { label: "CDEGuid", value: "bärs inte", warn: true },
        { label: "Validering", value: "VALID", ok: true },
      ],
    },
    {
      who: 3,
      src: "Despatch Advice · T16",
      title: "Följesedel",
      rows: [
        { label: "ID", value: d.despatch.id },
        { label: "Rad", value: `${d.despatch.lineId} → orderrad ${d.despatch.orderLineRef}`, hl: true },
        { label: "GTIN (0160)", value: d.despatch.gtin, hl: true },
        { label: "LotNumberID", value: d.despatch.lot, hl: true },
        { label: "Levererat", value: d.despatch.date },
        { label: "Validering", value: "VALID", ok: true },
      ],
    },
    {
      who: 1,
      src: "Produktdata · 2.19",
      title: "Tillbaka till modellen",
      rows: [
        { label: "Nyckel", value: "GlobalId + Tag, finns", ok: true },
        { label: "Ska skrivas", value: "GTIN, lot, datum, Uw" },
        { label: "Inköp → CDE", value: "saknas: API, format", warn: true },
        { label: "Match i CDE", value: "ej byggd", warn: true },
        { label: "Pset för data", value: "saknas: förslag BIP", warn: true },
        { label: "CDE → Revit", value: "saknas: import", warn: true },
      ],
    },
  ],
];

const SheetRow: React.FC<{ r: Row }> = ({ r }) => (
  <div style={{ display: "flex", alignItems: "baseline", padding: "4px 0", borderBottom: `1px dashed ${C.line}` }}>
    <div style={{ width: 152, flexShrink: 0, fontSize: 17, color: C.muted }}>{r.label}</div>
    <div
      style={{
        fontFamily: MONO,
        fontSize: 18,
        minWidth: 0,
        color: r.warn ? C.warn : r.ok ? C.ok : C.text,
        fontWeight: r.hl || r.ok ? 600 : 400,
        background: r.hl ? ID_HL : undefined,
        padding: r.hl ? "0 5px" : undefined,
        borderRadius: 4,
      }}
    >
      {r.value}
    </div>
  </div>
);

const MbomRows = () => (
  <div>
    <div style={{ fontSize: 19, padding: "3px 0 5px", borderBottom: `1px solid ${C.line}` }}>
      <b>
        {d.ifc.typeId} · {mm(d.ifc.width)} × {mm(d.ifc.height)}
      </b>
      <span style={{ fontFamily: MONO, fontSize: 16, color: C.muted }}> · samma GlobalId</span>
    </div>
    {MBOM_CHILDREN.map((c) => (
      <div key={c.id} style={{ padding: "4px 0 4px 16px", borderBottom: `1px dashed ${C.line}` }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontSize: 19 }}>
          <span>{c.name}</span>
          <span style={{ fontFamily: MONO }}>{kr(c.price)} kr</span>
        </div>
        <div style={{ fontFamily: MONO, fontSize: 16, color: C.muted }}>
          <span style={{ background: ID_HL, color: C.text, padding: "0 4px", borderRadius: 3 }}>{c.id}</span> · {c.qty}
        </div>
      </div>
    ))}
    <div style={{ display: "flex", justifyContent: "space-between", fontSize: 20, fontWeight: 700, paddingTop: 6 }}>
      <span>Summa per fönster</span>
      <span style={{ fontFamily: MONO, color: C.ok }}>{PRICE_TOTAL} kr</span>
    </div>
  </div>
);

const SheetCard: React.FC<{ c: Card; delay: number }> = ({ c, delay }) => (
  <Rise delay={delay}>
    <div
      style={{
        position: "relative",
        background: "#ffffff",
        border: `1.5px ${c.sketch ? "dashed" : "solid"} ${C.line}`,
        borderRadius: RADIUS,
        padding: "10px 12px 10px 18px",
      }}
    >
      <div style={{ position: "absolute", left: 4, top: 8, bottom: 8, width: 5, borderRadius: 3, background: ACTOR[c.who] }} />
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 2 }}>
        <span style={{ fontSize: 23, fontWeight: 700 }}>{c.title}</span>
        <span style={{ fontSize: 15, color: ACTOR[c.who] }}>
          {c.src}
          {c.sketch ? " · skiss" : ""}
        </span>
      </div>
      {c.mbom ? <MbomRows /> : c.rows!.map((r) => <SheetRow key={r.label} r={r} />)}
    </div>
  </Rise>
);

const DataSheet = () => (
  <AbsoluteFill style={{ padding: "30px 50px" }}>
    <Rise>
      <div style={{ display: "flex", alignItems: "baseline", justifyContent: "space-between" }}>
        <div style={{ fontSize: 46, fontWeight: 700 }}>Allt fönstret har samlat på vägen</div>
        <div style={{ fontSize: 20, display: "flex", gap: 22 }}>
          {Object.entries(WHO).map(([name, k]) => (
            <span key={name} style={{ color: ACTOR[k] }}>
              ■ {name}
            </span>
          ))}
        </div>
      </div>
      <div style={{ fontSize: 22, color: C.muted, marginTop: 2 }}>
        {d.ifc.typeId} · 2-luft {d.ifc.typeName.toLowerCase()} · {d.ifc.storey}, lgh {d.ifc.apartment} ·{" "}
        <span style={{ fontFamily: MONO, color: C.text, background: ID_HL, padding: "0 6px", borderRadius: 4 }}>{d.guid}</span>
      </div>
    </Rise>
    <div style={{ display: "grid", gridTemplateColumns: "repeat(4, minmax(0, 1fr))", gap: 16, marginTop: 18, alignItems: "start" }}>
      {SHEET.map((col, i) => (
        <div key={i} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {col.map((c, j) => (
            <SheetCard key={c.title} c={c} delay={14 + i * 14 + j * 8} />
          ))}
        </div>
      ))}
    </div>
    <Rise delay={90} style={{ position: "absolute", left: 50, right: 50, bottom: 26 }}>
      <div style={{ fontSize: 19, color: C.muted }}>
        Streckad ram = skiss: offert, mBOM och accept finns inte genererade i testfallet än, och recept och priser är exempel. Gult = ID som binder ihop raderna.
      </div>
    </Rise>
  </AbsoluteFill>
);

// ---------------------------------------------------------------- tidslinje

const OVERVIEW_LEN = 30 + COLS.length * OVERVIEW_SPACING + 90;
const SCENES: { node: React.ReactNode; len: number; map?: MapProps; sound?: MapProps }[] = [
  { node: <Title />, len: 5 * S },
  { node: <Overview />, len: OVERVIEW_LEN, sound: OVERVIEW_MAP },
  { node: <WindowScene />, len: 11 * S, map: { lane: 0 } },
  { node: <IfcScene />, len: 13 * S, map: { active: COL.IFC4, hopLen: 45 } },
  { node: <EbomScene />, len: 12 * S, map: { active: COL.eBOM, hopLen: 40 } },
  { node: <LotScene />, len: 15 * S, map: { active: COL.Paket } },
  { node: <RequestScene />, len: 11 * S, map: { active: COL["Förfrågan"], hopLen: 45 } },
  { node: <MbomScene />, len: 14 * S, map: { active: COL.mBOM } },
  { node: <QuoteScene />, len: 12 * S, map: { active: COL.Offert, hopLen: 45 } },
  { node: <AcceptScene />, len: 11 * S, map: { active: COL.Accept, hopLen: 45 } },
  { node: <OrderScene />, len: 13 * S, map: { active: COL.Order, hopLen: 40 } },
  { node: <OrsScene />, len: 12 * S, map: { active: COL.Ordersvar, hopLen: 40 } },
  { node: <DespatchScene />, len: 13 * S, map: { active: COL["Följesedel"], hopLen: 40 } },
  { node: <TwinScene />, len: 18 * S, map: { active: COL.Produktdata } },
  { node: <Matrix />, len: 13 * S },
  { node: <DataSheet />, len: 20 * S },
];
export const TOTAL_FRAMES = SCENES.reduce((s, x) => s + x.len, 0);
const SCENE_STARTS = SCENES.map((_, i) => SCENES.slice(0, i).reduce((s, x) => s + x.len, 0));

const SceneFade: React.FC<{ len: number; children: React.ReactNode }> = ({ len, children }) => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 8, len - 10, len], [0, 1, 1, 0], clamp);
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

// Kartan ligger kvar mellan scenerna: bara innehållet under den tonas vid scenbyte.
const MAP_FIRST = SCENES.findIndex((s) => s.map);
const MAP_LAST = SCENES.length - 1 - [...SCENES].reverse().findIndex((s) => s.map);
const MapFade: React.FC<{ children: React.ReactNode; first: boolean; last: boolean; len: number }> = ({ children, first, last, len }) => {
  const frame = useCurrentFrame();
  const o = Math.min(first ? interpolate(frame, [0, 8], [0, 1], clamp) : 1, last ? interpolate(frame, [len - 10, len], [1, 0], clamp) : 1);
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

// ---------------------------------------------------------------- ljud (public/audio, från make_audio.py)

type Cue = { at: number; file: string; volume: number };
const MATRIX_START = SCENE_STARTS[SCENES.length - 2];
const CUES: Cue[] = [
  ...SCENE_STARTS.slice(1).map((at) => ({ at: at - 6, file: "scene", volume: 0.25 })),
  // utskick och ankomst för varje meddelande som rör sig på kartan
  ...SCENES.flatMap((s, k) => {
    const m = s.sound ?? s.map;
    if (!m) return [];
    const { send, arrive } = mapTiming(m);
    return COLS.flatMap((c, i) => {
      if (send(i) < 0) return [];
      const at = SCENE_STARTS[k];
      const land = { at: at + arrive(i), file: c.reply ? "reply" : "arrive", volume: c.reply ? 0.28 : 0.38 };
      return c.path.length > 1 ? [{ at: at + send(i), file: "send", volume: 0.35 }, land] : [{ ...land, at: at + send(i) }];
    });
  }),
  { at: MATRIX_START + 70, file: "valid", volume: 0.32 },
];

const Music = () => {
  const fadeOut = (f: number) => interpolate(f, [TOTAL_FRAMES - 90, TOTAL_FRAMES], [1, 0], clamp);
  return <Audio src={staticFile("audio/music.wav")} volume={(f) => 0.18 * fadeOut(f)} />;
};

export const Kedjan: React.FC = () => (
  <AbsoluteFill style={{ background: C.bg, color: C.text, fontFamily: FONT }}>
    <Music />
    {CUES.map((c, i) => (
      <Sequence key={`cue-${i}`} from={c.at} durationInFrames={60}>
        <Audio src={staticFile(`audio/${c.file}.wav`)} volume={c.volume} />
      </Sequence>
    ))}
    {SCENES.map((s, i) => (
      <Sequence key={i} from={SCENE_STARTS[i]} durationInFrames={s.len}>
        <SceneFade len={s.len}>{s.node}</SceneFade>
      </Sequence>
    ))}
    {SCENES.map((s, i) =>
      s.map ? (
        <Sequence key={`map-${i}`} from={SCENE_STARTS[i]} durationInFrames={s.len}>
          <MapFade first={i === MAP_FIRST} last={i === MAP_LAST} len={s.len}>
            <LaneMap {...s.map} />
          </MapFade>
        </Sequence>
      ) : null,
    )}
  </AbsoluteFill>
);
