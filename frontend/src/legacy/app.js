import * as THREE from "three";
import gsap from "gsap";
import { demoApi } from "./public-demo.js";
const PUBLIC_DEMO = import.meta.env.VITE_PUBLIC_DEMO === "true";
import { iconMarkup } from "./icons.js";
window.lucide = { createIcons() {} };
import { applicationSummary } from "./application-summary.js";
window.THREE = THREE;
window.gsap = gsap;
const demoData = {
  applications: [
    { name: "Enrollment Portal", requirement: "Identity verification disclosure", impact: "Update the applicant identity review notice and consent language.", status: "confirmed" },
    { name: "Scholarship Suite", requirement: "Income evidence cutoff", impact: "Recheck supporting-document deadline logic for existing cases.", status: "review" },
    { name: "Student Records Hub", requirement: "Data retention schedule", impact: "Validate archive and deletion workflows against the revised schedule.", status: "unknown" },
    { name: "Aid Calculator", requirement: "Dependency status criteria", impact: "Review eligibility calculations for changed household dependency rules.", status: "review" },
  ],
  activity: [
    { icon: "file-up", title: "Document uploaded", text: "Academic Aid Policy v4.pdf was added", time: "12 min" },
    { icon: "git-compare-arrows", title: "Source change detected", text: "3 requirement-level differences detected", time: "10 min" },
    { icon: "file-check-2", title: "Requirement modified", text: "Identity verification disclosure changed", time: "8 min" },
    { icon: "boxes", title: "Applications affected", text: "4 applications require impact review", time: "5 min" },
  ],
};

const $ = (selector) => document.querySelector(selector);
let currentPage = "dashboard";
let comparison = null;
let changeSource = "";
let extractedNotice = null;
let discoveredSources = null;
let selectedNoticeApplication = "";
let workspace = { applications: [], requirements: [], changes: [], plans: [] };
let workspaceError = "";
async function api(path, options) {
  if (PUBLIC_DEMO) return demoApi(path, options);
  const response = await fetch(`/api${path}`, options);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Request failed");
  return data;
}
async function refreshWorkspace() {
  try {
    const [applications, requirements, changes, monitoring, settings] = await Promise.all([api('/applications'), api('/requirements'), api('/changes'), api('/monitoring'), api('/settings')]);
    const plans = await Promise.all(applications.map(async app => ({...app, requirements: await api(`/applications/${app.id}/plans`)})));
    workspace = { applications, requirements, changes, plans, monitoring, settings }; workspaceError = "";

  } catch (error) { workspaceError = error.message; }
  render();
}
const updateOptions = data => ({method:"PUT", headers:{"Content-Type":"application/json"}, body:JSON.stringify(data)});
const jsonOptions = data => ({method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(data)});
let selectedChange = 0;
let isLoggedIn = true;
let isLanding = false;

function icon(name, size = 18) {
  return iconMarkup(name, size);
}

function brand() {
  return `<div class="brand">
    <div class="brand-mark">${icon("blocks", 23)}</div>
    <div class="brand-name">Domino <span>SourceWatch</span></div>
  </div>`;
}

function landingPage() {
  return `<main class="landing-page">
    <nav class="landing-nav">
      ${brand()}
      <div class="landing-nav-actions">
        <button class="landing-link" data-discover="story">The Story</button>
        <button class="landing-link" data-discover="domino">Domino Effect</button>
        <button class="landing-enter" id="enter-dashboard">Enter SourceWatch ${icon("arrow-up-right",16)}</button>
      </div>
    </nav>
    <section class="landing-hero">
      <div class="hero-copy">
        <span class="editorial-kicker">INTELLIGENCE BEYOND DOCUMENTS</span>
        <h1>One Change.<br><em>Multiple Impacts.</em><br>Zero Missed Details.</h1>
        <p>Track evolving requirements, understand cascading application impacts, and reopen plans with document change intelligence.</p>
        <div class="hero-actions">
          <button class="editorial-primary" id="explore-dashboard">Explore Dashboard ${icon("arrow-right",16)}</button>
          <button class="editorial-secondary" data-discover="story">Discover How It Works</button>
        </div>
      </div>
      <div class="hero-art">
        <div class="three-scene hero-3d" data-three="login" aria-label="Floating sculptural document installation"></div>
        <div class="sculpture-label label-one"><span>01</span><small>Source signal</small></div>
        <div class="sculpture-label label-two"><span>04</span><small>Plan context</small></div>
      </div>
    </section>
    <section class="editorial-story" id="story">
      <div class="story-number">01 / 03</div>
      <div class="story-copy">
        <span class="editorial-kicker">THE CHAIN OF CONSEQUENCE</span>
        <h2>Every Change<br>Tells a Bigger Story.</h2>
        <p>A single revision in an official document may alter a requirement, affect a system, reopen an existing plan, and require human judgment.</p>
      </div>
      <div class="story-art">
        <div class="paper-sheet sheet-back"></div>
        <div class="paper-sheet sheet-mid"></div>
        <div class="paper-sheet sheet-front">
          <small>DOCUMENT REVISION</small>
          <strong>Identity verification<br>disclosure</strong>
          <span>MODIFIED · FICTIONAL DEMO</span>
        </div>
      </div>
    </section>
    <section class="editorial-domino" id="domino">
      <div class="domino-heading">
        <span class="editorial-kicker">DOMINO EFFECT</span>
        <h2>One Change.<br>A Chain of Consequences.</h2>
      </div>
      <div class="architectural-chain">
        ${[
          ["01","Source Document","A revision is detected","file-text"],
          ["02","Requirement Changed","An obligation is clarified","git-compare-arrows"],
          ["03","Applications Affected","Systems enter review","blocks"],
          ["04","Plans Reopened","Actions are reconsidered","route"],
          ["05","User Review","A person makes the decision","circle-check-big"]
        ].map((stage,i)=>`<button class="architecture-stage" data-stage="${i}">
          <span class="stage-index">${stage[0]}</span>
          <div class="stage-object">${icon(stage[3],22)}</div>
          <strong>${stage[1]}</strong>
          <small>${stage[2]}</small>
        </button>`).join("")}
      </div>
    </section>
    <section class="editorial-cta">
      <span class="editorial-kicker">CONTINUOUS AWARENESS</span>
      <h2>Stay Ahead of<br>Every Change.</h2>
      <button class="editorial-primary" id="final-enter">Enter SourceWatch ${icon("arrow-up-right",16)}</button>
    </section>
  </main>`;
}

function loginPage() {
  return `<main class="login-shell">
    <canvas class="cinematic-canvas" id="cinematic-login" aria-hidden="true"></canvas>
    <div class="cinematic-vignette"></div>
    <section class="login-visual">
      ${brand()}
      <div class="three-scene login-3d" data-three="login" aria-hidden="true"></div>
      <div class="visual-copy">
        <h1>Watch every source.<br>Understand the impact.</h1>
        <p>Turn document changes into clear, traceable action across every application.</p>
      </div>
      <div class="doc-orbit">
        <div class="doc-card"><div class="doc-lines"><span></span><span></span><span></span><span></span></div></div>
        <div class="doc-card second"><div class="doc-lines"><span></span><span></span><span></span></div><div class="orb">${icon("sparkles",28)}</div></div>
      </div>
    </section>
    <section class="login-form-side">
      <form class="login-card" id="login-form">
        <h2>Welcome Back</h2>
        <p>Sign in to your SourceWatch workspace</p>
        <div class="field">
          <label>Email address</label>
          <div class="input-wrap">${icon("mail")}<input type="email" value="analyst@sourcewatch.demo" required placeholder="name@company.com"></div>
        </div>
        <div class="field">
          <label>Password</label>
          <div class="input-wrap">${icon("lock")}<input id="password" type="password" value="sourcewatch" required placeholder="Enter your password"><button type="button" class="password-toggle" id="password-toggle" aria-label="Show password">${icon("eye")}</button></div>
        </div>
        <div class="login-options"><label><input type="checkbox" checked> Remember me</label><a href="#" id="forgot-link">Forgot password?</a></div>
        <button class="primary-btn" type="submit">Sign in to workspace ${icon("arrow-right",16)}</button>
        <div class="demo-note">Demonstration workspace · fictional sample data</div>
      </form>
    </section>
  </main>`;
}

function sidebar() {
  const items = [
    ["dashboard","layout-dashboard","Dashboard"], ["upload","cloud-upload","Document Upload"],
    ["changes","git-compare-arrows","Source Changes"], ["impact","blocks","Application Impact"],
    ["plans","route","Possible Plans"], ["timeline","history","Activity Timeline"],
    ["settings","settings","Settings"], ["guide","book-open","Guide"]
  ];
  return `<aside class="sidebar" id="sidebar">
    ${brand()}
    <nav class="nav-list">
      ${items.map(([id,ic,label]) => `<button class="nav-item ${currentPage===id?'active':''}" data-page="${id}">${icon(ic)}<span>${label}</span></button>`).join("")}
    </nav>
    <div class="sidebar-bottom">
      <div class="sidebar-user"><div><strong>Local workspace</strong><small>Saved on this computer</small></div></div>
    </div>
  </aside>`;
}

function shell(content) {
  const titles = { dashboard:"Dashboard",upload:"Document Upload",changes:"Source Changes",impact:"Application Impact",plans:"Possible Plans",timeline:"Activity Timeline",settings:"Settings",guide:"Guide" };
  return `<div class="app-shell">${sidebar()}<main class="main">
    <header class="topbar">
      <div style="display:flex;align-items:center;gap:10px"><button class="icon-btn mobile-menu" id="mobile-menu">${icon("menu")}</button><h2>${titles[currentPage]}</h2></div>
      <div class="top-actions"><span>Local workspace</span></div>
    </header>
    <section class="content">${PUBLIC_DEMO ? `<div class="public-demo-banner"><span>Interactive demo · fictional data only · resets on reload</span><button class="secondary-btn" id="demo-change">Simulate notice change</button><button class="secondary-btn" id="demo-reset">Reset</button><a href="/downloads/sourcewatch-local.zip" download>Download local app ↗</a></div>` : ""}${workspaceError ? `<p role="alert">Backend unavailable: ${escapeHtml(workspaceError)}</p>` : ""}${content}</section>
  </main></div>`;
}

