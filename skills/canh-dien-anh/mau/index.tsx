// Ban thu: thay hai canh minh hoa cua Minna 31 bang tranh nhieu lop + may quay Three.js (Stage25DCanvas co san).
import React from "react";
import { AbsoluteFill, Audio, Composition, Easing, Sequence, interpolate, registerRoot, staticFile, useCurrentFrame } from "remotion";
import { Stage25DCanvas, type Stage25DSpec } from "@/stage/Stage25DCanvas";
import { C, FONT } from "@/lesson/theme";
import { RubyText } from "@/lesson/kit/ruby";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const io = Easing.inOut(Easing.cubic);

// moc canh (khung, 30 fps)
const A1 = 0, A2 = 126, A3 = 240, A4 = 282, B = 414, END = 670;

/** Mieng dan: [khung bat dau, ten anh]. Nen giu nguyen, chi doi mieng. */
type Mieng = ReadonlyArray<readonly [number, string]>;
type Dat = { x: number; bottom: number; height: number; depth?: number; breathe?: number; aspect?: number; brightness?: number };
type Shot = { nen: Stage25DSpec; truoc?: [string, Dat]; dan: Mieng; dat: Dat; off?: (f: number) => { x?: number; y?: number; dolly?: number } };
const none = { enabled: false } as const;
const DOI = 1; // giua hai hinh lien tiep; do muot nam o hinh trung gian cua chuyen.py
/** Doi tu the muot: n hinh trung gian (moi hinh 1 khung) bat dau tu khung `tu`, xong truoc khi cau sau cat tieng. */
const doi = (tu: number, a: string, b: string, n: number): Mieng => [...Array.from({ length: n }, (_, i) => [tu + i, `${a}__${b}_${i + 1}`] as const), [tu + n, b]];

const lop = (ten: string, d: Dat) => ({ name: ten, image: `${ten}.png`, depth: 5, aspect: 1, breathe: 0, fit: false as const, ...d });

const danLop = (dan: Mieng, d: Dat, f: number) => {
  let i = 0;
  while (i + 1 < dan.length && f >= dan[i + 1]![0]) i += 1;
  const [tu, ten] = dan[i]!;
  const p = i === 0 ? 1 : interpolate(f - tu, [0, DOI], [0, 1], clamp);
  return { ...lop(ten, d), name: "dan", prevImage: i > 0 && p < 1 ? `${dan[i - 1]![1]}.png` : undefined, prevBlend: p };
};

const dom = { name: "dom", image: "dom-sang.png", depth: 2.6, cover: 1.25, keepAspect: true };
const tho = (seed: number) => ({ seed, moveAmp: 0.012, rotAmp: 0.0016, breathHz: 0.18 });

