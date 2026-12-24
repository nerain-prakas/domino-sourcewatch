import React, { useEffect, useMemo, useRef, useState } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import * as THREE from 'three';

function makePaperTexture(revision = 0) {
 const canvas = document.createElement('canvas');
 canvas.width = 512;
 canvas.height = 680;
 const ctx = canvas.getContext('2d');
 ctx.fillStyle = revision ? '#e7dcc8' : '#f9f5ec';
 ctx.fillRect(0, 0, 512, 680);
 ctx.fillStyle = '#a58a5e';
 ctx.fillRect(42, 42, 42, 4);
 ctx.fillStyle = '#504638';
 ctx.font = 'bold 13px Arial';
 ctx.fillText('DOMINO SOURCEWATCH  /  DOCUMENT', 42, 78);
 ctx.fillStyle = '#39342c';
 ctx.font = '36px Georgia';
 ctx.fillText(revision ? 'Updated record' : 'Source record', 42, 137);
 ctx.fillStyle = '#a58a5e';
 ctx.fillRect(42, 158, 428, 2);
 ctx.font = '11px Arial';
 ctx.fillStyle = '#776b59';
 ctx.fillText('DOCUMENT INTELLIGENCE  /  REFERENCE', 42, 187);
 for (let i = 0; i < 19; i += 1) {
  ctx.globalAlpha = i === 5 || i === 6 ? 0.92 : 0.55;
  ctx.fillStyle = i === 5 || i === 6 ? '#aa8e60' : '#978d7d';
  ctx.fillRect(42, 226 + i * 18, i % 4 === 3 ? 248 : 422, 3);
 }
 ctx.globalAlpha = 1;
 ctx.fillStyle = '#85775e';
 ctx.font = '12px Arial';
 ctx.fillText('SOURCE RECORD  /  001', 42, 642);
 const texture = new THREE.CanvasTexture(canvas);
 texture.colorSpace = THREE.SRGBColorSpace;
 return texture;
}

function Paper({ x, y, z, angle = 0, revision = 0, scale = 1 }) {
 const texture = useMemo(() => makePaperTexture(revision), [revision]);
 useEffect(() => () => texture.dispose(), [texture]);
 return <group position={[x, y, z]} rotation={[0, 0, angle]} scale={scale}>
  <mesh castShadow><boxGeometry args={[1.53, 2.03, 0.026]}/><meshStandardMaterial color="#e7dece" roughness={0.72}/></mesh>
  <mesh position={[0, 0, 0.015]} receiveShadow><planeGeometry args={[1.52, 2.02]}/><meshStandardMaterial map={texture} roughness={0.84}/></mesh>
 </group>;
}

function GoldDot({ x, y, z = 0.09 }) {
 return <mesh position={[x,y,z]}><sphereGeometry args={[0.024, 14, 14]}/><meshStandardMaterial color="#a58a5e" metalness={0.32} roughness={0.34}/></mesh>;
}
function SmallDomino({ x, y, z, tilt, tone = '#eee6d9' }) {
 return <group position={[x,y,z]} rotation={[0.06,tilt,tilt*0.12]}>
  <mesh castShadow><boxGeometry args={[0.17,0.6,0.16]}/><meshStandardMaterial color={tone} roughness={0.4}/><BoxOutline width={0.17} height={0.6} depth={0.16}/></mesh>
  <GoldDot x={0} y={-0.14} z={0.083}/><GoldDot x={0} y={0.14} z={0.083}/>
 </group>;
}
function HeroInstallation() {
 const group = useRef();
 useFrame(state => {
  if (!group.current) return;
  const targetY = -0.12 + state.pointer.x * 0.12;
  group.current.rotation.y = THREE.MathUtils.lerp(group.current.rotation.y, targetY, 0.035);
  group.current.rotation.x = THREE.MathUtils.lerp(group.current.rotation.x, 0.015 - state.pointer.y * 0.06, 0.035);
  group.current.position.y = Math.sin(state.clock.elapsedTime * 0.7) * 0.035;
 });
 return <group ref={group}>
  <Paper x={-0.52} y={0.05} z={-0.36} angle={-0.15} revision={1} scale={0.97}/>
  <Paper x={-0.37} y={0.01} z={-0.18} angle={-0.075} scale={0.98}/>
  <Paper x={-0.20} y={0.02} z={0} angle={0.03}/>
  <SmallDomino x={0.88} y={-0.38} z={0.12} tilt={-0.08}/>
  <SmallDomino x={1.17} y={-0.32} z={0.04} tilt={0.07} tone="#dfd0b6"/>
  <SmallDomino x={1.46} y={-0.38} z={-0.06} tilt={-0.09}/>
  <SmallDomino x={1.75} y={-0.32} z={-0.14} tilt={0.05} tone="#d5c19e"/>
 </group>;
}
function Studio() {
 return <><ambientLight intensity={0.9}/><directionalLight position={[3,5,4]} intensity={2.1} color="#fff4df" castShadow shadow-mapSize={[1024,1024]} shadow-bias={-0.0002} shadow-normalBias={0.015}/><directionalLight position={[-4,1,2]} intensity={0.55} color="#f2eadb"/></>;
}
function CanvasBoundary({ children }) {
 return <>{children}</>;
}
export function HeroScene() {
 const mode = useSceneMode();
 return <div className="hero-scene">
  <div className="scene-orbit orbit-one"/>
  <SceneBoundary><Canvas shadows frameloop={mode} camera={{position:[0,0,5.35],fov:37}} dpr={[1,1.5]}><Studio/><HeroInstallation/></Canvas></SceneBoundary>
 </div>;
}