function statCard(iconName, label, value) {
  return `<article class="stat-card"><div class="stat-icon">${icon(iconName,21)}</div><div class="stat-copy"><small>${label}</small><strong>${value}</strong></div></article>`;
}

function dashboardPage() {
  return `<div class="page-heading"><div><h1>Good morning, Alex</h1><p>Here is what changed across your monitored sources.</p></div><div class="heading-actions"><button class="secondary-btn" id="refresh-btn">${icon("refresh-cw",15)}<span>Refresh sources</span></button></div></div>
  <section class="panel digital-campus" style="margin-bottom:18px">
    <div class="campus-copy">
      <span class="cyber-kicker"><i></i> DOCUMENT INTELLIGENCE OVERVIEW</span>
      <h2>Source impact network</h2>
      <p>Policy signal mapped across connected applications.</p>
      <div class="campus-metrics"><span><strong>98.4%</strong><small>System health</small></span><span><strong>12</strong><small>Live signals</small></span><span><strong>4</strong><small>Review targets</small></span></div>
    </div>
    <div class="three-scene dashboard-3d" data-three="network" aria-label="Animated source impact 3D network"></div>
  </section>
  <div class="stats-grid">
    ${statCard("blocks","Total Applications","24")}
    ${statCard("badge-check","Confirmed Requirements","18")}
    ${statCard("circle-alert","Needs Review","7")}
    ${statCard("circle-help","Unknown Requirements","4")}
    ${statCard("file-clock","Recent Source Changes","12")}
    ${statCard("calendar-clock","Upcoming Deadlines","5")}
  </div>
  <div class="dashboard-grid">
    <div>
      <section class="panel chart-panel">
        <div class="panel-header"><h3>Source changes overview</h3><small>Last 6 months</small></div>
        <div class="chart">
          ${[["52","44"],["68","58"],["48","40"],["78","62"],["62","53"],["82","70"]].map(([a,b])=>`<div class="bar-group"><div class="bar blue" style="height:${a}%"></div><div class="bar cyan" style="height:${b}%"></div></div>`).join("")}
        </div>
        <div class="chart-labels"><span>Jul</span><span>Aug</span><span>Sep</span><span>Oct</span><span>Nov</span><span>Dec</span></div>
      </section>
      <section class="panel" style="margin-top:18px">
        <div class="panel-header"><h3>Quick actions</h3></div>
        <div class="quick-actions">
          <button class="quick-action" data-go="upload">${icon("upload-cloud",18)}Upload documents</button>
          <button class="quick-action" data-go="changes">${icon("git-compare",18)}Review changes</button>
          <button class="quick-action" data-go="plans">${icon("route",18)}Create action plan</button>
        </div>
      </section>
    </div>
    <div>
      <section class="panel">
        <div class="panel-header"><h3>Recent activity</h3><small>Today</small></div>
        <div class="activity-list">${demoData.activity.map(a=>`<div class="activity-row"><div class="activity-symbol">${icon(a.icon,16)}</div><div><strong>${a.title}</strong><p>${a.text}</p></div><time>${a.time}</time></div>`).join("")}</div>
      </section>
      <section class="panel" style="margin-top:18px">
        <div class="panel-header"><h3>Monitoring status</h3><span class="status-dot"></span></div>
        <div class="status-content"><div class="status-line"><span><i class="status-dot"></i>Sources operational</span><strong>98%</strong></div><div class="progress"><span style="width:98%"></span></div><div class="status-line"><span>Documents checked</span><strong>146</strong></div><div class="status-line"><span>Next scheduled scan</span><strong>09:30</strong></div></div>
      </section>
      <section class="panel" style="margin-top:18px">
        <div class="panel-header"><h3>Notifications</h3><small>3 new</small></div>
        <div class="status-content">
          <div class="notification-item">${icon("triangle-alert",16)}<div><strong>Review requested</strong><p>One modified requirement needs analyst confirmation.</p></div></div>
          <div class="notification-item">${icon("calendar",16)}<div><strong>Deadline approaching</strong><p>Admission evidence policy review is due in 4 days.</p></div></div>
        </div>
      </section>
    </div>
  </div>`;
}

function uploadPage() {
  if (PUBLIC_DEMO) return `<div class="page-heading"><div><h1>Try a notice change</h1><p>This demo uses fictional notices. Your files stay off this website.</p></div></div><section class="panel notice-review"><table class="notice-table"><thead><tr><th>Original notice</th><th>Updated notice</th></tr></thead><tbody><tr><td>Applicants must submit a transcript.</td><td>Applicants must submit a consolidated transcript.</td></tr></tbody></table><p>Choose “Simulate notice change” above, then review Source Changes, Application Impact, and Possible Plans.</p><a href="/downloads/sourcewatch-local.zip" download>Download the local app to analyze your own documents.</a></section>`;

  return `<div class="page-heading"><div><h1>Notice requirements</h1><p>Add a notice, review requirements, and track changes.</p></div></div>
  <form class="panel" id="linked-source-form" style="padding:24px;display:grid;gap:14px;margin-bottom:18px"><h3>Step 1 · Add the original notice</h3><p>Start with the notice that supported your existing application. Review and save its requirements first.</p><label>Application <select name="application" required><option value="">Choose your application</option>${workspace.applications.map(a=>`<option value="${a.id}" ${String(a.id)===String(selectedNoticeApplication)?"selected":""}>${escapeHtml(a.name)}</option>`).join("")}</select></label>${!workspace.applications.length ? `<p>Create an application on the Dashboard first.</p><button class="secondary-btn" type="button" data-go="dashboard">Create an application</button>` : ""}<label>Notice link <input name="url" type="url" required style="width:100%" placeholder="https://example.org/notice.pdf"></label><label><input type="checkbox" name="official" required> This is the correct official notice.</label><button class="primary-btn" type="submit">Extract requirements</button><p role="alert" id="linked-error"></p></form>
<details class="notice-alternative"><summary>Don’t have a link? Search for a notice</summary>  <form class="panel" id="find-notice-form" style="padding:24px;display:grid;gap:14px;margin-bottom:18px"><h3>Find an official notice</h3><p>Find candidate sources using web search and local AI. The application name and organization are sent to Bing. Results are unverified; check the organization and current version yourself.</p><label>Application <select name="application" required><option value="">Choose an application</option>${workspace.applications.map(a => `<option value="${a.id}">${escapeHtml(a.name)} · ${escapeHtml(a.organization)}</option>`).join('')}</select></label><button class="secondary-btn">Find sources</button><p role="alert" id="discovery-error"></p></form>${discoveredSources ? `<section class="panel" style="padding:24px;margin-bottom:18px"><h3>Possible sources</h3><p>Search results are unverified. Open and confirm the official source before selecting it. ${discoveredSources.model ? `AI model: ${escapeHtml(discoveredSources.model)}` : 'AI ranking unavailable; showing search results.'}</p>${discoveredSources.results.map((r,i)=>`<p style="margin:12px 0">${r.ai_suggested ? 'AI suggested · ' : ''}<a href="${escapeHtml(r.url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(r.title)}</a> <button class="secondary-btn choose-source" data-index="${i}">Use this link</button><br><small>${escapeHtml(r.url)}</small></p>`).join('') || 'No results found. You can paste an official link below.'}</section>` : ''}
</details><details class="notice-alternative"><summary>Upload the original notice from your computer</summary>  <form class="panel" id="extract-form" style="padding:24px;display:grid;gap:14px;margin-bottom:18px"><h3>Analyze an uploaded notice</h3><p>Uploaded notice text is stored locally. PDFs, image files, and HTML files are supported. Use a link above to avoid storing the full text.</p><p>Use local AI to suggest requirements. It can miss or misinterpret text; review the whole notice. All extracted sentences are shown below.</p><label>Original notice <input name="notice" type="file" accept=".pdf,application/pdf,image/png,image/jpeg,image/gif,image/webp,.html,text/html" required></label><button class="primary-btn">Find candidates</button><p role="alert" id="extract-error"></p></form>
</details>
  ${extractedNotice ? requirementReviewTable() : ""}
  ${noticeSourcesTable()}

  `;
}

