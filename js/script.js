// Path back to the site's top folder ("" on top-level pages, "../" on series pages)
const root = document.body.dataset.root;

// Search box: show matching pages as you type
const searchInput = document.getElementById("search");
const resultsList = document.getElementById("search-results");

searchInput.addEventListener("input", function () {
  const query = searchInput.value.trim().toLowerCase();
  resultsList.innerHTML = "";

  if (query === "") {
    return;
  }

  const matches = PAGES.filter(function (page) {
    const text = (page.title + " " + page.keywords).toLowerCase();
    return text.includes(query);
  });

  for (const page of matches.slice(0, 8)) {
    const item = document.createElement("li");
    const link = document.createElement("a");
    link.href = root + page.url;
    link.textContent = page.title;
    item.appendChild(link);
    resultsList.appendChild(item);
  }
});

// Menu button: open and close the sidebar on small screens
const menuButton = document.getElementById("menu-button");
const sidebar = document.getElementById("sidebar");

menuButton.addEventListener("click", function () {
  sidebar.classList.toggle("open");
});

// Sidebar face previews: place each face right after the last word of the series name.
// (The CSS can't do this alone because the scrolling sidebar would clip it.)
for (const link of sidebar.querySelectorAll(".era a")) {
  function placeFace() {
    const face = link.querySelector(".face");
    if (!face) {
      return;
    }
    // Measure the name text (the link's first child), using its last line if it wraps
    const name = document.createRange();
    name.selectNodeContents(link.firstChild);
    const lines = name.getClientRects();
    const lastLine = lines[lines.length - 1];
    face.style.left = lastLine.right + 8 + "px";
    face.style.top = lastLine.top + lastLine.height / 2 + "px";
  }
  link.addEventListener("mouseenter", placeFace);
  link.addEventListener("focus", placeFace);
}

// Highlight the current page in the sidebar and open every dropdown
// around it (its era and its franchise)
for (const link of sidebar.querySelectorAll("a")) {
  if (link.href === window.location.href) {
    link.classList.add("current");
    let dropdown = link.closest("details");
    while (dropdown) {
      dropdown.open = true;
      dropdown = dropdown.parentElement.closest("details");
    }
  }
}