// Moi goc may = 3 lop tach tu CUNG mot tam goc du hai nguoi: nen, nguoi nhin thay mat, lung nguoi doi dien.
// Ba lop cung khung 1344x768 nen dat trung nhau thi ra dung tam goc; may chay la tach chieu sau.
const KHUNG: Dat = { x: 0, bottom: -0.03, height: 1.12, aspect: 1.75, breathe: 0 };
const LUNG: Dat = { ...KHUNG, depth: 4.2 };
const HOI: Shot = {
  nen: { background: { image: "A-nen.jpg", depth: 8, cover: 1.14, keepAspect: true, offset: [0, 0.03] }, layers: [], characterLighting: none, breathing: tho(3),
    camera: { lens: 40, from: { x: -0.1, y: 0, dolly: 0 }, to: { x: 0.14, y: 0.06, dolly: 0.4 } } },
  dan: [[0, "A-b"]], dat: KHUNG, truoc: ["A-lung", LUNG],
};
const DAP: Shot = {
  nen: { background: { image: "B-nen.jpg", depth: 8, cover: 1.14, keepAspect: true, offset: [0, 0.03] }, layers: [], characterLighting: none, breathing: tho(8),
    camera: { lens: 40, from: { x: 0.1, y: -0.05, dolly: 0 }, to: { x: -0.14, y: 0.06, dolly: 0.4 } } },
  dan: [[0, "B-t"], ...doi(27, "B-t", "B-d", 5)], dat: KHUNG, truoc: ["B-lung", LUNG],
};
// Hana vo oa: cung tam goc, may sat vao mat, khong loi
const VOOA: Shot = {
  nen: { background: { image: "A-nen.jpg", depth: 8, cover: 1.14, keepAspect: true, offset: [0, 0.03] }, layers: [], characterLighting: none, breathing: tho(5),
    camera: { lens: 40, from: { x: 0.52, y: 0.42, dolly: 1.7 }, to: { x: 0.54, y: 0.44, dolly: 2.0 } } },
  dan: [[0, "A-b"], ...doi(10, "A-b", "A-c", 6)], dat: KHUNG, truoc: ["A-lung", LUNG],
};
const OM: Shot = {
  nen: { background: { image: "nen-cua-so.jpg", depth: 10, cover: 1.45, keepAspect: true }, plates: [dom], layers: [], characterLighting: none, breathing: tho(12),
    camera: { lens: 36, from: { x: -0.4, y: -0.05, dolly: -0.2, roll: -1.6 }, to: { x: 0.1, y: 0.34, dolly: 0.3, roll: 0 } } },
  dan: [[0, "om-b"], ...doi(32, "om-b", "om-b-mo", 5)], dat: { x: 0, bottom: 0.03, height: 0.94 },
  // cao trao: day may them mot nhip khi Hana reo len
  off: (f) => ({ dolly: interpolate(f, [14, 76], [0, 0.55], { ...clamp, easing: io }) }),
};
const SAO: Shot = {
  nen: {
    plates: [{ name: "troi", image: "nen-sao.jpg", depth: 12, cover: 1.4, keepAspect: true, offset: [0, 1.27] }], layers: [], characterLighting: none,
    breathing: { seed: 21, moveAmp: 0.01, rotAmp: 0.0012, breathHz: 0.14 },
    camera: { lens: 30, from: { y: 0, dolly: 0 }, to: { y: 0, dolly: 0 } },
  },
  dan: [[0, "sau-a"], ...doi(110, "sau-a", "sau-b", 12)], dat: { x: 0, bottom: 0.02, height: 0.72, depth: 6, breathe: 0, brightness: 0.52 },
  truoc: ["nen-co", { x: 0, bottom: -0.34, height: 1.12, depth: 5.7, breathe: 0, aspect: 2.625, brightness: 0.85 }],
  // cau may: tu dai Ngan Ha ha xuong hai nguoi, roi nhich sang nhuong cho cho chu
  off: (f) => ({
    y: interpolate(f, [0, 105], [8, 0], { ...clamp, easing: io }),
    x: interpolate(f, [134, 176], [0, 1.5], { ...clamp, easing: io }),
    dolly: interpolate(f, [0, 105, 256], [0, 0.5, 0.8], clamp),
  }),
};

const May: React.FC<{ shot: Shot }> = ({ shot }) => {
  const f = useCurrentFrame();
  const layers = [danLop(shot.dan, shot.dat, f), ...(shot.truoc ? [lop(...shot.truoc)] : [])];
  return <Stage25DCanvas spec={{ ...shot.nen, layers }} cameraOffset={shot.off?.(f)} resolveAssetUrl={staticFile} />;
};

/** Anh nang loe va toi goc, dat duoi chu. */
const AnhSang: React.FC<{ x: number; y: number; manh: number; toi?: number }> = ({ x, y, manh, toi = 0.5 }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ mixBlendMode: "soft-light", background: "rgba(255,176,92,.30)" }} />
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: manh, background: `radial-gradient(ellipse 62% 78% at ${x}% ${y}%, rgba(255,196,112,.85), rgba(255,160,80,.28) 45%, transparent 75%)` }} />
    <AbsoluteFill style={{ opacity: toi, background: "radial-gradient(ellipse 78% 82% at 50% 46%, transparent 55%, rgba(24,14,20,.9) 118%)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(to top, rgba(14,12,24,.78), rgba(14,12,24,.42) 17%, transparent 36%)" }} />
  </AbsoluteFill>
);

