import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft } from 'lucide-react';

export default function Dashboard() {
 return <main className="dashboard-existing-work">
  <header className="dashboard-bridgebar">
   <Link to="/" className="dashboard-bridge-name" aria-label="Return to Domino SourceWatch landing page">
    <span className="brand-mark" aria-hidden="true"><i/><i/><i/></span>
    <span className="brand-type">Domino<span>SourceWatch</span></span>
   </Link>
   <Link to="/" className="dashboard-back"><ArrowLeft size={15}/> Landing page</Link>
  </header>
  <iframe className="dashboard-existing-frame" src="/legacy.html" title="Existing Domino SourceWatch dashboard and workspace"/>
 </main>;
}
