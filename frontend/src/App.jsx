import React, { Suspense, lazy, useEffect, useRef, useState } from 'react';
import { motion, useInView, useReducedMotion } from 'framer-motion';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import {
 ArrowRight, ArrowUpRight, AppWindow, Check, CircleHelp, Clock3, FileDiff,
 FileText, Menu, Network, RotateCcw, ScanLine, Upload, UserRoundCheck, X
} from 'lucide-react';
import './styles.css';
import { Link, Route, Routes } from 'react-router-dom';
import Dashboard from './pages/Dashboard';

gsap.registerPlugin(ScrollTrigger);
const HeroScene = lazy(() => import('./scenes/Scenes').then(module => ({ default: module.HeroScene })));
const DominoScene = lazy(() => import('./scenes/Scenes').then(module => ({ default: module.DominoScene })));
const downloadUrl = import.meta.env.VITE_PUBLIC_DEMO === "true" ? "/downloads/sourcewatch-local.zip" : "/api/download";
const navLinks = [['Home', '#home'], ['About', '#about'], ['How It Works', '#how-it-works'], ['Features', '#features'], ['Contact', '#contact']];
const chainStages = [
 { number:'01', title:'Source Document Change', text:'A new version gives the story a starting point.' },
 { number:'02', title:'Requirement Change', text:'Changed language is brought into view.' },
 { number:'03', title:'Application Impact', text:'Connected applications are surfaced for review.' },
 { number:'04', title:'Plan Reopening', text:'Potential next steps are gathered for consideration.' },
 { number:'05', title:'User Review', text:'A person checks the evidence and confirms what comes next.' }
];
const process = [
 { title:'Upload Documents', icon:Upload }, { title:'Detect Changes', icon:ScanLine },
 { title:'Identify Requirements', icon:FileDiff }, { title:'Analyze Application Impact', icon:Network },
 { title:'Review Possible Plans', icon:UserRoundCheck }
];
const features = [
 { title:'Document Change Detection', description:'See what changed between document versions.', icon:FileDiff },
 { title:'Requirement Comparison', description:'Bring related wording together for a closer look.', icon:ScanLine },
 { title:'Application Impact Tracking', description:'Follow possible effects across connected applications.', icon:AppWindow },
 { title:'Dependency Visualization', description:'Understand the relationships behind each change.', icon:Network },
 { title:'Plan Reopening', description:'Gather potential next steps around affected plans.', icon:RotateCcw },
 { title:'User Review and Approval', description:'Keep review and approval in human hands.', icon:Check }
];