const O: React.FC<{ children: React.ReactNode; mau: "ngoc" | "vang"; hien?: number }> = ({ children, mau, hien = 1 }) => (
  <span style={{
    display: "inline-block", padding: "2px 16px 4px", margin: "0 6px", borderRadius: 14, textShadow: "none",
    color: mau === "ngoc" ? C.diagramTealText : C.champagneText,
    background: mau === "ngoc" ? C.diagramTealSoft : C.champagneSoft,
    border: mau === "ngoc" ? `3px solid ${C.diagramTealBorder}` : `3px dashed ${C.champagne}`,
    transform: `scale(${interpolate(hien, [0, 1], [1.35, 1])})`, opacity: hien,
  }}>{children}</span>
);

const Loi: React.FC<{ tu: number; ten: string; vi: string; children: React.ReactNode }> = ({ tu, ten, vi, children }) => {
  const f = useCurrentFrame() - tu;
  const p = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 20, zIndex: 5, textAlign: "center", fontFamily: FONT, opacity: p, transform: `translateY(${(1 - p) * 16}px)`, color: "#fff", textShadow: "0 2px 10px rgba(0,0,0,.75)" }}>
      <div style={{ fontSize: 56, fontWeight: 700, lineHeight: 1.5, whiteSpace: "nowrap" }}><span style={{ fontSize: 30, color: C.ink, background: C.sun, borderRadius: 999, padding: "4px 18px", marginRight: 22, verticalAlign: "middle", textShadow: "none" }}>{ten}</span>{children}</div>
      <div style={{ fontSize: 36, fontWeight: 600, marginTop: 10 }}>{vi}</div>
    </div>
  );
};

const SaoBang: React.FC<{ tu: number }> = ({ tu }) => {
  const f = useCurrentFrame() - tu;
  const p = interpolate(f, [0, 16], [0, 1], clamp);
  if (f < 0 || f > 20) return null;
  return <div style={{ position: "absolute", left: 1420 - p * 620, top: 120 + p * 260, width: 260, height: 4, borderRadius: 4, background: "linear-gradient(to right, #fff, rgba(190,215,255,.5) 30%, transparent)", transform: "rotate(-22.7deg)", transformOrigin: "left center", opacity: interpolate(f, [0, 4, 14, 20], [0, 1, 1, 0], clamp) }} />;
};

const DocTheo: React.FC = () => {
  const f = useCurrentFrame();
  const p = interpolate(f, [150, 178], [0, 1], { ...clamp, easing: Easing.out(Easing.cubic) });
  const v = interpolate(f, [190, 250], [0, 1], clamp);
  const r = 46, cv = 2 * Math.PI * r;
  return (
    <div style={{ position: "absolute", left: 960, top: 250, width: 880, fontFamily: FONT, opacity: p, transform: `translateX(${(1 - p) * 50}px)`, color: "#fff", textShadow: "0 2px 12px rgba(0,0,0,.8)" }}>
      <div style={{ fontSize: 74, fontWeight: 700, lineHeight: 1.7 }}><RubyText text="山{やま}で、星{ほし}を" /></div>
      <div style={{ fontSize: 66, fontWeight: 700, lineHeight: 1.7, whiteSpace: "nowrap" }}><O mau="vang"><RubyText text="見{み}ようと思{おも}っています" /></O>。</div>
      <div style={{ fontSize: 40, fontWeight: 600, marginTop: 14 }}>Tôi đang định lên núi ngắm sao.</div>
      <div style={{ display: "flex", alignItems: "center", gap: 24, marginTop: 34, opacity: interpolate(f, [184, 194], [0, 1], clamp) }}>
        <svg width={108} height={108}>
          <circle cx={54} cy={54} r={r} fill="rgba(15,23,42,.55)" stroke="rgba(219,234,254,.35)" strokeWidth={8} />
          <circle cx={54} cy={54} r={r} fill="none" stroke={C.nightAccent} strokeWidth={8} strokeLinecap="round" strokeDasharray={cv} strokeDashoffset={cv * v} transform="rotate(-90 54 54)" />
          <rect x={45} y={28} width={18} height={32} rx={9} fill="#fff" /><path d="M37 50a17 17 0 0 0 34 0M54 67v11" stroke="#fff" strokeWidth={5} fill="none" strokeLinecap="round" />
        </svg>
        <div style={{ fontSize: 46, fontWeight: 800, color: C.nightAccent }}>Đến lượt bạn!</div>
      </div>
    </div>
  );
};

