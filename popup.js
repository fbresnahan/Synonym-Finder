let wordnetData = {};
const searchBtn = document.getElementById("searchBtn");
const wordInput = document.getElementById("wordInput");
const resultsUl = document.getElementById("results");
const loadingLi = document.getElementById("loading");

searchBtn.disabled = true;

// Load JSON
fetch(chrome.runtime.getURL("wordnet.json"))
  .then(response => response.json())
  .then(data => {
    wordnetData = data;
    searchBtn.disabled = false;
    if (loadingLi) loadingLi.remove();
  })
  .catch(err => {
    console.error("Failed to load wordnet.json", err);
    if (loadingLi) loadingLi.textContent = "Failed to load synonyms.";
  });

function getSynonyms(word) {
  word = word.toLowerCase();
  if (wordnetData[word]) {
    return wordnetData[word].map(entry => typeof entry === "string" ? entry : entry.word);
  }
  return [];
}

function showResults() {
  const word = wordInput.value.trim();
  resultsUl.innerHTML = "";

  if (!word) return;

  const synonyms = getSynonyms(word);
  if (synonyms.length === 0) {
    const li = document.createElement("li");
    li.textContent = "No synonyms found";
    resultsUl.appendChild(li);
    return;
  }

  synonyms.forEach(syn => {
    const li = document.createElement("li");
    li.textContent = syn;
    resultsUl.appendChild(li);
  });
}

searchBtn.addEventListener("click", showResults);
wordInput.addEventListener("keyup", (e) => {
  if (e.key === "Enter") showResults();
});
