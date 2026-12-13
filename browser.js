const engine=new Worker('worker.js');
let serial=0;
const requests=new Map();
engine.onmessage=({data})=>requests.get(data.id)?.(data);
engine.onerror=()=>{for(const finish of requests.values()) finish({error:'The analysis engine could not load. Reload this page.'})};
function compute(route,input,file){
  return new Promise(resolve=>{
    const id=++serial;
    const timer=setTimeout(()=>requests.get(id)?.({error:'Analysis timed out. Reload and try a shorter document.'}),60000);
    requests.set(id,value=>{clearTimeout(timer);requests.delete(id);resolve(value)});
    engine.postMessage({id,route,input,file});
  });
}
async function browserRequest(path,{body,signal}){
  const route=path.slice(5);
  const input=typeof body==='string'?JSON.parse(body):Object.fromEntries(body);
  const save=(key,value)=>localStorage.setItem('sa-pages-'+key,JSON.stringify(value));
  if(route==='progress'){save(input.key,input.value);return new Response(null,{status:204})}
  if(route==='report/pdf') return new Response(await report(input),{headers:{'Content-Type':'application/pdf'}});
  let file;
  if(input.resume_file){
    if(input.resume_file.size>8388608)return new Response(null,{status:413});
    file=new Uint8Array(await input.resume_file.arrayBuffer());
    input.resume_file=input.resume_file.name.toLowerCase();
  }
  const {result,error}=await compute(route,input,file);
  if(error)return Response.json({error},{status:400});
  if(!signal?.aborted){
    try{
      if(route==='analyze'){
        const old=JSON.parse(localStorage.getItem('sa-pages-last-analysis')||'null');
        if(['role','language','missing_core'].some(k=>JSON.stringify(old?.[k])!==JSON.stringify(result[k]))) localStorage.removeItem('sa-pages-roadmap');
        save('last-analysis',result);
      }
      if(route==='roadmap')save('roadmap',result);
    }catch{console.warn('Browser storage unavailable')}
  }
  return Response.json(result);
}
async function report({analysis:a,roadmap}){
  const pdf=await PDFLib.PDFDocument.create();
  const font=await pdf.embedFont(PDFLib.StandardFonts.Helvetica);
  let page,y=0;
  function line(text,size=11){
    if(y<65){page=pdf.addPage([595,842]);y=785}
    page.drawText(String(text).replace(/[^ -~]/g,' '),{x:42,y,size,font,color:PDFLib.rgb(.05,.3,.24),maxWidth:510,lineHeight:15});
    y-=size+10;
  }
  line('SkillAdvisor  /  Career report',22);
  line(a.role,16);line('ATS score: '+a.ats_score+'/100',14);
  for(const v of Object.values(a.score_breakdown))line(v.label+'   '+v.score+' / '+v.max);
  line('Matched skills',14);line(a.matched_skills.join(', ')||'None yet');y-=18;
  line('Core skills to practice',14);line(a.missing_core.join(', ')||'All matched');y-=18;
  for(const skill of a.missing_core)line(skill+'   https://www.youtube.com/results?search_query='+encodeURIComponent(skill+' tutorial'),9);
  for(const w of roadmap?.schedule||[]){
    line('Week '+w.week+'   '+w.focus,14);
    for(const task of w.tasks)line(task,10);
  }
  return pdf.save();
}
