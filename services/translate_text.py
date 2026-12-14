"""Offline NLLB translation worker. Reads one JSON request from stdin."""
import json
import re
import sys

import ctranslate2
import sentencepiece

CODES = dict(en="eng_Latn", te="tel_Telu", hi="hin_Deva", ta="tam_Taml",
             ml="mal_Mlym", kn="kan_Knda")


def main():
    data = json.load(sys.stdin)
    source, target = CODES[data["source"]], CODES[data["target"]]
    tokenizer = sentencepiece.SentencePieceProcessor(model_file="sentencepiece.bpe.model")
    engine = ctranslate2.Translator(".", device="cpu", compute_type="int8", intra_threads=4)
    lines, indices, inputs = [], [], []
    for line in data["text"].splitlines():
        lines.append([])
        for part in re.split(r"(?<=[.!?।])\s+", line.strip()):
            tokens = tokenizer.encode(part, out_type=str)
            for i in range(0, len(tokens), 320):
                indices.append(len(lines)-1)
                inputs.append([source, *tokens[i:i+320], "</s>"])
    results = engine.translate_batch(inputs, target_prefix=[[target] for _ in inputs],
                                     beam_size=2, max_decoding_length=480, max_batch_size=6)
    for index, result in zip(indices, results):
        lines[index].append(tokenizer.decode(result.hypotheses[0][1:]))
    print("\n".join(" ".join(line) for line in lines))


if __name__ == "__main__":
    main()
