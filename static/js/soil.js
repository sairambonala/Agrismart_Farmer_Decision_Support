(() => {
  const select = document.getElementById("soilSelect");
  const resultBox = document.getElementById("soilResult");
  const status = document.getElementById("soilStatus");
  const labels = window.soilPageText || {};

  function addCard(container, title, content, wide = false) {
    if (!content) return;
    const card = document.createElement("article");
    card.className = `soil-card${wide ? " soil-wide" : ""}`;
    const heading = document.createElement("h3");
    heading.textContent = title;
    const paragraph = document.createElement("p");
    paragraph.textContent = content;
    card.append(heading, paragraph);
    container.appendChild(card);
  }

  function addCropCard(container, cropText) {
    if (!cropText) return;
    const card = document.createElement("article");
    card.className = "soil-card soil-wide";
    const heading = document.createElement("h3");
    heading.textContent = labels.crops || "Best crops";
    const list = document.createElement("ul");
    cropText.split(";").map(crop => crop.trim()).filter(Boolean).forEach(crop => {
      const item = document.createElement("li");
      item.textContent = crop;
      list.appendChild(item);
    });
    card.append(heading, list);
    container.appendChild(card);
  }

  function renderProfile(data) {
    resultBox.replaceChildren();
    const overview = document.createElement("article");
    overview.className = "soil-overview";
    const category = document.createElement("span");
    category.className = "soil-category";
    category.textContent = data.category || "Soil profile";
    const description = document.createElement("p");
    description.textContent = data.description || "";
    overview.append(category, description);
    resultBox.appendChild(overview);

    const grid = document.createElement("div");
    grid.className = "soil-grid";
    addCard(grid, labels.signs || "Field identification clues", data.field_signs);
    addCard(grid, labels.advantages || "Advantages", data.advantages);
    addCard(grid, labels.limitations || "Limitations", data.limitations);
    addCropCard(grid, data.best_crops);
    addCard(grid, labels.water || "Water management", data.water_management, true);
    addCard(grid, labels.nutrients || "Nutrient management", data.nutrient_management, true);
    addCard(grid, labels.practices || "Field practices", data.field_practices, true);
    addCard(grid, labels.pests || "Pest management", data.pest_management, true);
    resultBox.appendChild(grid);
    resultBox.hidden = false;
  }

  async function loadSoilData() {
    const soil = select.value;
    if (!soil) {
      resultBox.hidden = true;
      return;
    }

    resultBox.hidden = true;
    status.textContent = labels.loading || "Loading soil insights…";
    status.dataset.kind = "";
    select.disabled = true;
    try {
      const query = new URLSearchParams({soil});
      const response = await fetch(`/get-soil?${query}`);
      const data = await response.json();
      if (!response.ok || data.error) throw new Error(data.error || labels.error);
      renderProfile(data);
      status.textContent = data.soil_type;
      status.dataset.kind = "success";
    } catch (error) {
      resultBox.replaceChildren();
      resultBox.hidden = false;
      const card = document.createElement("article");
      card.className = "soil-card";
      card.textContent = error.message || labels.error || "Error loading soil data";
      resultBox.appendChild(card);
      status.textContent = "";
      status.dataset.kind = "error";
    } finally {
      select.disabled = false;
    }
  }

  select.addEventListener("change", loadSoilData);
  const firstSoil = select.querySelector("optgroup option");
  if (firstSoil) {
    select.value = firstSoil.value;
    loadSoilData();
  }
})();
