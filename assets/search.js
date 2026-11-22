const query = document.querySelector("#query");
const level = document.querySelector("#level");
const groups = Array.from(document.querySelectorAll(".group"));
const results = document.querySelector("#results");
const empty = document.querySelector("#empty");

function normalize(text) {
  return text.normalize("NFKC").toLowerCase().replace(/[ァ-ヶ]/g, char =>
    String.fromCharCode(char.charCodeAt(0) - 0x60)
  );
}

const index = groups.map(group => ({
  group,
  rows: Array.from(group.querySelectorAll("[data-terms]"), row => ({
    row,
    terms: normalize(row.querySelector(".entry-name").textContent + " " + row.dataset.terms),
  })),
}));

function filter() {
  const words = normalize(query.value).trim().split(/\s+/).filter(Boolean);
  let shown = 0;
  for (const {group, rows} of index) {
    const inLevel = !level.value || level.value === group.dataset.level;
    let count = 0;
    for (const {row, terms} of rows) {
      row.hidden = !inLevel || !words.every(word => terms.includes(word));
      if (!row.hidden) count++;
    }
    group.hidden = count === 0;
    group.querySelector("h2 span").textContent = `${count} 条`;
    shown += count;
  }
  results.textContent = `共 ${shown} 条语法`;
  empty.hidden = shown > 0;
}

query.addEventListener("input", filter);
level.addEventListener("change", filter);
document.querySelector(".filters").hidden = false;
filter();
