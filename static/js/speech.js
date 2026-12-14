import { apiFetch } from "./session.js";
// Keep the displayed reply intact. Only the copy sent to the voice is normalized.
const SAMPLES = {
  en: "Let's review your ATS score. Then we'll choose two skills to practice.",
  te: "మీ రెజ్యూమేను పరిశీలిద్దాం. తర్వాత మీరు నేర్చుకోవాల్సిన రెండు నైపుణ్యాలను ఎంచుకుందాం.",
  hi: "आइए आपका रिज़्यूमे देखें। फिर अभ्यास के लिए दो कौशल चुनें।",
  ta: "உங்கள் சுயவிவரத்தைப் பார்ப்போம். பிறகு பயிற்சிக்கு இரண்டு திறன்களைத் தேர்வு செய்வோம்.",
  ml: "നിങ്ങളുടെ ബയോഡാറ്റ പരിശോധിക്കാം. തുടർന്ന് പരിശീലിക്കാൻ രണ്ട് കഴിവുകൾ തിരഞ്ഞെടുക്കാം.",
  kn: "ನಿಮ್ಮ ರೆಸ್ಯೂಮೆ ಪರಿಶೀಲಿಸೋಣ. ನಂತರ ಅಭ್ಯಾಸ ಮಾಡಲು ಎರಡು ಕೌಶಲ್ಯಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡೋಣ.",
};

const SCORES = {
  en: "$1 out of 100", te: "వందలో $1", hi: "सौ में से $1",
  ta: "நூற்றுக்கு $1", ml: "നൂറിൽ $1", kn: "ನೂರಕ್ಕೆ $1",
};

