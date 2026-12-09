import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { N_MAX } from "./plan";

// 決まった乱数
const rand = (seed: number) => () => {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
};

const BR = 0.15; // 風船の半径 (m)
const STRING = 1.1; // 手から房の下までのひも (m)
export const HAND = new THREE.Vector3(0.22, 2.02, 0.05);

// 房の中の風船の位置（FCC 格子をゆらして、中心から近い順）
const LAYOUT = (() => {
  const rnd = rand(7);
  const a = 2 * BR * 1.02; // となりとの距離
  const pts: { p: THREE.Vector3; d: number }[] = [];
  const R = 4.2;
  const n = Math.ceil(R / a) + 1;
  for (let i = -n; i <= n; i++)
    for (let j = -n; j <= n; j++)
      for (let k = -n; k <= n; k++) {
        if ((i + j + k) % 2 !== 0) continue;
        const p = new THREE.Vector3(i, j, k).multiplyScalar(a / Math.SQRT2);
        p.x += (rnd() - 0.5) * 0.05; p.y += (rnd() - 0.5) * 0.05; p.z += (rnd() - 0.5) * 0.05;
        // 少し縦長の房
        const d = Math.hypot(p.x, p.y / 1.15, p.z) + rnd() * 0.04;
        pts.push({ p, d });
      }
  pts.sort((u, v) => u.d - v.d);
  return pts.slice(0, N_MAX + 10).map((q) => q.p);
})();

// n 個のときの房の半径（下端からの高さを決めるのに使う）
export const clusterRadius = (n: number) => (n <= 1 ? BR : LAYOUT[Math.max(0, n - 1)] ? Math.max(BR, Math.hypot(LAYOUT[n - 1].x, LAYOUT[n - 1].y / 1.15, LAYOUT[n - 1].z) + BR) : BR);
export const clusterCenter = (n: number) => new THREE.Vector3(HAND.x * 0.4, HAND.y + STRING + clusterRadius(n) * 1.15, 0);

const PALETTE = ["#ff4d5e", "#ffb020", "#ffe14d", "#3fc46b", "#33a8ff", "#8b6bff", "#ff7ac2", "#ffffff", "#ff8a3d", "#29d3c9"];

export const Balloons: React.FC<{ n: number; t: number; lift: number }> = ({ n, t, lift }) => {
  const geo = useMemo(() => {
    const g = new THREE.SphereGeometry(BR, 20, 14);
    g.scale(1, 1.15, 1);
    return g;
  }, []);
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ roughness: 0.28, metalness: 0.0 }), []);
  const mesh = useMemo(() => {
    const m = new THREE.InstancedMesh(geo, mat, N_MAX + 10);
    const c = new THREE.Color();
    const rnd = rand(11);
    for (let i = 0; i < N_MAX + 10; i++) m.setColorAt(i, c.set(PALETTE[Math.floor(rnd() * PALETTE.length)]));
    m.castShadow = true;
    m.frustumCulled = false;
    return m;
  }, [geo, mat]);
  const center = clusterCenter(n);
  const o = new THREE.Object3D();
  for (let i = 0; i < n; i++) {
    const p = LAYOUT[i];
    const ph = i * 1.7;
    o.position.set(center.x + p.x + Math.sin(t * 0.9 + ph) * 0.02, center.y + p.y + lift + Math.sin(t * 1.3 + ph * 0.7) * 0.02, center.z + p.z);
    o.rotation.set(Math.sin(t + ph) * 0.08, 0, Math.cos(t * 0.8 + ph) * 0.08);
    // 新しく足した風船はふくらむように出す
    o.scale.setScalar(1);
    o.updateMatrix();
    mesh.setMatrixAt(i, o.matrix);
  }
  mesh.count = n;
  mesh.instanceMatrix.needsUpdate = true;
  if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;

  // ひも: 房の下のほうの風船から手まで（最大 160 本）
  const lines = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(160 * 6), 3));
    return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: "#f4f4f4", transparent: true, opacity: 0.85 }));
  }, []);
  const pos = lines.geometry.getAttribute("position") as THREE.BufferAttribute;
  const k = Math.min(n, 160);
  const step = n / Math.max(k, 1);
  for (let s = 0; s < k; s++) {
    const p = LAYOUT[Math.floor(s * step)];
    pos.setXYZ(s * 2, HAND.x, HAND.y + lift, HAND.z);
    pos.setXYZ(s * 2 + 1, center.x + p.x * 0.6, center.y + lift + p.y * 0.6 - BR * 1.1, center.z + p.z * 0.6);
  }
  pos.needsUpdate = true;
  lines.geometry.setDrawRange(0, k * 2);
  lines.frustumCulled = false;

  return (
    <>
      <primitive object={mesh} />
      <primitive object={lines} />
    </>
  );
};

const Cap: React.FC<{ a: [number, number, number]; b: [number, number, number]; r: number; color: string }> = ({ a, b, r, color }) => {
  const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b);
  const mid = A.clone().add(B).multiplyScalar(0.5);
  const len = A.distanceTo(B);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize());
  return (
    <mesh position={mid} quaternion={q} castShadow>
      <capsuleGeometry args={[r, len, 6, 14]} />
      <meshStandardMaterial color={color} roughness={0.6} />
    </mesh>
  );
};