function noticeSourcesTable() {
 const sources=[...new Map(workspace.requirements.filter(r=>r.source_id).map(r=>[r.source_id,r])).values()];
 const linked=sources.filter(r=>r.source_url), uploaded=sources.filter(r=>!r.source_url);
 const applications=id=>[...new Set(workspace.requirements.filter(r=>r.source_id===id).map(r=>r.application_name))].map(escapeHtml).join(', ');
 return `<section class="panel notice-review source-list"><h3>Linked notices</h3><p class="notice-hint">Checked every 6 hours while the local app is running. Check any notice now.</p><div class="notice-table-scroll"><table class="notice-table"><thead><tr><th>Notice</th><th>Applications</th><th>Last check</th><th>Action</th></tr></thead><tbody>${linked.map(r=>{const m=(workspace.monitoring||[]).find(x=>x.id===r.source_id);return `<tr><td><a href="${escapeHtml(r.source_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(r.source_url)}</a></td><td>${applications(r.source_id)}</td><td>${escapeHtml(m?.checked_at ? new Date(m.checked_at).toLocaleString() : 'Not checked yet')}<small class="change-meta">${escapeHtml(m?.outcome || 'Pending')}</small></td><td><button type="button" class="secondary-btn check-source" data-source="${r.source_id}">Check now</button></td></tr>`;}).join('') || '<tr><td colspan="4">No linked notices yet.</td></tr>'}</tbody></table></div><p id="source-table-error" role="alert"></p></section>
 <section class="panel notice-review source-list"><h3>Step 2 · Upload an updated notice</h3><p class="notice-hint">Choose the original notice below, then select its updated version. Each row is a different original.</p><div class="notice-table-scroll"><table class="notice-table"><thead><tr><th>Original notice</th><th>Applications</th><th>Updated file</th><th>Action</th></tr></thead><tbody>${uploaded.map(r=>`<tr><td>${escapeHtml(r.source_filename || 'Uploaded notice')}<small class="change-meta">${escapeHtml(r.description)}</small></td><td>${applications(r.source_id)}</td><td><input type="file" name="updated" form="compare-source-${r.source_id}" accept=".pdf,application/pdf,image/png,image/jpeg,image/gif,image/webp,.html,text/html" required aria-label="Updated notice for ${escapeHtml(r.source_filename || 'uploaded notice')}"></td><td><form class="compare-source" id="compare-source-${r.source_id}" data-source="${r.source_id}"><button class="secondary-btn">Compare</button><p role="alert"></p></form></td></tr>`).join('') || '<tr><td colspan="4">Upload an original notice and save a reviewed requirement first.</td></tr>'}</tbody></table></div></section>`;
}

function requirementReviewTable() {
  const notice = extractedNotice;
  const suggested = notice.candidates.some(c => c.suggested);
  return `<section class="panel notice-review"><div class="notice-review-heading"><h3>Requirements</h3><span>${notice.candidates.filter(c=>c.suggested).length} suggested</span></div>
    <div class="notice-review-tools"><a href="${escapeHtml(notice.filename.startsWith('https://') ? notice.filename : '#')}" target="_blank" rel="noopener noreferrer">Open notice ↗</a>${(notice.images || []).map(url=>`<a href="${escapeHtml(url)}" target="_blank" rel="noopener noreferrer">Original image ↗</a>`).join('')}<label><input type="checkbox" id="show-other-text"> Show other text</label></div>
    <p class="notice-hint">Check the evidence, edit if needed, then mark reviewed and save.</p>
    <div class="notice-table-scroll"><table class="notice-table"><caption class="sr-only">Extracted requirements for review</caption><thead><tr><th scope="col">Requirement</th><th scope="col">Source evidence</th><th scope="col">Application</th><th scope="col">Review</th></tr></thead><tbody>
    ${notice.candidates.map((c,i)=>`<tr class="${c.suggested || !suggested ? '' : 'other-candidate'}"><td><textarea name="description" form="candidate-${i}" rows="3" required aria-label="Requirement ${i+1}">${escapeHtml(c.description || c.sentence)}</textarea></td><td><details><summary>View text · section ${c.page}</summary><blockquote>${escapeHtml(c.sentence)}</blockquote><p>${escapeHtml(c.context)}</p></details></td><td><select name="application" form="candidate-${i}" required aria-label="Application for requirement ${i+1}"><option value="">Choose application</option>${workspace.applications.map(a=>`<option value="${a.id}" ${String(a.id)===String(selectedNoticeApplication)?'selected':''}>${escapeHtml(a.name)}</option>`).join('')}</select></td><td><form class="candidate-form" id="candidate-${i}" data-index="${i}"><label><input type="checkbox" name="reviewed" required ${c.saved?'checked disabled':''}> Reviewed</label><button class="secondary-btn" ${c.saved?'disabled':''}>${c.saved?'Saved':'Save'}</button><p role="alert"></p></form></td></tr>`).join('') || '<tr><td colspan="4">No text found.</td></tr>'}
    </tbody></table></div></section>`;
}

function escapeHtml(value) {
  return String(value ?? "Not identified").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
}

function realChangesPage() {
  const sources = [...new Map([...workspace.requirements.filter(r=>r.source_id).map(r=>[String(r.source_id), {id:String(r.source_id), name:r.source_url || r.source_filename || r.description, linked:!!r.source_url}]), ...workspace.changes.filter(c=>c.source_id && !workspace.requirements.some(r=>r.source_id===c.source_id)).map(c=>[String(c.source_id), {id:String(c.source_id),name:c.filename || 'Uploaded notice',linked:!!c.source_url}])]).values()];
  if (!sources.some(s=>s.id===changeSource)) changeSource=sources[0]?.id || '';
  const source=sources.find(s=>s.id===changeSource);
  const results=[...new Map(workspace.changes.filter(c=>String(c.source_id)===changeSource).map(c=>[c.evidence_id,c]).reverse()).values()].sort((a,b)=>b.id-a.id);
  const monitoring=(workspace.monitoring || []).find(m=>String(m.id)===changeSource);
  const tracked=[...new Map(workspace.requirements.filter(r=>String(r.source_id)===changeSource).map(r=>[r.evidence_id,r])).values()];
  const detail=comparison && String(comparison.source_id)===changeSource ? `<details open class="notice-alternative"><summary>Evidence details</summary><p>${escapeHtml(comparison.message)}</p><h4>Original text</h4><p>${escapeHtml(comparison.old_context || comparison.old_text)}</p><h4>Current text</h4><p>${escapeHtml(comparison.new_context || comparison.new_text || 'No matching text found')}</p></details>` : '';
  return `<div class="page-heading"><div><h1>Source changes</h1><p>Saving a requirement starts tracking it. A change is reported after the notice is checked.</p></div></div><section class="panel notice-review"><div class="notice-review-tools"><label>Notice <select id="change-source">${sources.map(s=>`<option value="${s.id}" ${s.id===changeSource?'selected':''}>${escapeHtml(s.name)}</option>`).join('')}</select></label>${source?.linked ? '<button class="secondary-btn" id="check-selected-source">Check now</button>' : '<button class="secondary-btn" data-go="upload">Compare updated file</button>'}<button class="secondary-btn" id="reload-changes">Refresh</button></div><p id="source-check-message" role="status">${escapeHtml(monitoring?.checked_at ? `Last checked: ${monitoring.checked_at} · ${monitoring.message}` : results.length ? `Last compared: ${results[0].detected_at} · ${results.filter(c=>c.status==='needs_review').length} evidence item(s) need review.` : 'Not checked yet. The saved requirements are the starting evidence, not detected changes.')}</p><div class="notice-table-scroll"><table class="notice-table source-changes-table"><caption class="sr-only">Source comparison and affected requirements</caption><thead><tr><th scope="col">Requirement / application</th><th scope="col">Old source text</th><th scope="col">New source text</th><th scope="col">Result</th></tr></thead><tbody>${(tracked.length ? tracked.map(r=>({requirement:r,result:results.find(c=>c.evidence_id===r.evidence_id)})) : results.map(c=>({requirement:null,result:c}))).map(({requirement:r,result:c})=>{
    const affected=c?.requirements || workspace.requirements.filter(item=>item.evidence_id===r?.evidence_id);
    const names=[...new Set(affected.map(item=>item.application_name))];
    const before=c ? (c.change_type==='context_changed' ? c.old_context : c.old_text) : r?.evidence_sentence;
    const after=c ? (c.change_type==='context_changed' ? c.new_context : c.new_text) : null;
    return `<tr><td><strong>${escapeHtml(r?.description || affected[0]?.description || 'Tracked evidence')}</strong>${names.length ? `<small class="change-meta">${escapeHtml(names.join(', '))}</small>` : ''}</td><td>${escapeHtml(before || 'No saved source text')}</td><td>${escapeHtml(after || (c?.status==='unavailable' ? 'Source unavailable' : c ? 'Supporting text not found' : 'Awaiting first check'))}</td><td><span class="change-status ${c?.status || ''}">${c ? escapeHtml(c.status==='current'?'Unchanged':c.status.replaceAll('_',' ')) : 'Not checked'}</span>${c ? `<small class="change-meta">${escapeHtml(c.detected_at)}</small><button class="secondary-btn view-change" data-id="${c.id}">Details</button>` : ''}</td></tr>`;
  }).join('') || '<tr><td colspan="4">No tracked evidence for this notice yet.</td></tr>'}</tbody></table></div></section>${detail}`;
}

function changesPage() {
  const changes = [
    ["Identity verification disclosure","High impact · 2 applications"],
    ["Income evidence cutoff","Medium impact · 1 application"],
    ["Data retention schedule","Uncertain impact · 1 application"],
  ];
  return `<div class="page-heading"><div><h1>Source change viewer</h1><p>Fictional demonstration comparison · no verified results</p></div><div class="heading-actions"><button class="secondary-btn" id="export-summary">${icon("download",15)}Export summary</button></div></div>
  <div class="comparison-layout">
    <section class="document-viewer"><div class="viewer-header"><strong>${icon("file-text",16)}Academic Aid Policy</strong><span class="version-badge">ORIGINAL · v3.0</span></div><div class="document-text"><h4>Section 4 — Applicant Evidence</h4><p>Applicants must provide proof of household income <span class="removed">within thirty calendar days</span> of submitting an application.</p><p>Identity records <span class="removed">may be reviewed manually</span> by the assigned records officer.</p><h4>Section 7 — Record Retention</h4><p>Supporting documents <span class="removed">must be retained for five years</span> after a final eligibility decision.</p><p>Additional evidence may be requested before an application is marked complete.</p></div></section>
    <section class="document-viewer"><div class="viewer-header"><strong>${icon("file-text",16)}Academic Aid Policy</strong><span class="version-badge" style="background:#dcfce7;color:#15803d">UPDATED · v4.0</span></div><div class="document-text"><h4>Section 4 — Applicant Evidence</h4><p>Applicants must provide proof of household income <span class="added">within twenty calendar days</span> of submitting an application.</p><p>Identity records <span class="added">must use the approved digital verification process</span> by the assigned records officer.</p><h4>Section 7 — Record Retention</h4><p>Supporting documents <span class="modified">will follow the revised retention schedule</span> after a final eligibility decision.</p><p><span class="added">New: unresolved identity exceptions must be referred for manual review.</span></p></div></section>
    <aside class="change-sidebar">
      <section class="panel change-summary"><h3>Detected changes</h3>
        <div class="legend-row"><div class="legend-name"><span class="legend-swatch" style="background:#22c55e"></span>Added</div><strong>3</strong></div>
        <div class="legend-row"><div class="legend-name"><span class="legend-swatch" style="background:#ef4444"></span>Removed</div><strong>3</strong></div>
        <div class="legend-row"><div class="legend-name"><span class="legend-swatch" style="background:#f59e0b"></span>Modified</div><strong>1</strong></div>
      </section>
      <section class="panel" style="padding:12px"><h3 style="font-size:14px;margin:4px 4px 8px">Related requirements</h3>${changes.map((c,i)=>`<div class="change-card ${i===selectedChange?'active':''}" data-change="${i}"><strong>${c[0]}</strong><small>${c[1]}</small></div>`).join("")}</section>
    </aside>
  </div>`;
}

function impactPage() {
  return `<div class="page-heading"><div><h1>Application impact</h1><p>Trace detected changes to affected systems and review status.</p></div></div>
  <div class="impact-filter"><button class="filter-btn active" data-filter="all">All applications</button><button class="filter-btn" data-filter="review">Needs review</button><button class="filter-btn" data-filter="confirmed">Confirmed</button><button class="filter-btn" data-filter="unknown">Unknown</button></div>
  <section class="panel" style="padding:16px;margin-bottom:18px">
    <div class="panel-header" style="margin:-16px -16px 14px"><h3>Domino Effect Workflow</h3><small>Interactive impact chain</small></div>
    <div class="impact-flow" id="domino-flow">
      ${[
        ["file-search","Source document change","Policy v4 uploaded"],
        ["file-check-2","Requirement change","Identity disclosure revised"],
        ["blocks","Application impact","4 applications affected"],
        ["route","Plan reopening","Actions suggested"],
        ["user-check","User review","Approval pending"]
      ].map((f,i)=>i===4?`<div class="flow-card domino-node" data-node="${i}">${icon(f[0],20)}<strong>${f[1]}</strong><small>${f[2]}</small></div>`:`<div class="flow-card domino-node" data-node="${i}">${icon(f[0],20)}<strong>${f[1]}</strong><small>${f[2]}</small></div><div class="flow-arrow"></div>`).join("")}
    </div>
  </section>
  <div class="impact-flow">
    <div class="flow-card">${icon("file-search",20)}<strong>Source change</strong><small>Policy v4 uploaded</small></div><div class="flow-arrow"></div>
    <div class="flow-card">${icon("file-check-2",20)}<strong>Requirement change</strong><small>Identity disclosure revised</small></div><div class="flow-arrow"></div>
    <div class="flow-card">${icon("blocks",20)}<strong>Application impact</strong><small>4 systems potentially affected</small></div><div class="flow-arrow"></div>
    <div class="flow-card">${icon("route",20)}<strong>Plan reopening</strong><small>Suggested next actions</small></div>
  </div>
  <section class="panel impact-table">
    <div class="impact-row header"><span>Application</span><span>Changed requirement</span><span>Why it needs review</span><span>Status</span><span class="review-col"></span></div>
    ${demoData.applications.map((a,i)=>`<div class="impact-row"><div class="impact-app"><div class="app-icon">${icon(["layout-panel-top","calculator","database","badge-dollar-sign"][i],17)}</div>${a.name}</div><strong style="font-size:12px">${a.requirement}</strong><p>${a.impact}</p><span class="status-pill ${a.status}">${a.status==="review"?"Needs Review":a.status[0].toUpperCase()+a.status.slice(1)}</span><button class="secondary-btn review-btn" data-app="${a.name}" style="height:36px;padding:0 10px" title="Review"><span>Review</span></button></div>`).join("")}
  </section>`;
}

function plansPage() {
  return `<div class="page-heading"><div><h1>Possible plans</h1><p>Suggested next steps — approval does not imply verification.</p></div></div>
  <div class="plans-grid">
    <section class="panel"><div class="panel-header"><h3>Suggested actions</h3><small>Ranked by apparent relevance</small></div><div class="plan-list">
      ${[
        ["Review affected notice language","Compare the application disclosure with the latest source text and identify exact wording differences.","High"],
        ["Run a controlled eligibility review","Add a review case for sample records; do not apply production rule changes automatically.","Medium"],
        ["Confirm retention requirements","Investigate the authoritative revised retention schedule before updating archive settings.","Medium"]
      ].map((p,i)=>`<div class="plan-card" data-plan="${i}"><div class="plan-number">${i+1}</div><div><h3>${p[0]}</h3><p>${p[1]}</p><span class="confidence">${icon("gauge",12)} ${p[2]} confidence</span></div><button class="secondary-btn approve-plan" data-plan="${i}" style="height:36px;padding:0 10px">${icon("check",14)}Approve</button></div>`).join("")}
    </div></section>
    <aside class="panel uncertain-panel"><h3>Investigate alternatives</h3>
      <div class="uncertain-item"><strong>Latest source publication</strong><p>Confirm whether a newer notice or correction is available.</p><span class="low-confidence">${icon("circle-help",12)} Low confidence · not confirmed</span></div>
      <div class="uncertain-item"><strong>Exception handling guidance</strong><p>Look for an alternative interpretation covering identity exceptions.</p><span class="low-confidence">${icon("circle-help",12)} Uncertain · external check needed</span></div>
      <div class="uncertain-item"><strong>Retention implementation detail</strong><p>The sample source is not sufficient to confirm system cutoffs.</p><span class="low-confidence">${icon("circle-help",12)} Unknown · review required</span></div>
    </aside>
  </div>`;
}

function timelinePage() {
  const items = [
    ["file-up","Document uploaded","Academic_Aid_Policy_v4.pdf was added to the document workspace.","Dec 23, 2026 · 09:12"],
    ["git-compare-arrows","Source change detected","A fictional comparison identified 7 sentence-level differences.","Dec 23, 2026 · 09:14"],
    ["file-check-2","Requirement modified","Identity verification disclosure was marked for review.","Dec 23, 2026 · 09:18"],
    ["blocks","Applications affected","Enrollment Portal and three additional applications were linked.","Dec 23, 2026 · 09:21"],
    ["user-check","User reviewed changes","Alex Morgan opened and reviewed the change summary.","Dec 23, 2026 · 09:26"],
    ["circle-check-big","Action approved","A suggested notice-language review was approved for follow-up.","Dec 23, 2026 · 09:31"],
  ];
  return `<div class="page-heading"><div><h1>Activity timeline</h1><p>Trace the complete monitoring and review workflow.</p></div></div><div class="timeline">${items.map((a,i)=>`<div class="timeline-item"><div class="timeline-icon">${icon(a[0],20)}</div><div class="timeline-card"><strong>${a[1]}</strong><p>${a[2]}</p><time>${a[3]}</time></div></div>`).join("")}</div>`;
}

function settingsPage() {
  return `<div class="page-heading"><div><h1>Settings</h1><p>Configure workspace preferences and monitoring options.</p></div></div><div class="settings-grid">
    <section class="panel settings-panel"><div class="panel-header" style="margin:-18px -18px 4px;padding:0 18px"><h3>Notifications</h3></div>
      ${["Email notifications","Deadline reminders","Source change alerts"].map((n,i)=>`<div class="setting-row"><div><strong>${n}</strong><small>${["Send workspace updates by email","Notify before known review deadlines","Alert when a new source difference is detected"][i]}</small></div><button class="toggle ${i<2?'on':''}" aria-label="${n}"><span></span></button></div>`).join("")}
    </section>
    <section class="panel settings-panel"><div class="panel-header" style="margin:-18px -18px 4px;padding:0 18px"><h3>Workspace</h3></div>
      ${["Daily source scan","Sample data mode","Require review approval"].map((n,i)=>`<div class="setting-row"><div><strong>${n}</strong><small>${["Automatically check monitored sources","Use fictional data for this demonstration","Require explicit approval before plan actions"][i]}</small></div><button class="toggle ${i!==1?'on':'on'}" aria-label="${n}"><span></span></button></div>`).join("")}
    </section>
  </div>`;
}

function initThreeScenes() {
  if (!window.THREE) return;
  document.querySelectorAll(".three-scene").forEach(host=>{
    if(host._threeCleanup)host._threeCleanup();
  });
  document.querySelectorAll(".three-scene canvas").forEach(canvas=>canvas.remove());
  document.querySelectorAll(".cinematic-canvas").forEach(canvas=>{
    if(canvas._cinematicCleanup)canvas._cinematicCleanup();
  });

  document.querySelectorAll("[data-three]").forEach(host=>{
    if (host.clientWidth < 40 || host.clientHeight < 40) return;
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(42, host.clientWidth / host.clientHeight, .1, 100);
    camera.position.set(0, 1.1, 8.2);

    let renderer;
    try {
      renderer = new THREE.WebGLRenderer({ alpha:true, antialias:true, powerPreference:"high-performance" });
    } catch (_) {
      host.classList.add("webgl-fallback");
      return;
    }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.7));
    renderer.setSize(host.clientWidth, host.clientHeight);
    renderer.setClearColor(0x050b18, 0);
    host.appendChild(renderer.domElement);

    scene.add(new THREE.AmbientLight(0x668cff, .8));
    const luxuryScene = host.classList.contains("hero-3d") || host.dataset.three === "login";
    const key = new THREE.PointLight(luxuryScene ? 0xfff1d2 : 0x00f0ff, luxuryScene ? 18 : 22, 18);
    key.position.set(4, 4, 5); scene.add(key);
    const violet = new THREE.PointLight(luxuryScene ? 0xb69a70 : 0x8b5cf6, 15, 16);
    violet.position.set(-5, -2, 3); scene.add(violet);

    const group = new THREE.Group();
    scene.add(group);

    const panelGeometry = new THREE.BoxGeometry(2.8, 3.5, .09);
    const panelMaterial = new THREE.MeshPhysicalMaterial({
      color:luxuryScene ? 0x463b32 : 0x0d58b8,transparent:true,opacity:luxuryScene ? .28 : .36,
      roughness:.22,metalness:.55,emissive:luxuryScene ? 0xb69a70 : 0x0066ff,emissiveIntensity:.12,
      side:THREE.DoubleSide
    });
    const centerPanel = new THREE.Mesh(panelGeometry,panelMaterial);
    centerPanel.position.set(0,.15,0);
    group.add(centerPanel);

    const edgeGeometry = new THREE.EdgesGeometry(panelGeometry);
    const edgeMaterial = new THREE.LineBasicMaterial({color:luxuryScene ? 0xb69a70 : 0x00f0ff,transparent:true,opacity:.82});
    const centerEdges = new THREE.LineSegments(edgeGeometry,edgeMaterial);
    centerEdges.position.copy(centerPanel.position);
    group.add(centerEdges);

    const nodeList = [];
    if (host.dataset.three === "network") {
      const nodePositions = [[-3.6,.8,0],[3.5,1.4,0],[2.8,-1.6,.3],[-2.8,-1.7,.2],[0,-2.4,.5]];
      const colors = [0x00f0ff,0x00e676,0xffb020,0xff4560,0x8b5cf6];
      nodePositions.forEach((position,i)=>{
        const nodeGeo = i===4 ? new THREE.IcosahedronGeometry(.48,1) : new THREE.OctahedronGeometry(.38,0);
        const nodeMat = new THREE.MeshStandardMaterial({
          color:colors[i],emissive:colors[i],emissiveIntensity:.72,
          metalness:.5,roughness:.25,transparent:true,opacity:.9
        });
        const node = new THREE.Mesh(nodeGeo,nodeMat);
        node.position.set(...position);
        node.userData.baseY=position[1];
        group.add(node);nodeList.push(node);
      });
      nodeList.forEach((node,i)=>{
        if(i===nodeList.length-1)return;
        const next=nodeList[(i+1)%nodeList.length];
        const geometry=new THREE.BufferGeometry().setFromPoints([node.position,next.position]);
        const line=new THREE.Line(geometry,new THREE.LineBasicMaterial({color:i%2?0x8b5cf6:0x00f0ff,transparent:true,opacity:.42}));
        group.add(line);
      });
    } else {
      [[-3.7,1.5,-1],[3.6,1.2,-.8],[-3.2,-1.5,-.5],[3.2,-1.7,-.4]].forEach((position,i)=>{
        const mini = new THREE.Mesh(
          new THREE.BoxGeometry(1.25,1.65,.06),
          new THREE.MeshPhysicalMaterial({color:i%2?0x8b5cf6:0x0066ff,transparent:true,opacity:.22,emissive:i%2?0x8b5cf6:0x00a3ff,emissiveIntensity:.28})
        );
        mini.position.set(...position);mini.rotation.z=i%2?.08:-.08;group.add(mini);nodeList.push(mini);
      });
    }

    const ringGroup=new THREE.Group();
    [3.9,4.8,5.7].forEach((radius,i)=>{
      const points=[];
      for(let n=0;n<=128;n++){
        const angle=n/128*Math.PI*2;
        points.push(new THREE.Vector3(Math.cos(angle)*radius,Math.sin(angle)*radius*.38,i===1?.45:-.25));
      }
      const ring=new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(points),
        new THREE.LineBasicMaterial({color:i===1?0x8b5cf6:0x00a3ff,transparent:true,opacity:i===0?.38:.22})
      );
      ring.rotation.x=i===2?.18:-.12;
      ringGroup.add(ring);
    });
    group.add(ringGroup);

    const particleCount=host.dataset.three==="network"?140:90;
    const positions=new Float32Array(particleCount*3);
    for(let i=0;i<particleCount;i++){
      positions[i*3]=(Math.random()-0.5)*11;
      positions[i*3+1]=(Math.random()-0.5)*6;
      positions[i*3+2]=(Math.random()-0.5)*5;
    }
    const particleGeometry=new THREE.BufferGeometry();
    particleGeometry.setAttribute("position",new THREE.BufferAttribute(positions,3));
    const particles=new THREE.Points(particleGeometry,new THREE.PointsMaterial({color:luxuryScene ? 0xb69a70 : 0x00f0ff,size:.025,transparent:true,opacity:.72}));
    scene.add(particles);

    const pointer={x:0,y:0};
    host.addEventListener("pointermove",(event)=>{
      const rect=host.getBoundingClientRect();
      pointer.x=((event.clientX-rect.left)/rect.width-.5)*2;
      pointer.y=((event.clientY-rect.top)/rect.height-.5)*2;
    });

    const clock=new THREE.Clock();
    let frameId;
    const animate=()=>{
      const elapsed=clock.getElapsedTime();
      group.rotation.y+=(pointer.x*.16-group.rotation.y)*.025;
      group.rotation.x+=(-pointer.y*.08-group.rotation.x)*.025;
      ringGroup.rotation.z=elapsed*.055;
      particles.rotation.y=elapsed*.018;
      nodeList.forEach((node,i)=>{
        node.position.y=node.userData.baseY!==undefined?node.userData.baseY+Math.sin(elapsed*.9+i)*.08:node.position.y;
        node.rotation.y=elapsed*(.25+i*.03);
      });
      if(host.dataset.three==="login"){ centerPanel.rotation.z=Math.sin(elapsed*.28)*.025; }
      renderer.render(scene,camera);
      frameId=requestAnimationFrame(animate);
    };
    animate();
    host._threeCleanup=()=>{
      cancelAnimationFrame(frameId);
      renderer.dispose();
    };
    host.addEventListener("webglcontextlost",()=>{cancelAnimationFrame(frameId);},{once:true});

    const resize=()=>{camera.aspect=host.clientWidth/host.clientHeight;camera.updateProjectionMatrix();renderer.setSize(host.clientWidth,host.clientHeight);};
    if(window.ResizeObserver) new ResizeObserver(resize).observe(host);
  });
}

function render() {
  const app = $("#app");
  if (isLanding) app.innerHTML = landingPage();
  else if (!isLoggedIn) app.innerHTML = loginPage();
  else {
    const pages = {dashboard:realDashboard,upload:uploadPage,changes:realChangesPage,impact:realImpact,plans:realPlans,timeline:realTimeline,settings:realSettings,guide:guidePage};
    app.innerHTML = shell(pages[currentPage]());
  }
  if (window.lucide) lucide.createIcons();
  bindEvents();
  initThreeScenes();
  initCinematicLogin();
  initAnimatedCounters();
}

function realDashboard() {
 if (PUBLIC_DEMO) return `<div class="page-heading"><div><h1>Demo dashboard</h1><p>Start with “Simulate notice change”, then review a requirement to see both applications update.</p></div></div><section class="panel notice-review"><table class="notice-table dashboard-table"><thead><tr><th>Application</th><th>Needs review</th><th>Deadline</th><th>Next action</th></tr></thead><tbody>${workspace.applications.map(a=>{const summary=applicationSummary(workspace.requirements.filter(r=>r.application_id===a.id));return `<tr><td>${escapeHtml(a.name)}<small class="change-meta">Fictional application</small></td><td>${summary.needingReview.length}</td><td>${escapeHtml(a.deadline)}</td><td>${escapeHtml(requirementNextAction(summary.status))}<br><button class="secondary-btn" data-go="impact">Review</button> ${PUBLIC_DEMO ? "" : `<button class="secondary-btn hide-plan" data-app="${a.id}" data-requirement="${r.requirement_id}">Remove plan</button>`}</td></tr>`;}).join('')}</tbody></table></section>`;

 return `<div class="page-heading"><div><h1>Dashboard</h1><p>Your applications and next steps.</p></div></div>
 <section class="panel notice-review"><div class="notice-table-scroll"><table class="notice-table dashboard-table"><caption class="sr-only">Application overview</caption><thead><tr><th scope="col">Application</th><th scope="col">Needs review</th><th scope="col">Deadline</th><th scope="col">What to do next</th></tr></thead><tbody>${workspace.applications.map(a=>{
 const summary=applicationSummary(workspace.requirements.filter(r=>r.application_id===a.id));
 const next=summary.total ? requirementNextAction(summary.status) : 'Add a notice and review its requirements.';
 return `<tr><td><strong>${escapeHtml(a.name)}</strong><small class="change-meta">${escapeHtml(a.organization)}</small><details><summary>Edit application</summary><form class="edit-application dashboard-form" data-id="${a.id}"><label>Name <input name="name" value="${escapeHtml(a.name)}" required></label><label>Organization <input name="organization" value="${escapeHtml(a.organization)}" required></label><label>Deadline <input name="deadline" type="date" value="${escapeHtml(a.deadline)}" required></label><label>Timezone <input name="timezone" value="${escapeHtml(a.timezone)}" required></label><button class="secondary-btn">Save changes</button><p role="alert"></p></form></details></td><td><strong>${summary.needingReview.length}</strong><small class="change-meta">of ${summary.total} requirements</small>${summary.needingReview.length ? `<details><summary>View requirements</summary><ul>${summary.needingReview.map(r=>`<li>${escapeHtml(r.description)}</li>`).join('')}</ul></details>` : ''}${summary.status==='unavailable' || summary.status==='unknown' || summary.status==='rejected' ? `<small class="change-meta">${escapeHtml(summary.status)} requirements also need attention</small>` : ''}</td><td>${escapeHtml(a.deadline)}<small class="change-meta">${escapeHtml(a.timezone)}</small></td><td>${escapeHtml(next)}<br><button class="secondary-btn" data-go="${summary.total?'impact':'upload'}">${summary.total?'Review requirements':'Add notice'}</button></td></tr>`;
 }).join('') || '<tr><td colspan="4">No applications yet. Add your first application below.</td></tr>'}</tbody></table></div></section>
 <details class="notice-alternative"><summary>Add application</summary><form id="application-form" class="dashboard-form"><label>Name <input name="name" required></label><label>Organization <input name="organization" required></label><label>Deadline <input name="deadline" type="date" required></label><label>Timezone <input name="timezone" value="UTC" required></label><button class="secondary-btn">Add application</button><p role="alert" id="application-error"></p></form></details>`;
}
function impactControls(r) {
 if (PUBLIC_DEMO) return `<p>${escapeHtml(r.evidence_sentence)}</p><label>Review status <select class="review-status" data-id="${r.id}" data-app="${r.application_id}"><option value="">Choose status</option><option value="confirmed">Confirmed</option><option value="rejected">Rejected</option><option value="unknown">Unknown</option></select></label><small>Updates both fictional applications.</small><button class="secondary-btn save-review" data-id="${r.id}" data-app="${r.application_id}">Save demo review</button>`;

 return `<p>${escapeHtml(r.evidence_sentence || '')}</p><p>${escapeHtml(r.evidence_context || '')}</p><label>Status <select class="review-status" data-id="${r.id}" data-app="${r.application_id}" aria-label="Review status for ${escapeHtml(r.application_name)}"><option value="">Choose status</option><option value="unknown">Unknown</option><option value="confirmed">Confirmed</option><option value="rejected">Rejected</option></select><small class="change-meta">This requirement is shared by ${workspace.requirements.filter(item=>item.id===r.id).length} application(s). Your review updates all of them.</small></label><button class="secondary-btn save-review" data-id="${r.id}" data-app="${r.application_id}">Save review</button><form class="edit-requirement" data-id="${r.id}"><label>Description <input name="description" value="${escapeHtml(r.description)}" required></label><button>Save description</button><p role="alert"></p></form><form class="edit-assumptions" data-id="${r.id}" data-app="${r.application_id}"><label>Preparation days <input name="prep" type="number" min="0" value="${r.fallback_prep_days ?? ''}"></label><label>Application days <input name="days" type="number" min="0" value="${r.application_days ?? ''}"></label><button>Save timing</button><p role="alert"></p></form><form class="link-application" data-id="${r.id}"><label>Link application <select name="application" required><option value="">Choose</option>${workspace.applications.filter(a=>!workspace.requirements.some(existing=>existing.id===r.id && existing.application_id===a.id)).map(a=>`<option value="${a.id}">${escapeHtml(a.name)}</option>`).join('')}</select></label><button>Link</button></form>`;
}
function requirementNextAction(status) {
 return status==='needs_review' ? 'Compare the changed source text and review this requirement.' : status==='unavailable' ? 'Restore access to the official notice or obtain a current copy.' : status==='unknown' ? 'Ask the organization for clarification before relying on this condition.' : status==='rejected' ? 'Confirm an acceptable alternative with the organization.' : 'Continue preparing; recheck the notice before applying.';
}
function realImpact() {
 return `<div class="page-heading"><div><h1>Application impact</h1><p>See what needs attention and review the source before deciding.</p></div></div><section class="panel notice-review"><div class="notice-table-scroll"><table class="notice-table impact-simple-table"><thead><tr><th>Application</th><th>Requirement</th><th>Status / change</th><th>Next action</th><th>Review</th></tr></thead><tbody>${workspace.requirements.map(r=>{
 const change=workspace.changes.find(c=>c.evidence_id===r.evidence_id);
 return `<tr><td>${escapeHtml(r.application_name)}</td><td>${escapeHtml(r.description)}</td><td><span class="change-status ${r.status}">${escapeHtml(r.status.replaceAll('_',' '))}</span>${change && change.status!=='current' ? `<details><summary>${r.reviewed_by_user ? "Last detected change (reviewed)" : "Source change"}</summary><p>Old: ${escapeHtml(change.old_text)}</p><p>New: ${escapeHtml(change.new_text || (change.status==='unavailable'?'Source unavailable':'Supporting text not found'))}</p></details>` : ''}</td><td>${escapeHtml(requirementNextAction(r.status))}</td><td><details><summary>Review / edit</summary>${impactControls(r)}</details></td></tr>`;
 }).join('') || '<tr><td colspan="5">No requirements yet. Add a notice first.</td></tr>'}</tbody></table></div></section>`;
}
function realPlans() {
 return `<div class="page-heading"><div><h1>Possible plans</h1><p>Next steps based on the current requirement status. Removing a plan hides it for that application; the requirement remains tracked.</p></div></div><section class="panel notice-review"><div class="notice-table-scroll"><table class="notice-table plans-simple-table"><thead><tr><th>Application</th><th>Requirement / status</th><th>What to do next</th><th>Clarification by</th><th>Other options</th></tr></thead><tbody>${workspace.plans.flatMap(a=>a.requirements.map(r=>`<tr><td>${escapeHtml(a.name)}</td><td>${escapeHtml(r.requirement)}<small class="change-meta">${escapeHtml(r.status.replaceAll('_',' '))}</small></td><td>${escapeHtml(requirementNextAction(r.status))}<details><summary>Clarification draft</summary><p>${escapeHtml(r.question_draft)}</p><small>Draft only; not sent.</small></details></td><td>${escapeHtml(r.timing.date || (r.timing.status==='uncertain'?'Add preparation times in Application Impact':'No useful window remains'))}<small class="change-meta">Calendar-day estimate</small></td><td><details><summary>Conditional options</summary>${r.options.map(o=>`<p><strong>${escapeHtml(o.condition)}${o.active?' (current)':''}</strong>: ${escapeHtml(o.action)}</p>`).join('')}</details><button class="secondary-btn" data-go="impact">Review</button> ${PUBLIC_DEMO ? "" : `<button class="secondary-btn hide-plan" data-app="${a.id}" data-requirement="${r.requirement_id}">Remove plan</button>`}</td></tr>`)).join('') || '<tr><td colspan="5">No plans yet. Add and review requirements first.</td></tr>'}</tbody></table></div>${PUBLIC_DEMO ? "" : `<details><summary>Restore removed plans</summary>${workspace.applications.map(a=>`<p>${escapeHtml(a.name)} <button class="secondary-btn restore-plans" data-app="${a.id}">Restore plans</button></p>`).join("")}</details>`}</section>`;
}
function guidePage() { if (PUBLIC_DEMO) return `<div class="page-heading"><div><h1>Guide</h1><p>Try the fictional workflow.</p></div></div><section class="panel notice-review"><ol><li>Open Document Upload to see the original and updated fictional notices.</li><li>Select Simulate notice change to compare them.</li><li>Open Source Changes and Application Impact to see how one change affects two applications.</li><li>Review the shared requirement and see Possible Plans update.</li><li>Download the local app to upload your own original and updated notices and remove plans.</li></ol><p>The public demo uses fictional data and does not accept your documents.</p></section>`; return `<div class="page-heading"><div><h1>Guide</h1><p>From an original notice to an updated plan.</p></div></div><section class="panel notice-review"><ol><li><strong>Create applications.</strong> Add each opportunity and deadline on the Dashboard.</li><li><strong>Add the original notice.</strong> In Document Upload, upload the original PDF or image, or provide its official link. The app extracts candidate requirements.</li><li><strong>Review evidence.</strong> Check the source, correct the description, choose an application, and save only verified requirements. Link the same requirement to other applications in Application Impact.</li><li><strong>Check the updated notice.</strong> Upload the newer version under Step 2, or check a linked notice. Saved original evidence is the comparison baseline.</li><li><strong>See the impact.</strong> Source Changes shows old and new text; Application Impact lists each affected application. A missing sentence does not prove rejection.</li><li><strong>Review and plan.</strong> Choose Confirmed, Rejected, or Unknown after checking the official source. Possible Plans shows conditional next steps. Remove plan hides one application’s plan and can be undone with Restore.</li></ol><p>Linked sources are checked only while the local backend runs. AI and OCR can miss or misread text; verify the original.</p></section>`; }
function realTimeline() { return `<div class="page-heading"><div><h1>Activity timeline</h1><p>Saved comparison results.</p></div></div><section class="panel" style="padding:24px">${workspace.changes.map(c=>`<p style="margin-bottom:14px">${escapeHtml(c.detected_at)} · ${escapeHtml(c.status)} · ${escapeHtml(c.old_text)} <button class="secondary-btn view-change" data-id="${c.id}">View</button></p>`).join('') || '<p>No comparisons yet.</p>'}</section>`; }
function realSettings() {
 if (PUBLIC_DEMO) return `<div class="page-heading"><div><h1>Your data stays on your computer</h1><p>The public demo has no AI credential or document upload form.</p></div></div><section class="panel notice-review"><p>Download and extract the local app, open Start SourceWatch.cmd, then configure your model and API endpoint in its Settings.</p><a href="/downloads/sourcewatch-local.zip" download>Download local app ↗</a></section>`;

 const settings=workspace.settings || {provider:'ollama',endpoint:'http://127.0.0.1:11434',model:''};
 return `<div class="page-heading"><div><h1>Settings</h1><p>Your AI connection and data stay configured on this computer.</p></div></div><section class="panel notice-review"><h3>AI connection</h3><form id="ai-settings-form" class="dashboard-form"><label>API format <select name="provider"><option value="ollama" ${settings.provider==='ollama'?'selected':''}>Ollama</option><option value="openai" ${settings.provider==='openai'?'selected':''}>OpenAI-compatible</option></select></label><label>API base URL <input name="endpoint" type="url" value="${escapeHtml(settings.endpoint)}" required placeholder="http://127.0.0.1:11434"></label><small>For an OpenAI-compatible service, include its base path, such as https://your-server.example/v1.</small><label>AI model name <input name="model" value="${escapeHtml(settings.model)}" placeholder="qwen2.5:7b"></label><small>Leave blank with Ollama to use its first installed model.</small><label>API key (optional) <input name="api_key" type="password" autocomplete="new-password" placeholder="${settings.has_api_key?'Saved key; leave blank to keep':'Only if your endpoint requires a key'}"></label><label><input name="clear_key" type="checkbox"> Remove saved key</label><label><input name="remote_confirmed" type="checkbox"> I allow notice text to be sent to this endpoint if it is outside this computer.</label><div><button class="secondary-btn">Save connection</button> <button class="secondary-btn" id="test-ai-connection" type="button">Test saved connection</button></div><p id="ai-settings-result" role="status"></p></form></section><section class="panel notice-review"><h3>Local storage</h3><p>Application data and reviewed evidence: backend/domino.db</p><p>Uploaded original files: backend/documents/</p><p>AI preferences and optional API key: backend/local-settings.json (not encrypted).</p><p>Linked notices keep their URL and reviewed quotes. The full linked document is fetched temporarily, not saved.</p><small>Stop the app before copying these folders for a backup. Downloads never include your local records, files, or credentials.</small></section>`;
}

