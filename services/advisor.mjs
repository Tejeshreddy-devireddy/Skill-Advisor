// A single local model, with a fresh conversation for each request.
import {createInterface} from 'node:readline';
import {createRequire} from 'node:module';
import {pathToFileURL} from 'node:url';
import path from 'node:path';

const require = createRequire(path.resolve('package.json'));
const {getLlama, LlamaChatSession} = await import(pathToFileURL(require.resolve('node-llama-cpp')));
const llama = await getLlama({build:'never', logLevel:'error'});
const model = await llama.loadModel({modelPath:path.resolve('model.gguf')});
const context = await model.createContext({contextSize:4096});
for await (const line of createInterface({input:process.stdin})) {
  const sequence = context.getSequence();
  const session = new LlamaChatSession({contextSequence:sequence});
  try {
    const {message,system,history} = JSON.parse(line);
    session.setChatHistory([{type:'system',text:system},...history.flatMap(turn=>[
      {type:'user',text:turn.question}, {type:'model',response:[turn.answer]}
    ])]);
    let prefix = "", first = "";
    const answer = await session.prompt(message+' /no_think',{
      onTextChunk(chunk) {
        if (first) return;
        prefix += chunk;
        // Wait for whitespace to avoid splitting decimal numbers and URLs.
        const match = prefix.match(/^([\s\S]{14,}?[.!?।])\s/);
        if (!match) return;
        first = match[1].trim();
        console.log(JSON.stringify({first}));
      },
      temperature:0.35, maxTokens:640, budgets:{thoughtTokens:0}
    });
    console.log(JSON.stringify({answer:answer.trim()}));
  } catch {
    console.log(JSON.stringify({answer:''}));
  } finally {
    session.dispose({disposeSequence:true});
  }
}
