(() => {
  const config = window.pricePageConfig || {};
  const searchInput = document.getElementById("crop-search");
  const cropOptions = document.getElementById("crop-options");
  const stateFilter = document.getElementById("state-filter");
  const searchButton = document.getElementById("search-prices");
  const catalogStatus = document.getElementById("catalog-status");
  const catalogRows = document.getElementById("catalog-rows");
  const detailSection = document.getElementById("detail-section");
  const detailTitle = document.getElementById("detail-title");
  const detailStatus = document.getElementById("detail-status");
  const quoteRows = document.getElementById("quote-rows");
  let catalog = [];
  const refreshIntervalMs = 3 * 60 * 60 * 1000;
  let lastAutoRefresh = Date.now();
  let refreshing = false;

  function money(value) {
    if (value === null || value === undefined || value === "" || !Number.isFinite(Number(value))) return "—";
    return new Intl.NumberFormat("en-IN", {maximumFractionDigits: 2}).format(Number(value));
  }

  function dateLabel(value) {
    if (!value) return "—";
    const parsed = new Date(`${value}T00:00:00`);
    return Number.isNaN(parsed.getTime()) ? value : parsed.toLocaleDateString(config.language || "en-IN", {day:"numeric", month:"short", year:"numeric"});
  }

  function setStatus(node, message, kind = "") {
    node.textContent = message;
    node.dataset.kind = kind;
  }

  function renderCatalog() {
    const query = searchInput.value.trim().toLocaleLowerCase();
    const items = catalog.filter(item => !query || item.commodity.toLocaleLowerCase().includes(query));
    catalogRows.replaceChildren();
    if (!items.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 3;
      cell.textContent = "No crops match this search.";
      row.appendChild(cell);
      catalogRows.appendChild(row);
      return;
    }

    const fragment = document.createDocumentFragment();
    items.forEach(item => {
      const row = document.createElement("tr");
      const cropCell = document.createElement("td");
      const cropButton = document.createElement("button");
      cropButton.type = "button";
      cropButton.className = "crop-open";
      cropButton.textContent = item.commodity;
      cropButton.addEventListener("click", () => {
        searchInput.value = item.commodity;
        loadQuotes(item.commodity);
      });
      cropCell.appendChild(cropButton);

      const marketsCell = document.createElement("td");
      const priceCell = document.createElement("td");
      if (item.has_current_price && item.markets > 0) {
        marketsCell.textContent = String(item.markets);
        priceCell.textContent = `₹${money(item.lowest_modal_price)} – ₹${money(item.highest_modal_price)}`;
      } else {
        marketsCell.textContent = "0";
        priceCell.textContent = "Click for last report (up to 20 days)";
        priceCell.className = "no-price";
      }
      row.append(cropCell, marketsCell, priceCell);
      fragment.appendChild(row);
    });
    catalogRows.appendChild(fragment);
  }

  function updateCropOptions(items) {
    const names = new Set([...cropOptions.options].map(option => option.value));
    items.forEach(item => {
      if (item.commodity && !names.has(item.commodity)) {
        const option = document.createElement("option");
        option.value = item.commodity;
        cropOptions.appendChild(option);
        names.add(item.commodity);
      }
    });
  }

  async function loadCatalog() {
    setStatus(catalogStatus, "Loading latest reported commodity prices…");
    const query = new URLSearchParams();
    if (stateFilter.value) query.set("state", stateFilter.value);
    try {
      const response = await fetch(`/api/market-prices/catalog?${query}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not load the current price feed.");
      catalog = data.commodities || [];
      updateCropOptions(catalog);
      renderCatalog();
      const region = data.state ? ` in ${data.state}` : " across India";
      const date = data.latest_date ? ` Report date: ${dateLabel(data.latest_date)}.` : "";
      const checkedAt = data.retrieved ? ` Feed checked ${new Date(data.retrieved).toLocaleTimeString(config.language || "en-IN", {hour:"numeric", minute:"2-digit"})}.` : "";
      setStatus(catalogStatus, `Showing ${catalog.filter(item => item.has_current_price).length} commodities reported${region}.${date}${checkedAt} Click a crop without a current report to check the latest available price from the previous 20 days.`, "success");
      if (searchInput.value.trim()) renderCatalog();
    } catch (error) {
      const csvNames = [...cropOptions.options].map(option => option.value);
      catalog = csvNames.map(commodity => ({commodity, markets:0, has_current_price:false}));
      renderCatalog();
      setStatus(catalogStatus, error.message || "Current prices could not be loaded. Please retry.", "error");
    }
  }

  function makeCell(row, value) {
    const cell = document.createElement("td");
    cell.textContent = value === null || value === undefined || value === "" ? "—" : String(value);
    row.appendChild(cell);
  }

  function renderQuotes(data) {
    quoteRows.replaceChildren();
    const fragment = document.createDocumentFragment();
    (data.prices || []).forEach(item => {
      const row = document.createElement("tr");
      makeCell(row, dateLabel(item.date));
      makeCell(row, item.market);
      makeCell(row, item.district);
      makeCell(row, item.state);
      makeCell(row, [item.variety, item.grade].filter(Boolean).join(" / "));
      makeCell(row, `₹${money(item.min_price)}`);
      makeCell(row, `₹${money(item.modal_price)}`);
      makeCell(row, `₹${money(item.max_price)}`);
      makeCell(row, item.modal_price === null || item.modal_price === undefined ? "—" : `₹${money(Number(item.modal_price) / 100)}`);
      fragment.appendChild(row);
    });
    quoteRows.appendChild(fragment);
  }

  async function loadQuotes(commodity = searchInput.value.trim(), scrollToResults = true) {
    commodity = commodity.trim();
    if (!commodity) {
      setStatus(catalogStatus, "Search for or choose a crop to see its current market-by-market prices.");
      searchInput.focus();
      return;
    }

    searchInput.value = commodity;
    detailSection.hidden = false;
    detailTitle.textContent = `Market prices for ${commodity}`;
    if (scrollToResults) {
      requestAnimationFrame(() => detailSection.scrollIntoView({behavior:"smooth", block:"start"}));
    }
    quoteRows.replaceChildren();
    searchButton.disabled = true;
    searchButton.textContent = "Loading…";
    setStatus(detailStatus, "Loading market reports…");
    const query = new URLSearchParams({commodity});
    if (stateFilter.value) query.set("state", stateFilter.value);
    try {
      const response = await fetch(`/api/market-prices/quotes?${query}`);
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Could not load current market prices.");
      if (!data.count) {
        setStatus(detailStatus, `No mandi price was found for ${commodity}${data.state ? ` in ${data.state}` : ""} in the latest feed or the previous 30 days.`, "error");
        if (scrollToResults) detailSection.scrollIntoView({behavior:"smooth", block:"start"});
        return;
      }
      renderQuotes(data);
      const catalogItem = catalog.find(item => item.commodity.toLocaleLowerCase() === commodity.toLocaleLowerCase());
      if (catalogItem) {
        catalogItem.has_current_price = true;
        catalogItem.markets = data.count;
        catalogItem.lowest_modal_price = data.lowest_modal_price;
        catalogItem.highest_modal_price = data.highest_modal_price;
        catalogItem.date = data.latest_date;
        renderCatalog();
      }
      const limitText = data.total > data.count ? ` Showing ${data.count} of ${data.total}; choose a state to narrow the results.` : ` ${data.count} market${data.count === 1 ? "" : "s"} found.`;
      const reportText = data.used_fallback
        ? `No report in the latest feed (${dateLabel(data.latest_feed_date)}); showing the most recent available report from ${dateLabel(data.latest_date)}.`
        : `Latest report date: ${dateLabel(data.latest_date)}.`;
      setStatus(detailStatus, `${reportText}${limitText}`, "success");
      if (scrollToResults) detailSection.scrollIntoView({behavior:"smooth", block:"start"});
    } catch (error) {
      setStatus(detailStatus, error.message || "Current prices could not be loaded. Please retry.", "error");
    } finally {
      searchButton.disabled = false;
      searchButton.textContent = "Find crop prices";
    }
  }

  searchInput.addEventListener("input", renderCatalog);
  searchButton.addEventListener("click", () => loadQuotes());
  searchInput.addEventListener("keydown", event => {
    if (event.key === "Enter") {
      event.preventDefault();
      loadQuotes();
    }
  });
  stateFilter.addEventListener("change", () => {
    loadCatalog();
    if (searchInput.value.trim()) loadQuotes();
  });

  async function refreshVisiblePrices() {
    if (document.visibilityState !== "visible" || refreshing) return;
    refreshing = true;
    try {
      await loadCatalog();
      if (!detailSection.hidden && searchInput.value.trim()) {
        await loadQuotes(searchInput.value.trim(), false);
      }
    } finally {
      lastAutoRefresh = Date.now();
      refreshing = false;
    }
  }

  loadCatalog().finally(() => { lastAutoRefresh = Date.now(); });
  window.setInterval(refreshVisiblePrices, refreshIntervalMs);
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible" && Date.now() - lastAutoRefresh >= refreshIntervalMs) {
      refreshVisiblePrices();
    }
  });
})();
