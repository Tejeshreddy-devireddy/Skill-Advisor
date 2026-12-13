import test from "node:test";
import assert from "node:assert/strict";
import { speechChunks, voicesFor } from "../static/js/speech.js";

test("spoken scores, acronyms and links use readable phrases", () => {
  const input = "**ATS** score: 82/100.\n- Study [Node.js](https://example.com) and SQL for 1–2 hours.";
  assert.deepEqual(speechChunks(input, "en"), [
    "A T S score: 82 out of 100.",
    "Study Node J S and S Q L for 1 to 2 hours.",
  ]);
});

test("Indian language scores preserve the number and sentence boundaries", () => {
  for (const lang of ["te", "hi", "ta", "ml", "kn"]) {
    const [score, next] = speechChunks("ATS 0/100। 55/100.", lang);
    assert.match(score, /\b0\b/);
    assert.match(next, /55/);
    assert.doesNotMatch(score + next, /out of|\/100/);
  }
});

test("long replies break on words without losing content", () => {
  const text = "Build a small project and describe the results. ".repeat(10).replaceAll(".", "").trim();
  const chunks = speechChunks(text, "en");
  assert.ok(chunks.every(chunk => chunk.length <= 165));
  assert.equal(chunks.join(" "), text);
});

test("voice selection respects language, quality, locality, and user defaults", () => {
  const voices = [
    { name: "Bells", lang: "en-US", localService: true },
    { name: "Asha", lang: "te_IN", localService: true },
    { name: "Online Neural", lang: "en-US", localService: false },
    { name: "Rishi", lang: "en-IN", default: true, localService: true },
    { name: "Samantha", lang: "en-US", localService: true },
  ];
  assert.equal(voicesFor(voices, "en-US")[0].name, "Rishi");
  assert.equal(voicesFor(voices, "te-IN")[0].name, "Asha");
  assert.deepEqual(voicesFor(voices, "ml-IN"), []);
  voices.push({ name: "Samantha Enhanced", lang: "en-US", localService: true });
  assert.equal(voicesFor(voices, "en-US")[0].name, "Samantha Enhanced");
});