function initCinematicLogin() {
  const canvas = $("#cinematic-login");
  if (!canvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;
  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    canvas.width = canvas.clientWidth * dpr;
    canvas.height = canvas.clientHeight * dpr;
    ctx.setTransform(dpr,0,0,dpr,0,0);
  };
  resize();
  window.addEventListener("resize", resize);
  const particles = Array.from({length:55},()=>({
    x:Math.random()*canvas.clientWidth,
    y:Math.random()*canvas.clientHeight,
    r:.4+Math.random()*1.4,
    vx:(Math.random()-.5)*.12,
    vy:.08+Math.random()*.22
  }));
  let frameId;
  const draw = () => {
    ctx.clearRect(0,0,canvas.clientWidth,canvas.clientHeight);
    const gradient = ctx.createRadialGradient(canvas.clientWidth*.68,canvas.clientHeight*.48,0,canvas.clientWidth*.68,canvas.clientHeight*.48,canvas.clientWidth*.48);
    gradient.addColorStop(0,"rgba(0,163,255,.09)");
    gradient.addColorStop(.55,"rgba(139,92,246,.025)");
    gradient.addColorStop(1,"rgba(5,11,24,0)");
    ctx.fillStyle=gradient;
    ctx.fillRect(0,0,canvas.clientWidth,canvas.clientHeight);
    particles.forEach((p,i)=>{
      p.x+=p.vx;p.y+=p.vy;
      if(p.y>canvas.clientHeight+4){p.y=-4;p.x=Math.random()*canvas.clientWidth;}
      if(p.x<0)p.x=canvas.clientWidth;if(p.x>canvas.clientWidth)p.x=0;
      ctx.beginPath();ctx.arc(p.x,p.y,p.r,0,Math.PI*2);
      ctx.fillStyle=i%6===0?"rgba(139,92,246,.7)":"rgba(0,240,255,.68)";
      ctx.fill();
    });
    frameId=requestAnimationFrame(draw);
  };
  draw();
  canvas._cinematicCleanup=()=>{
    cancelAnimationFrame(frameId);
    window.removeEventListener("resize",resize);
  };
}

