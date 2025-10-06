import json
import re
import numpy as np
from nltk.corpus import wordnet as wn
from collections import Counter

EMBEDDING_FILE = "embeddings.npy"
WORD_FILE = "words.npy"
SIM_WEIGHT = 0.7
COUNT_WEIGHT = 0.3
OUTPUT_JSON = "wordnet.json"
COMMON_WORDS_FILE = None            

def clean_word(word):
    word = word.replace("_", " ")
    word = re.sub(r'\..*$', '', word)
    return word.lower()


print("Loading embeddings from", EMBEDDING_FILE)
emb_raw = np.load(EMBEDDING_FILE, allow_pickle=True)


if isinstance(emb_raw, dict):
    EMBEDDINGS = emb_raw
    print(f"Loaded {len(EMBEDDINGS)} embeddings (dict).")
elif isinstance(emb_raw, np.ndarray) and WORD_FILE:
    words_list = np.load(WORD_FILE, allow_pickle=True)
    EMBEDDINGS = {w: emb_raw[i] for i, w in enumerate(words_list)}
    print(f"Loaded {len(EMBEDDINGS)} embeddings (array + words).")
else:
    raise ValueError("embeddings.npy is not a dict and WORD_FILE not provided.")


if COMMON_WORDS_FILE:
    with open(COMMON_WORDS_FILE, "r", encoding="utf-8") as f:
        COMMON_WORDS = set(line.strip().lower() for line in f)
    print(f"Filtering to {len(COMMON_WORDS)} common words.")
else:
    COMMON_WORDS = None

def cosine_similarity(vec1, vec2):
    return float(np.dot(vec1, vec2) / (np.linalg.norm(vec1) * np.linalg.norm(vec2)))


wordnet_dict = {}
print("Processing WordNet synsets...")
for synset in wn.all_synsets():
    pos = synset.pos()
    for lemma in synset.lemmas():
        w = clean_word(lemma.name())
        if COMMON_WORDS and w not in COMMON_WORDS:
            continue
        if w not in wordnet_dict:
            wordnet_dict[w] = Counter()
        for syn in synset.lemmas():
            cleaned = clean_word(syn.name())
            if cleaned != w and (not COMMON_WORDS or cleaned in COMMON_WORDS):
                wordnet_dict[w][cleaned] += syn.count() or 1

wordnet_json = {}
print("Calculating scores and building JSON...")

for word, counter in wordnet_dict.items():
    word_entry = []
    max_count = max(counter.values()) if counter else 1
    for candidate, count in counter.items():
        count_score = count / max_count
        emb_score = 0
        if word in EMBEDDINGS and candidate in EMBEDDINGS:
            emb_score = cosine_similarity(EMBEDDINGS[word], EMBEDDINGS[candidate])
        final_score = SIM_WEIGHT * emb_score + COUNT_WEIGHT * count_score
        word_entry.append({
            "word": candidate,
            "score": final_score,
            "pos": wn.synsets(candidate)[0].pos() if wn.synsets(candidate) else ""
        })
    word_entry = sorted(word_entry, key=lambda x: x["score"], reverse=True)
    wordnet_json[word] = word_entry


with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
    json.dump(wordnet_json, f, ensure_ascii=False, indent=2)

print(f"{OUTPUT_JSON} generated successfully with {len(wordnet_json)} words!")
