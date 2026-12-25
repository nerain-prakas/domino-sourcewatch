import test from 'node:test';
import assert from 'node:assert/strict';
import { applicationSummary } from '../src/legacy/application-summary.js';
test('dashboard counts unique review requirements and prioritizes unresolved next steps', () => {
 const result=applicationSummary([{id:1,status:'confirmed'},{id:2,status:'needs_review',description:'Transcript'},{id:2,status:'needs_review',description:'Transcript'},{id:3,status:'rejected'}]);
 assert.equal(result.total,3);
 assert.equal(result.needingReview.length,1);
 assert.equal(result.status,'needs_review');
 assert.equal(applicationSummary([{id:1,status:'unavailable'}]).status,'unavailable');
 assert.equal(applicationSummary([{id:1,status:'confirmed'}]).needingReview.length,0);
 assert.equal(applicationSummary([]).total,0);
});