export function speechChunks(text, lang) {
  let clean = text
    .replace(/\[([^\]]+)\]\(https?:\/\/[^)]+\)/gi, "$1")
    .replace(/https?:\/\/\S+/gi, "")
    .replace(/^\s*(?:#{1,6}|[-*•]|\d+[.)])\s+/gm, "")
    .replace(/[*`]|~~/g, "")
    .replace(/\b(\d{1,3})\s*\/\s*100\b/g, SCORES[lang] || SCORES.en)
    .replace(/\b(Node|Next|Vue)\.js\b/gi, "$1 J S")
    .replace(/\b(ATS|API|SQL|HTML|CSS|AWS|PDF|HR|UI|UX|CI|CD)\b/g, word => word.split("").join(" "))
    .replace(/\s*\/\s*/g, ", ")
    .replace(/\s*\n+\s*/g, ". ")
    .replace(/([.!?।])\./g, "$1")
    .replace(/\s+/g, " ").trim();
  if (lang === "en") {
    clean = clean.replace(/\be\.g\.,?/gi, "for example,")
      .replace(/(\d)\s*[–-]\s*(?=\d)/g, "$1 to ")
      .replace(/\bresume\b/gi, "résumé");
  }

  // Short utterances let the engine breathe between sentences and avoid long queues.
  const chunks = [];
  for (let sentence of clean.split(/(?<=[.!?।])\s+/)) {
    while (sentence.length > 165) {
      let cut = sentence.lastIndexOf(", ", 160) + 1;
      if (cut < 70) cut = sentence.lastIndexOf(" ", 160);
      if (cut < 1) break;
      chunks.push(sentence.slice(0, cut));
      sentence = sentence.slice(cut).trimStart();
    }
    if (sentence) chunks.push(sentence);
  }
  return chunks;
}

export function voicesFor(voices, locale) {
  const region = locale.toLowerCase();
  const language = region.split("-")[0];
  const tag = voice => voice.lang.toLowerCase().replaceAll("_", "-");
  function rank(voice) {
    // Prefer a local natural voice, respecting the device's preferred accent.
    if (/^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox)$/i.test(voice.name)) return -1;
    return (voice.localService ? 16 : 0)
      + (/\b(enhanced|natural|neural|premium)\b/i.test(voice.name) ? 8 : 0)
      + (voice.default ? 4 : 0) + (tag(voice) === region ? 2 : 0)
      + (/^(Samantha|Rishi|Daniel|Karen)\b/.test(voice.name) ? 1 : 0);
  }
  return voices.filter(voice => tag(voice).split("-")[0] === language && rank(voice) >= 0)
    .sort((a, b) => rank(b) - rank(a));
}

export function initSpeech({ locales, getLang, showNotice, loadJSON, saveJSON }) {
  const $ = id => document.getElementById(id);
  const synth = window.speechSynthesis;
  const toggle = $("voice-reply-toggle");
  const settings = $("voice-settings");
  const expand = $("voice-settings-btn");
  const voiceSelect = $("voice-select");
  const speed = $("voice-rate");
  const preview = $("voice-preview");
  const status = $("voice-status");
  const names = {
    en: ["Neerja", "Prabhat"], te: ["Shruti", "Mohan"], hi: ["Swara", "Madhur"],
    ta: ["Pallavi", "Valluvar"], ml: ["Sobhana", "Midhun"], kn: ["Sapna", "Gagan"]
  };
  const neural = () => ["natural", "natural-alt"].includes(voiceSelect.value);
  let playback;
  let controller;
  function release(cancel = true) {
    if (cancel) controller?.abort();
    controller = null;
    if (playback) {
      playback.pause();
      URL.revokeObjectURL(playback.src);
      playback = null;
    }
  }

  toggle.checked = loadJSON("sa-speak", true) === true;
  let active = null;
  let generation = 0;
  const voiceKey = v => v.voiceURI || v.name;
  const choices = lang => voicesFor(synth?.getVoices() || [], locales[lang]).filter(v => v.localService);

  function stop() {
    generation++;
    if (!active) return;
    active.classList.remove("playing");
    active = null;
    release();
    synth?.cancel();
  }

  function updateStatus() {
    const missing = !neural() && !choices(getLang()).length;
    status.hidden = !missing && !neural();
    status.textContent = missing
      ? "No matching device voice. Choose a Microsoft neural voice in Voice settings to listen online."
      : "Microsoft neural speech sends the text being read aloud to Microsoft.";
    toggle.disabled = preview.disabled = missing;
  }

  function refresh() {
    const lang = getLang();
    const voices = choices(lang);
    voiceSelect.replaceChildren(new Option(voices.length ? `Device · ${voices[0].name}` : "Device voice unavailable", ""));
    voiceSelect.add(new Option(`Natural · ${names[lang][0]} (Microsoft online)`, "natural"));
    voiceSelect.add(new Option(`Natural · ${names[lang][1]} (Microsoft online)`, "natural-alt"));
    for (const voice of voices.slice(1)) voiceSelect.add(new Option(voice.name, voiceKey(voice)));
    const saved = loadJSON("sa-voice-" + lang, {});
    // Follow the same speaker preference when switching languages, including on reload.
    const mode = loadJSON("sa-voice-mode", saved?.voice || "natural");
    const selected = mode === "device" ? saved?.voice : mode;
    const available = [...voiceSelect.options].some(option => option.value === selected);
    voiceSelect.value = available && (mode !== "device" || !selected?.startsWith("natural")) ? selected : "";
    speed.value = saved?.rate || (neural() ? "0.95" : "1");
    if (!speed.value) speed.value = "1";
    updateStatus();
  }

  async function requestVoice(text, source, lang, online, signal, prefetch = false) {
    const timeout = source === lang && choices(lang).length ? (prefetch ? 15000 : 6000) : 30000;
    const response = await apiFetch("/api/voice", {
      method:"POST", signal:AbortSignal.any([signal, AbortSignal.timeout(timeout)]),
      headers:{"Content-Type":"application/json"},
      body:JSON.stringify({language:lang, source, text, speed:Number(speed.value),
        voice:online ? voiceSelect.value : "device"})
    });
    if (!response.ok) throw new Error("Voice unavailable");
    return online ? response.blob() : (await response.json()).text;
  }

  async function play(button, text, source, onComplete, prepared) {
    const alreadyPlaying = button === active;
    stop();
    if (alreadyPlaying) return;
    const lang = getLang();
    const voices = choices(lang);
    const voice = voices.find(v => voiceKey(v) === voiceSelect.value) || voices[0];
    const online = neural();
    if (!online && !voice) {
      showNotice("Choose a matching voice in Voice settings.", true);
      return;
    }
    const token = generation;
    active = button;
    active.classList.add("playing");
    function finish(failed) {
      if (generation !== token || !active) return;
      active.classList.remove("playing");
      active = null;
      release(failed);
      if (!failed) onComplete?.();
      if (failed) showNotice("Couldn’t play this voice. Try another voice or press Listen again.", true);
    }
    let chunks = speechChunks(text, source);
    if (online && source === "en") {
      chunks = chunks.map(line => line
        .replace(/\byou are\b/g, "you're")
        .replace(/\bYou are\b/g, "You're")
        .replace(/\bLet us\b/g, "Let's")
        .replace(/\bI am\b/g, "I'm")
        .replace(/\bdo not\b/g, "don't")
        .replace(/\s+[—–]\s+/g, ", "));
    }
    if (online || source !== lang) {
      controller = new AbortController();
      try {
        const result = await (prepared || requestVoice(chunks.join(" "), source, lang, online, controller.signal));
        if (online) {
          const blob = result;
          if (!blob) throw new Error("Audio failed");
          if (generation !== token) return;
          playback = new Audio(URL.createObjectURL(blob));
          playback.onended = () => finish(false);
          playback.onerror = () => finish(true);
          await playback.play();
          return;
        }
        chunks = speechChunks(result, lang);
      } catch {
        if (generation !== token) return;
        if (!online || !voice || source !== lang) return finish(true);
        release();
        showNotice("Online voice delayed. Using your device voice for this part.");
      }
    }
    function next() {
      if (generation !== token) return;
      if (!chunks.length) return finish(false);
      const utterance = new SpeechSynthesisUtterance(chunks.shift());
      utterance.lang = voice?.lang || locales[lang];
      if (voice) utterance.voice = voice;
      utterance.rate = Number(speed.value) || 1;
      utterance.onend = next;
      utterance.onerror = () => finish(true);
      try { synth.speak(utterance); } catch { finish(true); }
    }
    next();
  }

  expand.addEventListener("click", () => {
    settings.hidden = !settings.hidden;
    expand.setAttribute("aria-expanded", String(!settings.hidden));
    if (settings.hidden && active === preview) stop();
  });
  toggle.addEventListener("change", () => {
    stop();
    saveJSON("sa-speak", toggle.checked);
  });
  settings.addEventListener("change", event => {
    stop();
    if (event.target === voiceSelect) {
      saveJSON("sa-voice-mode", neural() ? voiceSelect.value : "device");
    }
    updateStatus();
    saveJSON("sa-voice-" + getLang(), { voice: voiceSelect.value, rate: speed.value });
  });
  preview.addEventListener("click", () => play(preview, SAMPLES[getLang()], getLang()));
  $("global-language").addEventListener("change", () => { stop(); refresh(); });
  synth?.addEventListener("voiceschanged", refresh);
  window.addEventListener("pagehide", stop);
  refresh();

  function attach(message, lang, request) {
    const button = $("listen-template").content.firstElementChild.cloneNode(true);
    const content = message.firstChild;
    const fullText = () => content.textContent;
    button.addEventListener("click", () => play(button, fullText(), lang));
    message.append(button);
    if (request !== generation || !toggle.checked || toggle.disabled) return;
    let finished = false;
    let remainder;
    let prepared;
    const resume = () => {
      if (generation === token && finished && remainder) {
        play(button, remainder, lang, undefined, prepared);
      }
    };
    play(button, fullText(), lang, () => { finished = true; resume(); });
    const token = generation;
    return text => {
      if (generation !== token) return;
      remainder = text;
      // Prepare the second audio segment while the opening sentence is playing.
      if (neural() && !finished) {
        prepared = requestVoice(speechChunks(text, lang).join(" "), lang, lang, true, new AbortController().signal, true).catch(() => null);
      }
      resume();
    };
  }
  return { stop, attach, get generation() { return generation; } };
}