function Brand() {
 return <Link to="/" className="brand-link" aria-label="Domino SourceWatch home">
  <span className="brand-mark" aria-hidden="true"><i/><i/><i/></span>
  <span className="brand-type">Domino<span>SourceWatch</span></span>
 </Link>;
}
function Header() {
 const [open, setOpen] = useState(false);
 const close = () => setOpen(false);
 return <header className="site-header" id="home">
  <Brand/>
  <button className="mobile-toggle" type="button" onClick={() => setOpen(!open)} aria-label={open ? 'Close navigation' : 'Open navigation'} aria-expanded={open}>{open ? <X/> : <Menu/>}</button>
  <nav className={open ? 'top-nav open' : 'top-nav'} aria-label="Main navigation">
   {navLinks.map(([label, href]) => <a key={label} href={href} onClick={close}>{label}</a>)}
   <Link className="nav-explore" to="/dashboard" onClick={close}>Explore <ArrowUpRight size={15}/></Link>
  </nav>
 </header>;
}
function Reveal({ children, className = '', delay = 0 }) {
 const ref = useRef(null);
 const inView = useInView(ref, { once:true, margin:'-70px' });
 const reduced = useReducedMotion();
 return <motion.div ref={ref} className={className}
  initial={reduced ? false : { opacity:0, y:22 }}
  animate={inView ? { opacity:1, y:0 } : undefined}
  transition={{ duration:0.7, delay, ease:[0.22,1,0.36,1] }}>{children}</motion.div>;
}
function Hero() {
 const ref = useRef(null);
 useEffect(() => {
  const context = gsap.context(() => {
   gsap.timeline({ defaults:{ ease:'power3.out' } })
    .from('.hero-kicker', { opacity:0, y:12, duration:0.5 })
    .from('.hero-line > span', { yPercent:110, duration:0.9, stagger:0.13 }, '-=0.15')
    .from('.hero-description, .hero-actions', { opacity:0, y:14, duration:0.65, stagger:0.13 }, '-=0.4')
    .from('.hero-visual', { opacity:0, scale:0.97, duration:1.1 }, '-=0.85');
  }, ref);
  return () => context.revert();
 }, []);
 return <section className="hero" ref={ref} aria-labelledby="hero-title">
  <div className="hero-copy">
   <div className="eyebrow hero-kicker"><span className="gold-rule"/> Document intelligence platform</div>
   <h1 id="hero-title"><span className="hero-line"><span>One Change.</span></span><span className="hero-line"><span>Multiple Impacts.</span></span><span className="hero-line accent"><span>Zero Missed Details.</span></span></h1>
   <p className="hero-description">Track evolving document requirements, understand their impact, and make informed decisions with Domino SourceWatch.</p>
   <div className="hero-actions"><a href={downloadUrl} className="button primary" download>Download local app <ArrowUpRight size={16}/></a><Link to="/dashboard" className="button text-button">Try demo <ArrowUpRight size={16}/></Link><a href="#how-it-works" className="button text-button"><span className="play-icon" aria-hidden="true"><ArrowRight size={14}/></span> Discover How It Works</a></div>
   <p className="download-note">Windows ZIP · Extract, then open Start SourceWatch.cmd. Requires Python 3.11+ and Node.js 20+. Set your AI endpoint and model in Settings.</p>
  </div>
  <div className="hero-visual">
   <div className="hero-visual-label"><span>DOMINO SOURCEWATCH</span><span>DOCUMENT / 001</span></div>
   <Suspense fallback={<div className="hero-scene scene-loading" aria-hidden="true"/>}><HeroScene/></Suspense>
   <div className="hero-visual-caption">A change, traced through its connections.</div>
  </div>
 </section>;
}
function ProblemSection() {
 const steps = [{title:'Document Change',icon:FileText},{title:'Requirement Change',icon:FileDiff},{title:'Application Impact',icon:AppWindow},{title:'Plan Reopening',icon:RotateCcw}];
 return <section className="problem section-pad" id="about" aria-labelledby="problem-title">
  <Reveal className="problem-intro"><div className="eyebrow"><span className="gold-rule"/> The idea</div><h2 id="problem-title">A Small Change Can Create a Bigger Impact.</h2><p>One update in an official document can affect multiple requirements, applications, and plans.</p></Reveal>
  <div className="simple-flow" aria-label="Document change leads to requirement change, application impact, and plan reopening">
   {steps.map(({title,icon:Icon},i)=><React.Fragment key={title}><Reveal className="flow-item" delay={i*.06}><span className="flow-icon"><Icon size={23} strokeWidth={1.35}/></span><span>{title}</span></Reveal>{i<steps.length-1&&<span className="flow-connector" aria-hidden="true"><ArrowRight size={16}/></span>}</React.Fragment>)}
  </div>
 </section>;
}
function DominoSection() {
 const sectionRef = useRef(null);
 return <section className="domino-section section-pad" id="domino-effect" ref={sectionRef} aria-labelledby="domino-title">
  <Reveal className="section-intro domino-intro"><div className="eyebrow"><span className="gold-rule"/> The domino effect</div><h2 id="domino-title">One Change. A Chain Reaction.</h2><p>Follow a source change as it travels through five connected stages.</p></Reveal>
  <div className="domino-art" aria-label="Five dominoes illustrate the document review chain reaction"><Suspense fallback={<div className="domino-scene scene-loading" aria-hidden="true"/>}><DominoScene sectionRef={sectionRef}/></Suspense></div>
  <div className="chain-labels">{chainStages.map(stage=><div className="chain-label" key={stage.number}><span className="stage-number">{stage.number}</span><h3>{stage.title}</h3><p>{stage.text}</p></div>)}</div>
 </section>;
}
function ProcessSection() {
 return <section className="process section-pad" id="how-it-works" aria-labelledby="process-title">
  <Reveal className="section-intro"><div className="eyebrow"><span className="gold-rule"/> A considered workflow</div><h2 id="process-title">From Document Changes to Informed Decisions.</h2></Reveal>
  <div className="process-row">{process.map(({title,icon:Icon},i)=><Reveal key={title} className="process-item" delay={i*.07}><div className="process-icon-wrap"><Icon size={23} strokeWidth={1.35}/><span className="process-index">0{i+1}</span></div><h3>{title}</h3></Reveal>)}</div>
 </section>;
}
function FeaturesSection() {
 return <section className="features section-pad" id="features" aria-labelledby="features-title">
  <Reveal className="section-intro"><div className="eyebrow"><span className="gold-rule"/> Connected by design</div><h2 id="features-title">Everything Connected. Every Change Understood.</h2></Reveal>
  <div className="feature-grid">{features.map(({title,description,icon:Icon},i)=><Reveal key={title} className="feature-item" delay={(i%3)*.05}><Icon size={22} strokeWidth={1.35}/><h3>{title}</h3><p>{description}</p></Reveal>)}</div>
 </section>;
}
function TrustSection() {
 const statuses = [
  {label:'Confirmed',note:'Reviewed and verified by a person.',icon:Check,variant:'confirmed'},
  {label:'Needs Review',note:'A possible impact is ready for attention.',icon:Clock3,variant:'review'},
  {label:'Unknown / Awaiting Confirmation',note:'There is not enough information to confirm an impact.',icon:CircleHelp,variant:'unknown'}
 ];
 return <section className="trust section-pad" aria-labelledby="trust-title">
  <Reveal className="trust-intro"><div className="eyebrow"><span className="gold-rule"/> Clear status, clear context</div><h2 id="trust-title">Clarity in Every Change.</h2><p>Possible impacts stay open to review until a person verifies them.</p></Reveal>
  <div className="status-list">{statuses.map(({label,note,icon:Icon,variant})=><Reveal className="status-item" key={label}><span className={'status-icon '+variant}><Icon size={17}/></span><span className="status-copy"><b>{label}</b><small>{note}</small></span></Reveal>)}</div>
 </section>;
}
function Closing() {
 return <section className="closing" id="contact" aria-labelledby="closing-title"><Reveal className="closing-inner"><div className="eyebrow light"><span className="gold-rule"/> Domino SourceWatch</div><h2 id="closing-title">Every Change Matters.<br/>Every Connection Counts.</h2><p>Understand document changes, trace their impact, and make informed decisions with Domino SourceWatch.</p><Link className="button closing-button" to="/dashboard">Explore SourceWatch <ArrowUpRight size={16}/></Link></Reveal></section>;
}
function LandingPage() {
 return <div className="landing-page"><Header/><main><Hero/><ProblemSection/><DominoSection/><ProcessSection/><FeaturesSection/><TrustSection/><Closing/></main><Footer/></div>;
}
function Footer() {
 return <footer className="site-footer"><Brand/><nav aria-label="Footer navigation">{navLinks.map(([label,href])=><a key={label} href={href}>{label}</a>)}</nav><small>© {new Date().getFullYear()} Domino SourceWatch</small></footer>;
}
export default function App() {
 return <Routes><Route path="/" element={<LandingPage/>}/><Route path="/dashboard" element={<Dashboard/>}/><Route path="*" element={<LandingPage/>}/></Routes>;
}