// 体重60kg の人（デッサン人形ふう）と体重計
export const Person: React.FC<{ lift: number; t: number }> = ({ lift, t }) => {
  const SKIN = "#f2c9a5", SHIRT = "#ff7a3d", PANTS = "#2d3a5c", SHOE = "#222";
  const sw = lift > 0 ? Math.sin(t * 2.2) * 0.08 : 0; // 浮いたら足がぶらぶら
  const y0 = 0.07; // 体重計の上
  return (
    <group position={[0, lift, 0]}>
      <group position={[0, y0, 0]}>
        {/* 脚 */}
        <Cap a={[-0.1, 0.1, 0]} b={[-0.1 + sw * 0.5, 0.85, 0]} r={0.065} color={PANTS} />
        <Cap a={[0.1, 0.1, 0]} b={[0.1 - sw * 0.5, 0.85, 0]} r={0.065} color={PANTS} />
        <mesh position={[-0.1, 0.04, 0.05]} castShadow><boxGeometry args={[0.11, 0.08, 0.26]} /><meshStandardMaterial color={SHOE} /></mesh>
        <mesh position={[0.1, 0.04, 0.05]} castShadow><boxGeometry args={[0.11, 0.08, 0.26]} /><meshStandardMaterial color={SHOE} /></mesh>
        {/* 胴 */}
        <Cap a={[0, 0.95, 0]} b={[0, 1.4, 0]} r={0.17} color={SHIRT} />
        {/* 左腕（下） 右腕（上でひもを持つ） */}
        <Cap a={[-0.23, 1.42, 0]} b={[-0.3, 0.95, 0.02]} r={0.05} color={SHIRT} />
        <Cap a={[0.23, 1.45, 0]} b={[HAND.x, HAND.y - y0 - 0.06, HAND.z]} r={0.05} color={SHIRT} />
        <mesh position={[HAND.x, HAND.y - y0, HAND.z]} castShadow><sphereGeometry args={[0.055, 16, 12]} /><meshStandardMaterial color={SKIN} /></mesh>
        <mesh position={[-0.31, 0.9, 0.02]} castShadow><sphereGeometry args={[0.05, 16, 12]} /><meshStandardMaterial color={SKIN} /></mesh>
        {/* 首・頭 */}
        <Cap a={[0, 1.5, 0]} b={[0, 1.56, 0]} r={0.05} color={SKIN} />
        <mesh position={[0, 1.7, 0]} castShadow><sphereGeometry args={[0.12, 24, 18]} /><meshStandardMaterial color={SKIN} roughness={0.55} /></mesh>
        <mesh position={[0, 1.76, -0.02]} castShadow><sphereGeometry args={[0.122, 24, 18, 0, Math.PI * 2, 0, 1.3]} /><meshStandardMaterial color="#2b211c" roughness={0.8} /></mesh>
      </group>
    </group>
  );
};

export const Scale: React.FC = () => (
  <group>
    <mesh position={[0, 0.035, 0]} castShadow receiveShadow>
      <boxGeometry args={[0.42, 0.06, 0.42]} />
      <meshStandardMaterial color="#f4f6f8" roughness={0.35} />
    </mesh>
    <mesh position={[0, 0.066, 0.16]}>
      <boxGeometry args={[0.16, 0.004, 0.06]} />
      <meshStandardMaterial color="#1b2a2e" emissive="#3ae08a" emissiveIntensity={0.25} />
    </mesh>
  </group>
);

export const Ground: React.FC = () => {
  const tex = useMemo(() => {
    // 芝生のまだら模様（決まった乱数で描く）
    const c = document.createElement("canvas");
    c.width = c.height = 512;
    const g = c.getContext("2d")!;
    g.fillStyle = "#6fb352"; g.fillRect(0, 0, 512, 512);
    const rnd = rand(3);
    for (let i = 0; i < 9000; i++) {
      const l = 35 + rnd() * 25;
      g.fillStyle = `hsl(${95 + rnd() * 20}, 45%, ${l}%)`;
      g.fillRect(rnd() * 512, rnd() * 512, 2 + rnd() * 3, 2 + rnd() * 3);
    }
    const tx = new THREE.CanvasTexture(c);
    tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
    tx.repeat.set(1200, 1200);
    tx.colorSpace = THREE.SRGBColorSpace;
    return tx;
  }, []);
  return (
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[6000, 6000]} />
      <meshStandardMaterial map={tex} roughness={0.95} />
    </mesh>
  );
};

// 遠くの木（目印。高く上がったのがわかるように）
export const Trees: React.FC = () => {
  const items = useMemo(() => {
    const rnd = rand(21);
    const out: { x: number; z: number; s: number }[] = [];
    while (out.length < 90) {
      const a = rnd() * Math.PI * 2, d = 16 + rnd() * 90;
      const x = Math.cos(a) * d, z = Math.sin(a) * d;
      if (z > -6 && Math.abs(x) < 40) continue; // カメラと人のあいだには置かない
      out.push({ x, z, s: 0.8 + rnd() * 1.4 });
    }
    return out;
  }, []);
  return (
    <>
      {items.map((it, i) => (
        <group key={i} position={[it.x, 0, it.z]} scale={it.s}>
          <mesh position={[0, 0.6, 0]} castShadow><cylinderGeometry args={[0.09, 0.12, 1.2, 8]} /><meshStandardMaterial color="#7a5a3c" /></mesh>
          <mesh position={[0, 1.8, 0]} castShadow><coneGeometry args={[0.8, 2.2, 10]} /><meshStandardMaterial color="#3f8f4a" roughness={0.9} /></mesh>
        </group>
      ))}
    </>
  );
};

export const CameraRig: React.FC<{ pos: THREE.Vector3; look: THREE.Vector3; fov: number }> = ({ pos, look, fov }) => {
  const { camera } = useThree();
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.copy(pos);
  cam.fov = fov;
  cam.near = 0.05; cam.far = 1500;
  cam.updateProjectionMatrix();
  cam.lookAt(look);
  return null;
};
