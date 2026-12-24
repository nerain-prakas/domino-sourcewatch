import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const app=fs.readFileSync(new URL('../src/App.jsx',import.meta.url),'utf8');
const dashboard=fs.readFileSync(new URL('../src/pages/Dashboard.jsx',import.meta.url),'utf8');
const legacy=fs.readFileSync(new URL('../src/legacy/app.js',import.meta.url),'utf8');

test('the landing page includes the requested sections',()=>{
 for(const id of ['home','about','domino-effect','how-it-works','features','contact']) assert.ok(app.includes('id="'+id+'"'),id);
 for(const heading of ['A Small Change Can Create a Bigger Impact.','One Change. A Chain Reaction.','From Document Changes to Informed Decisions.','Everything Connected. Every Change Understood.','Clarity in Every Change.','Every Change Matters.']) assert.ok(app.includes(heading),heading);
});
test('landing Explore links lead to the existing workspace route',()=>{
 assert.ok(app.includes('to="/dashboard"'));
 assert.ok(app.includes('path="/dashboard"'));
 assert.ok(dashboard.includes('src="/legacy.html"'));
 assert.ok(legacy.includes('function dashboardPage()'));
});
test('the existing dashboard opens directly and retains application filters',()=>{
 assert.match(legacy,/let isLoggedIn = true/);
 assert.match(legacy,/let isLanding = false/);
 assert.ok(legacy.includes('document.querySelectorAll(".filter-btn")'));
 assert.ok(legacy.includes('function impactPage()'));
});
test('the 3D domino sequence follows scroll and respects reduced motion',()=>{
 const scene=fs.readFileSync(new URL('../src/scenes/Scenes.jsx',import.meta.url),'utf8');
 assert.ok(scene.includes('ScrollTrigger.create'));
 assert.ok(scene.includes('prefers-reduced-motion: reduce'));
 assert.ok(scene.includes('smoothstep'));
});
