importScripts('pyodide.js');
const ready = (async()=>{
  const [py,zip,code]=await Promise.all([loadPyodide(),fetch('tools.zip').then(r=>r.arrayBuffer()),fetch('engine.py').then(r=>r.text())]);
  py.unpackArchive(zip,'zip');
  py.runPython(code);
  return py;
})();
onmessage=async ({data:{id,route,input,file}})=>{
  try {
    const py=await ready;
    py.globals.set('upload',file);
    py.globals.set('route',route);
    py.globals.set('payload',JSON.stringify(input));
    const result=JSON.parse(py.runPython('json.dumps(run(route,json.loads(payload)))'));
    postMessage({id,result});
  }catch(e){console.error(e); postMessage({id,error:'Unable to process this input. Try pasting your résumé as text or reload the page.'});}
  finally {ready.then(py=>{py.globals.delete('upload');py.globals.delete('payload')},()=>{});}
};
