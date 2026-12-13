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
  return voices.filter(voice => tag(voice).split("-")[0] === language)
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
  if (!synth || !window.SpeechSynthesisUtterance) {
    $("voice-reply-toggle").closest(".voice-controls").hidden = true;
    status.hidden = false;
    status.textContent = "This browser doesn’t support reading replies aloud.";
    return { stop() {}, attach() {} };
  }

  toggle.checked = loadJSON("sa-speak", true) === true;
  let active = null;
  let generation = 0;
  const voiceKey = v => v.voiceURI || v.name;
  const choices = lang => voicesFor(synth.getVoices(), locales[lang]);

  function stop() {
    generation++;
    if (!active) return;
    active.classList.remove("playing");
    active = null;
    synth.cancel();
  }

  function refresh() {
    const lang = getLang();
    const voices = choices(lang);
    const unavailable = !voices.length && synth.getVoices().length > 0;
    const name = $("global-language").selectedOptions[0].text;
    status.textContent = unavailable ? `No ${name} voice available. Add one in your device’s speech settings to hear replies.` : "";
    status.hidden = !unavailable;
    preview.disabled = voiceSelect.disabled = speed.disabled = toggle.disabled = unavailable;
    const label = v => `${v.name} (${v.lang})${v.localService ? "" : " · Online"}`;
    const automatic = voices.length ? `Auto · ${label(voices[0])}` : unavailable ? "No matching voice" : "Browser default";
    voiceSelect.replaceChildren(new Option(automatic, ""));
    for (const voice of voices) voiceSelect.add(new Option(label(voice), voiceKey(voice)));
    const saved = loadJSON("sa-voice-" + lang, {});
    if (voices.some(v => voiceKey(v) === saved?.voice)) voiceSelect.value = saved.voice;
    speed.value = saved?.rate || "0.95";
    if (!speed.value) speed.value = "0.95";
  }

  function play(button, text, lang) {
    const alreadyPlaying = button === active;
    stop();
    if (alreadyPlaying) return;
    const voices = choices(lang);
    const prefs = loadJSON("sa-voice-" + lang, {});
    const preferred = lang === getLang() ? voiceSelect.value : prefs?.voice;
    const voice = voices.find(v => voiceKey(v) === preferred) || voices[0];
    if (!voice && synth.getVoices().length) {
      showNotice("No matching voice is available for this reply.", true);
      return;
    }

    const chunks = speechChunks(text, lang);
    const token = generation;
    active = button;
    active.classList.add("playing");
    function finish(failed) {
      if (generation !== token) return;
      active.classList.remove("playing");
      active = null;
      if (failed) showNotice("Couldn’t play this voice. Try a different voice or press Listen again.", true);
    }
    function next() {
      if (generation !== token) return;
      if (!chunks.length) return finish(false);
      const utterance = new SpeechSynthesisUtterance(chunks.shift());
      utterance.lang = voice?.lang || locales[lang];
      if (voice) utterance.voice = voice;
      utterance.rate = Number(lang === getLang() ? speed.value : prefs?.rate) || 0.95;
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
  settings.addEventListener("change", () => {
    stop();
    saveJSON("sa-voice-" + getLang(), { voice: voiceSelect.value, rate: speed.value });
  });
  preview.addEventListener("click", () => play(preview, SAMPLES[getLang()], getLang()));
  $("global-language").addEventListener("change", () => { stop(); refresh(); });
  synth.addEventListener("voiceschanged", refresh);
  window.addEventListener("pagehide", stop);
  refresh();

  function attach(message, lang, request) {
    const button = $("listen-template").content.firstElementChild.cloneNode(true);
    const text = message.textContent;
    button.addEventListener("click", () => play(button, text, lang));
    message.append(button);
    if (request === generation && toggle.checked && !toggle.disabled) play(button, text, lang);
  }
  return { stop, attach, get generation() { return generation; } };
}