function initAnimatedCounters() {
  if (!window.gsap || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  document.querySelectorAll(".stat-copy strong").forEach(el=>{
    const target=Number(el.textContent);
    if(!Number.isFinite(target))return;
    const proxy={value:0};
    gsap.to(proxy,{
      value:target,duration:1.1,ease:"power3.out",
      onUpdate:()=>el.textContent=Math.round(proxy.value)
    });
  });
}

function toast(message) {
  const old = $(".toast"); if (old) old.remove();
  const el = document.createElement("div"); el.className="toast"; el.innerHTML=`${icon("circle-check",18)}${message}`;
  document.body.appendChild(el); if (window.lucide) lucide.createIcons();
  setTimeout(()=>el.remove(),2600);
}

function bindEvents() {
 $('#demo-change')?.addEventListener('click',async()=>{await api('/demo/change',{method:'POST'});comparison=null;changeSource='';currentPage='changes';await refreshWorkspace();});
 $('#demo-reset')?.addEventListener('click',async()=>{await api('/demo/reset',{method:'POST'});comparison=null;changeSource='';currentPage='dashboard';await refreshWorkspace();});
  ["enter-dashboard","explore-dashboard","final-enter"].forEach(id=>{
    $(`#${id}`)?.addEventListener("click",()=>{isLanding=false;isLoggedIn=false;render();});
  });
  document.querySelectorAll("[data-discover]").forEach(btn=>btn.addEventListener("click",()=>{
    document.querySelector(`#${btn.dataset.discover}`)?.scrollIntoView({behavior:"smooth"});
  }));
  document.querySelectorAll(".architecture-stage").forEach(stage=>stage.addEventListener("click",()=>{
    document.querySelectorAll(".architecture-stage").forEach(s=>s.classList.remove("active"));
    stage.classList.add("active");
  }));
  $("#login-form")?.addEventListener("submit",(e)=>{e.preventDefault();isLoggedIn=true;render();toast("Welcome to Domino SourceWatch");});
  $("#password-toggle")?.addEventListener("click",()=>{const p=$("#password");p.type=p.type==="password"?"text":"password";$("#password-toggle").innerHTML=icon(p.type==="password"?"eye":"eye-off");lucide.createIcons();});
  $("#forgot-link")?.addEventListener("click",(e)=>{e.preventDefault();toast("Password reset demo request created");});
  $("#logout")?.addEventListener("click",()=>{isLoggedIn=false;render();});
  $("#mobile-menu")?.addEventListener("click",()=>$("#sidebar").classList.toggle("open"));
  document.querySelectorAll(".nav-item[data-page]").forEach(btn=>btn.addEventListener("click",()=>{currentPage=btn.dataset.page;refreshWorkspace();}));
  document.querySelectorAll("[data-go]").forEach(btn=>btn.addEventListener("click",()=>{currentPage=btn.dataset.go;render();}));
  $("#refresh-btn")?.addEventListener("click",()=>toast("Source check started"));
  $('#ai-settings-form')?.addEventListener('submit', async event=>{
    event.preventDefault();const form=event.currentTarget;
    try { const saved=await api('/settings',updateOptions({provider:form.elements.provider.value,endpoint:form.elements.endpoint.value,model:form.elements.model.value,api_key:form.elements.api_key.value,clear_key:form.elements.clear_key.checked,remote_confirmed:form.elements.remote_confirmed.checked})); workspace.settings=saved; form.elements.api_key.value=''; $('#ai-settings-result').textContent='Connection saved on this computer.'; }
    catch(error) { $('#ai-settings-result').textContent=error.message; }
  });
  $('#test-ai-connection')?.addEventListener('click', async event=>{
    const button=event.currentTarget;button.disabled=true;$('#ai-settings-result').textContent='Testing saved connection…';
    try {const result=await api('/settings/test',{method:'POST'});$('#ai-settings-result').textContent=`Connected. Model: ${result.model}`;} catch(error) {$('#ai-settings-result').textContent=error.message;} finally {button.disabled=false;}
  });
  document.querySelectorAll('.hide-plan').forEach(button=>button.addEventListener('click',async()=>{try {await api(`/applications/${button.dataset.app}/plans/${button.dataset.requirement}`,{method:'DELETE'});await refreshWorkspace();} catch(error){toast(escapeHtml(error.message));}}));
  document.querySelectorAll('.restore-plans').forEach(button=>button.addEventListener('click',async()=>{try {await api(`/applications/${button.dataset.app}/plans/restore`,{method:'POST'});await refreshWorkspace();} catch(error){toast(escapeHtml(error.message));}}));
  $("#application-form")?.addEventListener("submit", async event => {
    event.preventDefault(); const form = event.currentTarget;
    try { await api('/applications', jsonOptions(Object.fromEntries(new FormData(form)))); await refreshWorkspace(); }
    catch (error) { $("#application-error").textContent = error.message; }
  });
  document.querySelectorAll('.save-review').forEach(button => button.addEventListener('click', async () => {
    const status = document.querySelector(`.review-status[data-id="${button.dataset.id}"][data-app="${button.dataset.app}"]`).value;
    if (!status) { toast('Choose a status first'); return; }
    try { await api(`/requirements/${button.dataset.id}`, {method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({status, reviewed_by_user:true})}); await refreshWorkspace(); }
    catch (error) { toast(error.message); }
  }));
  document.querySelectorAll('.edit-application').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault(); try { await api(`/applications/${form.dataset.id}`, updateOptions(Object.fromEntries(new FormData(form)))); await refreshWorkspace(); } catch (error) { form.querySelector('[role=alert]').textContent=error.message; }
  }));
  document.querySelectorAll('.edit-requirement').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault(); try { await api(`/requirements/${form.dataset.id}`, updateOptions({description:form.elements.description.value})); await refreshWorkspace(); } catch (error) { form.querySelector('[role=alert]').textContent=error.message; }
  }));
  document.querySelectorAll('.edit-assumptions').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault(); const value = element => element.value === '' ? null : Number(element.value);
    try { await api(`/requirements/${form.dataset.id}/applications/${form.dataset.app}`, updateOptions({application_id:Number(form.dataset.app), fallback_prep_days:value(form.elements.prep), application_days:value(form.elements.days)})); await refreshWorkspace(); } catch (error) { form.querySelector('[role=alert]').textContent=error.message; }
  }));
  $('#change-source')?.addEventListener('change', event=>{changeSource=event.target.value;comparison=null;render();});
  $('#reload-changes')?.addEventListener('click', ()=>refreshWorkspace());
  $('#check-selected-source')?.addEventListener('click', async event=>{
    const button=event.currentTarget; button.disabled=true; $('#source-check-message').textContent='Checking the webpage and embedded images…';
    try { await api(`/sources/${changeSource}/check-link`,{method:'POST'}); comparison=null; await refreshWorkspace(); }
    catch(error) { $('#source-check-message').textContent=error.message; button.disabled=false; }
  });
  document.querySelectorAll('.view-change').forEach(button => button.addEventListener('click', () => {
    comparison = workspace.changes.find(change => change.id === Number(button.dataset.id)); changeSource=String(comparison.source_id); currentPage='changes'; render();
  }));
  document.querySelectorAll('.link-application').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault();
    try { await api(`/requirements/${form.dataset.id}/applications`, jsonOptions({application_id:Number(form.elements.application.value)})); await refreshWorkspace(); }
    catch (error) { toast(escapeHtml(error.message)); }
  }));
  $("#find-notice-form")?.addEventListener('submit', async event => {
    event.preventDefault(); const form=event.currentTarget, button=form.querySelector('button'); button.disabled=true; $('#discovery-error').textContent='Searching and checking candidate titles with local AI...';
    try { discoveredSources=await api(`/applications/${form.elements.application.value}/discover-sources`); render(); }
    catch(error) { $('#discovery-error').textContent=error.message; button.disabled=false; }
  });
  document.querySelectorAll('.choose-source').forEach(button => button.addEventListener('click', () => {
    const link=discoveredSources.results[Number(button.dataset.index)].url; const input=$('#linked-source-form input[name="url"]'); input.value=link; input.focus(); input.scrollIntoView({behavior:'smooth',block:'center'});
  }));
  $('#show-other-text')?.addEventListener('change', event => document.querySelectorAll('.other-candidate').forEach(card => card.style.setProperty('display', event.target.checked ? 'table-row' : 'none', 'important')));
  $("#linked-source-form")?.addEventListener('submit', async event => {
    event.preventDefault(); const form=event.currentTarget, button=form.querySelector('button'); button.disabled=true; $('#linked-error').textContent='Fetching notice and analyzing locally; this may take a few minutes.';
    try { selectedNoticeApplication=form.elements.application.value; const source=await api('/linked-sources',jsonOptions({url:form.elements.url.value,confirmed_official:form.elements.official.checked})); const result=await api(`/sources/${source.id}/ai-candidates`); extractedNotice={id:source.id,filename:source.filename,candidates:result.candidates,model:result.model,images:source.images || []}; render(); $(".notice-review")?.scrollIntoView({behavior:"smooth",block:"start"}); }
    catch(error) { $('#linked-error').textContent=error.message; button.disabled=false; }
  });
  document.querySelectorAll('.check-source').forEach(button=>button.addEventListener('click',async()=>{
    button.disabled=true; $('#source-table-error').textContent='Checking notice…';
    try {const results=await api(`/sources/${button.dataset.source}/check-link`,{method:'POST'});if(!results.length)throw new Error('No reviewed evidence found.');changeSource=String(button.dataset.source);comparison=null;currentPage='changes';await refreshWorkspace();}
    catch(error){$('#source-table-error').textContent=error.message;button.disabled=false;}
  }));
  $("#extract-form")?.addEventListener('submit', async event => {
    event.preventDefault(); const form=event.currentTarget, button=form.querySelector('button'); button.disabled=true; $('#extract-error').textContent='Analyzing locally; this may take a few minutes.';
    try { const body=new FormData(); body.append('file',form.elements.notice.files[0]); const source=await api('/sources',{method:'POST',body}); const result=await api(`/sources/${source.id}/ai-candidates`); extractedNotice={id:source.id,filename:source.filename,candidates:result.candidates,model:result.model,images:source.images || []}; render(); $(".notice-review")?.scrollIntoView({behavior:"smooth",block:"start"}); }
    catch(error) { $('#extract-error').textContent=error.message; button.disabled=false; }
  });
  document.querySelectorAll('.candidate-form').forEach(form => form.addEventListener('submit', async event => {
    event.preventDefault(); const candidate=extractedNotice.candidates[Number(form.dataset.index)], button=form.querySelector('button'); button.disabled=true;
    try { await api(`/sources/${extractedNotice.id}/reviewed-requirements`, jsonOptions({application_id:Number(form.elements.application.value),sentence:candidate.sentence,description:form.elements.description.value,reviewed_by_user:form.elements.reviewed.checked})); candidate.saved=true; await refreshWorkspace(); }
    catch(error) { form.querySelector('[role=alert]').textContent=error.message; button.disabled=false; }
  }));
  document.querySelectorAll('.compare-source').forEach(form=>form.addEventListener('submit',async event=>{
    event.preventDefault();const button=form.querySelector('button');button.disabled=true;
    try {const data=new FormData();data.append('file',form.elements.updated.files[0]);const results=await api(`/sources/${form.dataset.source}/compare`,{method:'POST',body:data});if(!results.length)throw new Error('No tracked evidence found.');changeSource=String(form.dataset.source);comparison=null;currentPage='changes';await refreshWorkspace();}
    catch(error){form.querySelector('[role=alert]').textContent=error.message;button.disabled=false;}
  }));
  document.querySelectorAll(".change-card").forEach(card=>card.addEventListener("click",()=>{selectedChange=Number(card.dataset.change);render();}));
  document.querySelectorAll(".review-btn").forEach(btn=>btn.addEventListener("click",()=>{toast(`Review opened for ${btn.dataset.app}`);}));
  document.querySelectorAll(".approve-plan").forEach(btn=>btn.addEventListener("click",()=>{const card=btn.closest(".plan-card");card.classList.add("approved");btn.innerHTML=`${icon("check",14)}Approved`;lucide.createIcons();toast("Plan approval recorded in demo workspace");}));
  document.querySelectorAll(".toggle").forEach(toggle=>toggle.addEventListener("click",()=>toggle.classList.toggle("on")));
  document.querySelectorAll(".domino-node").forEach(node=>node.addEventListener("click",()=>{
    document.querySelectorAll(".domino-node").forEach(n=>n.classList.remove("active"));
    node.classList.add("active");
    const index=Number(node.dataset.node);
    document.querySelectorAll(".impact-row:not(.header)").forEach((card,i)=>{
      card.style.transition=".25s";
      card.style.borderColor=i<=index?"rgba(0,240,255,.32)": "rgba(148,163,184,.07)";
      card.style.boxShadow=i<=index?"inset 3px 0 #00f0ff, 0 0 20px rgba(0,240,255,.05)": "none";
    });
    toast(["Source change selected","Requirement chain selected","Applications highlighted","Plan reopening highlighted","Review step selected"][index]);
  }));
  $("#search-toggle")?.addEventListener("click",()=>{
    $(".search-popover")?.remove();
    const pop=document.createElement("div");pop.className="search-popover";
    pop.innerHTML=`<input id="global-search" placeholder="Search applications or changes..." aria-label="Search">`;
    document.body.appendChild(pop);$("#global-search")?.focus();
  });
  $("#notification-toggle")?.addEventListener("click",()=>{
    $(".notification-popover")?.remove();
    const pop=document.createElement("div");pop.className="notification-popover";
    pop.innerHTML=`<div class="popover-item">${icon("circle-alert",16)}<div><strong>Review requested</strong><br><span>Identity disclosure needs confirmation</span></div></div><div class="popover-item">${icon("calendar",16)}<div><strong>Deadline approaching</strong><br><span>Evidence policy review in 4 days</span></div></div>`;
    document.body.appendChild(pop);
  });
  $("#export-summary")?.addEventListener("click",()=>{
    const summary="Domino SourceWatch - Fictional Change Summary\n\nSource: Academic Aid Policy v4\nChanges: 3 added, 3 removed, 1 modified\nStatus: Demonstration data - not verified";
    const blob=new Blob([summary],{type:"text/plain"});
    const url=URL.createObjectURL(blob);const a=document.createElement("a");a.href=url;a.download="domino-sourcewatch-summary.txt";a.click();URL.revokeObjectURL(url);
    toast("Summary exported");
  });
  document.querySelectorAll(".filter-btn").forEach(btn=>btn.addEventListener("click",()=>{
    document.querySelectorAll(".filter-btn").forEach(b=>b.classList.remove("active"));btn.classList.add("active");
    const filter=btn.dataset.filter;
    document.querySelectorAll(".impact-row:not(.header)").forEach(row=>{
      const pill=row.querySelector(".status-pill");
      const status=pill?.classList.contains("review")?"review":pill?.classList.contains("confirmed")?"confirmed":"unknown";
      row.style.display=filter==="all"||status===filter?"grid":"none";
    });
  }));
}

refreshWorkspace();
