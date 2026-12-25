import test from 'node:test';
import assert from 'node:assert/strict';
import { demoApi } from '../src/legacy/public-demo.js';
test('public demo changes and reviews fictional shared data without a backend', async()=>{
 await demoApi('/demo/reset');
 assert.equal((await demoApi('/requirements'))[0].status,'confirmed');
 await demoApi('/demo/change');
 const changes=await demoApi('/changes');
 assert.ok(changes[0].new_text.includes('consolidated'));
 assert.ok((await demoApi('/requirements')).every(r=>r.status==='needs_review'));
 await demoApi('/requirements/1',{method:'PATCH',body:JSON.stringify({status:'rejected',reviewed_by_user:true})});
 assert.ok((await demoApi('/requirements')).every(r=>r.status==='rejected'));
 assert.equal((await demoApi('/applications/2/plans'))[0].status,'rejected');
 await assert.rejects(demoApi('/sources',{method:'POST'}));
 await assert.rejects(demoApi('/settings',{method:'PUT'}));
 await demoApi('/demo/reset');
 assert.equal((await demoApi('/changes')).length,0);
});