const Mo: React.FC<{ vao?: number; ra?: [number, number]; mau?: string }> = ({ vao = 0, ra, mau = "#0b1020" }) => {
  const f = useCurrentFrame();
  const a = vao ? interpolate(f, [0, vao], [1, 0], clamp) : 0;
  const b = ra ? interpolate(f, ra, [0, 1], clamp) : 0;
  return <AbsoluteFill style={{ background: mau, opacity: Math.max(a, b), zIndex: 6, pointerEvents: "none" }} />;
};

const Om: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <May shot={OM} />
      <AnhSang x={58} y={24} manh={interpolate(f, [0, 20, 74], [0.28, 0.32, 0.42], clamp)} toi={0.4} />
      <Loi tu={10} ten="Hana" vi="“つもりです”! Là bút mực chị nhỉ!">「<O mau="ngoc" hien={interpolate(f, [12, 22], [0, 1], { ...clamp, easing: Easing.out(Easing.back(1.8)) })}>つもりです</O>」！ペンですね！</Loi>
      <Mo mau="#fff3dc" vao={9} /><Mo ra={[118, 131]} />
    </AbsoluteFill>
  );
};

const Phim: React.FC = () => {
  const f = useCurrentFrame();
  const bar = interpolate(f, [0, 16, B + 110, B + 140], [0, 64, 64, 0], { ...clamp, easing: io });
  return (
    <AbsoluteFill style={{ background: "#0b1020" }}>
      <Sequence from={A1} durationInFrames={A2 - A1}>
        <May shot={HOI} /><AnhSang x={88} y={22} manh={0.34} />
        <Loi tu={15} ten="Hana" vi="Vậy… chị sẽ ở đây với tụi em mãi chứ ạ?">じゃあ……ずっと、ここにいてくれますか。</Loi><Mo vao={12} />
        <Audio src={staticFile("hoi.wav")} startFrom={0} />
      </Sequence>
      <Sequence from={A2} durationInFrames={A3 - A2}>
        <May shot={DAP} /><AnhSang x={60} y={20} manh={0.42} />
        <Loi tu={8} ten="Izumi" vi="Tất nhiên rồi! Mình sẽ làm ở đây mãi!">もちろん！ここで、<RubyText text="ずっと働{はたら}く" /><O mau="ngoc">つもりです</O>！</Loi>
        <Audio src={staticFile("dap.wav")} />
      </Sequence>
      <Sequence from={A3} durationInFrames={A4 - A3}><May shot={VOOA} /><AnhSang x={80} y={20} manh={0.4} /></Sequence>
      <Sequence from={A4} durationInFrames={B - A4}><Om /><Audio src={staticFile("om.wav")} /></Sequence>
      <Sequence from={B} durationInFrames={END - B}>
        <May shot={SAO} /><SaoBang tu={100} />
        <AbsoluteFill style={{ background: "linear-gradient(to right, transparent 42%, rgba(8,12,30,.5) 62%)", opacity: interpolate(f - B, [138, 172], [0, 1], clamp) }} />
        <DocTheo /><Mo vao={16} />
        <Sequence from={136}><Audio src={staticFile("sao.wav")} /></Sequence>
      </Sequence>
      <div style={{ position: "absolute", top: 0, left: 0, right: 0, height: bar, background: "#06080f" }} />
      <div style={{ position: "absolute", bottom: 0, left: 0, right: 0, height: bar * 1.45, background: "#06080f" }} />
      <Audio src={staticFile("nhac.mp3")} volume={(x) => interpolate(x, [0, 20, A3, A4 + 20, B + 125, B + 138, END - 30, END], [0, 0.16, 0.18, 0.34, 0.34, 0.16, 0.16, 0], clamp)} />
    </AbsoluteFill>
  );
};

registerRoot(() => <Composition id="DienAnh" component={Phim} durationInFrames={END} fps={30} width={1920} height={1080} />);
