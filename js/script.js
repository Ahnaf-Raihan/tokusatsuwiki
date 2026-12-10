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

// Keep the current era open in the sidebar and highlight the current page
for (const link of sidebar.querySelectorAll("a")) {
  if (link.href === window.location.href) {
    link.classList.add("current");
    const era = link.closest("details");
    if (era) {
      era.open = true;
    }
  }
}
