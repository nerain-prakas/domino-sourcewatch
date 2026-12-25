// Public, browser-only walkthrough. No API calls, uploads, keys, or shared persistence.
const original='Applicants must submit a transcript.';
const updated='Applicants must submit a consolidated transcript.';
let changed=false;
let status='confirmed';
const applications=[{id:1,name:'Internship A',organization:'Fictional internship office',deadline:'2035-07-20',timezone:'UTC'},{id:2,name:'Scholarship B',organization:'Fictional scholarship office',deadline:'2035-07-25',timezone:'UTC'}];
function requirement(application) { return {id:1,evidence_id:1,source_id:1,source_url:null,source_filename:'Fictional notice.pdf',application_id:application.id,application_name:application.name,description:original,status,reviewed_by_user:status==='confirmed'||status==='rejected',evidence_sentence:original,evidence_context:original,evidence_page:1,fallback_prep_days:5,application_days:1}; }
function change() { return {id:1,source_id:1,evidence_id:1,filename:'Fictional notice.pdf',source_url:null,old_text:original,new_text:updated,old_context:original,new_context:updated,status:'needs_review',change_type:'sentence_changed',page:1,message:'The document now asks for a consolidated transcript. Review the change before choosing your next step.',detected_at:'2035-07-01T10:00:00Z',requirements:applications.map(requirement)}; }
export async function demoApi(path, options={}) {
 const method=options.method || 'GET';
 if(path==='/demo/reset') {changed=false;status='confirmed';return {};}
 if(path==='/demo/change') {changed=true;status='needs_review';return {};}
 if(path==='/applications' && method==='GET') return applications.map(a=>({...a}));
 if(path==='/requirements' && method==='GET') return applications.map(requirement);
 if(path==='/changes') return changed?[change()]:[];
 if(path==='/monitoring') return [];
 if(path==='/settings' && method==='GET') return {provider:'ollama',endpoint:'',model:'Fictional demo',has_api_key:false};
 if(path==='/requirements/1' && method==='PATCH') { const review=JSON.parse(options.body); if(!review.reviewed_by_user) throw new Error('Review the source first.'); if(!['confirmed','rejected','unknown'].includes(review.status)) throw new Error('Choose a review status.');status=review.status;return {}; }
 const match=path.match(/^\/applications\/(\d+)\/plans$/);
 if(match) {const app=applications.find(a=>a.id===Number(match[1]));if(!app)throw new Error('Application not found');const active=status==='confirmed'?'accepted':status==='rejected'?'rejected':'unknown';return [{requirement_id:1,requirement:original,status,timing:{status:'ok',date:app.id===1?'2035-07-14':'2035-07-19'},question_draft:`Dear ${app.organization}, could you clarify the current transcript requirement?`,options:[{condition:'accepted',active:active==='accepted',action:'Continue only if current evidence confirms this condition.'},{condition:'rejected',active:active==='rejected',action:'Confirm an acceptable alternative.'},{condition:'unknown',active:active==='unknown',action:'Ask the organization for clarification.'}]}];}
 throw new Error('Download the local app to use your own data.');
}
