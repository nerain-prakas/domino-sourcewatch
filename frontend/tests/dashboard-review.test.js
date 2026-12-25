import test from 'node:test';
import assert from 'node:assert/strict';
import { applicationSummary } from '../src/legacy/application-summary.js';

test('shared review updates both dashboard counts without changing deadlines or unrelated requirements', () => {
 const apps=[{id:1,deadline:'2035-07-20'},{id:2,deadline:'2035-07-25'}];
 const records=[{id:10,application_id:1,status:'needs_review'},{id:10,application_id:2,status:'needs_review'},{id:11,application_id:1,status:'confirmed'}];
 const summaries=()=>apps.map(a=>({...a,...applicationSummary(records.filter(r=>r.application_id===a.id))}));
 assert.deepEqual(summaries().map(a=>a.needingReview.length),[1,1]);
 for (const [status, expected] of [['confirmed','confirmed'],['rejected','rejected'],['unknown','unknown']]) {
  records.filter(r=>r.id===10).forEach(r=>r.status=status);
  assert.deepEqual(summaries().map(a=>a.needingReview.length),[0,0]);
  assert.deepEqual(summaries().map(a=>a.status),[expected,expected]);
  assert.deepEqual(summaries().map(a=>a.deadline),['2035-07-20','2035-07-25']);
  assert.equal(records.find(r=>r.id===11).status,'confirmed');
 }
});