function DominoRow({ sectionRef }) {
 const pieces = useRef([]);
 const progress = useRef({ value:0 });
 useEffect(() => {
  const section = sectionRef && sectionRef.current;
  if (!section || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined;
  const trigger = ScrollTrigger.create({
   trigger:section, start:'top 68%', end:'bottom 42%', scrub:0.7,
   onUpdate:self => { progress.current.value = self.progress; }
  });
  return () => trigger.kill();
 }, [sectionRef]);
 useFrame(() => {
  pieces.current.forEach((piece, index) => {
   if (!piece) return;
   const begin = index * 0.16;
   const tilt = THREE.MathUtils.smoothstep(progress.current.value, begin, begin + 0.29);
   piece.rotation.z = -tilt * 1.28;
  });
 });
 const positions = [-1.38,-0.69,0,0.69,1.38];
 return <group position={[0,-0.06,0]}>
  {positions.map((x,index) => <group key={index} position={[x,0,0]}>
   <group ref={node => { pieces.current[index] = node; }} position={[0,-0.42,0]}>
    <group position={[0,0.42,0]}>
     <mesh castShadow receiveShadow><boxGeometry args={[0.32,0.84,0.17]}/><meshStandardMaterial color={index === 0 ? '#e4d6bd' : '#f0e9dd'} roughness={0.38}/><BoxOutline width={0.32} height={0.84} depth={0.17}/></mesh>
     <mesh position={[0,0,0.087]}><boxGeometry args={[0.25,0.014,0.007]}/><meshStandardMaterial color="#a58a5e" metalness={0.42} roughness={0.35}/></mesh>
     <GoldDot x={0} y={-0.21} z={0.094}/><GoldDot x={0} y={0.21} z={0.094}/>
    </group>
   </group>
  </group>)}
 </group>;
}
export function DominoScene({ sectionRef }) {
 const mode = useSceneMode();
 return <div className="domino-scene"><Canvas shadows frameloop={mode} camera={{position:[0,0,6],fov:34}} dpr={[1,1.5]}><Studio/><DominoRow sectionRef={sectionRef}/></Canvas></div>;
}

function BoxOutline({width,height,depth}) {
 const geometry = useMemo(() => new THREE.EdgesGeometry(new THREE.BoxGeometry(width,height,depth)), [width,height,depth]);
 useEffect(() => () => geometry.dispose(), [geometry]);
 return <lineSegments geometry={geometry}><lineBasicMaterial color="#a58a5e"/></lineSegments>;
}
class SceneBoundary extends React.Component {
 constructor(props) { super(props); this.state={failed:false}; }
 static getDerivedStateFromError() { return {failed:true}; }
 render() { return this.state.failed ? <div className="scene-canvas-fallback" role="img" aria-label="Decorative document illustration"><i/><i/><span>Source document</span></div> : this.props.children; }
}
function useSceneMode() {
 const [reduced,setReduced] = useState(() => window.matchMedia('(prefers-reduced-motion: reduce)').matches);
 const [hidden,setHidden] = useState(document.hidden);
 useEffect(() => {
  const media = window.matchMedia('(prefers-reduced-motion: reduce)');
  const update = () => setReduced(media.matches);
  const visibility = () => setHidden(document.hidden);
  media.addEventListener('change',update);
  document.addEventListener('visibilitychange',visibility);
  return () => { media.removeEventListener('change',update); document.removeEventListener('visibilitychange',visibility); };
 }, []);
 return reduced || hidden ? 'demand' : 'always';
}

