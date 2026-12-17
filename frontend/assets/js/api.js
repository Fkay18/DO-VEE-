(() => {
  const config = window.DOVEe_CONFIG || {};
  const apiBase = (config.API_BASE_URL || "").replace(/\/+$/, "");

  const escapeHtml = (value) =>
    String(value ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");

  const slugify = (value) =>
    String(value)
      .toLowerCase()
      .trim()
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/(^-|-$)/g, "");

  const fetchCollection = async (endpoint) => {
    if (!apiBase || apiBase.includes("YOUR-RAILWAY-DOMAIN")) {
      return [];
    }

    const records = [];
    let url = `${apiBase}/${endpoint}/`;
    while (url) {
      const response = await fetch(url, {
        headers: { Accept: "application/json" },
      });
      if (!response.ok) {
        throw new Error(`${endpoint} API returned ${response.status}`);
      }
      const payload = await response.json();
      records.push(...(payload.results || payload || []));
      url = payload.next;
    }
    return records;
  };

  const applySettings = (settings) => {
    document.querySelectorAll("[data-api-text]").forEach((element) => {
      const value = settings[element.dataset.apiText];
      if (value) {
        element.textContent = value;
      }
    });
    document.querySelectorAll("[data-api-href]").forEach((element) => {
      const value = settings[element.dataset.apiHref];
      if (value) {
        element.href = value;
        element.target = "_blank";
        element.rel = "noopener noreferrer";
      }
    });
    document.querySelectorAll("[data-api-src]").forEach((element) => {
      const value = settings[element.dataset.apiSrc];
      if (value) {
        element.src = value;
      }
    });
    document.querySelectorAll("[data-api-phone]").forEach((element) => {
      const value = settings[element.dataset.apiPhone];
      if (value) {
        element.href = `tel:${value}`;
        element.textContent = value;
      }
    });
    document.querySelectorAll("[data-api-email]").forEach((element) => {
      const value = settings[element.dataset.apiEmail];
      if (value) {
        element.href = `mailto:${value}`;
        element.textContent = value;
      }
    });
    document.querySelectorAll("[data-api-whatsapp]").forEach((element) => {
      const value = settings[element.dataset.apiWhatsapp];
      if (value) {
        element.dataset.whatsappUrl = value;
      }
    });
  };

  const renderHomeServices = (container, categories, services) => {
    const grouped = categories.map((category) => ({
      category,
      services: services.filter(
        (service) => service.category === category.id,
      ),
    }));
    container.innerHTML = grouped
      .map(({ category, services: categoryServices }) => {
        const image =
          category.image ||
          categoryServices.find((service) => service.image_url)?.image_url ||
          "";
        return `
          <a class="service-showcase-card" href="prices.html#${slugify(category.name)}">
            <div class="service-showcase-image">
              ${image ? `<img src="${escapeHtml(image)}" alt="${escapeHtml(category.name)} nail services" loading="lazy">` : ""}
            </div>
            <div class="service-showcase-content">
              <h3>${escapeHtml(category.name)}</h3>
              <ul class="service-showcase-list">
                ${categoryServices.map((service) => `<li>${escapeHtml(service.name)}</li>`).join("")}
              </ul>
              <span class="service-showcase-link">See price list <span aria-hidden="true">↗</span></span>
            </div>
          </a>`;
      })
      .join("");
  };

  const renderPrices = (container, categories, services) => {
    const groups = categories.map((category) => ({
      category,
      services: services.filter(
        (service) => service.category === category.id,
      ),
    }));
    container.innerHTML = groups
      .map(({ category, services: categoryServices }, index) => `
        <section class="price-category" id="${slugify(category.name)}">
          <div class="price-category-heading">
            <p class="eyebrow">NAIL CARE MENU / 0${index + 1}</p>
            <h2>${escapeHtml(category.name)}</h2>
          </div>
          <div class="price-list">
            ${categoryServices.map((service) => `
              <article class="price-row">
                <div class="price-row-service">
                  <h3>${escapeHtml(service.name)}</h3>
                  ${service.description ? `<p>${escapeHtml(service.description)}</p>` : ""}
                  ${service.duration_minutes ? `<span class="price-row-duration">${service.duration_minutes} min</span>` : ""}
                </div>
                <strong class="price-row-amount">${service.price ? `₦${Number(service.price).toLocaleString("en-NG")}` : "Price on request"}</strong>
                <a class="price-book-link" href="index.html?service=${service.id}#book">Book this service <span aria-hidden="true">↗</span></a>
              </article>`).join("")}
          </div>
        </section>`).join("");
  };

  const renderGallery = (container, items, limit) => {
    const visibleItems = limit ? items.slice(0, limit) : items;
    container.innerHTML = visibleItems
      .map((item) => `
        <figure class="${container.dataset.galleryClass || "gallery-item"}" data-gallery-category="${escapeHtml(item.category)}">
          <img src="${escapeHtml(item.image || item.image_url)}" alt="${escapeHtml(item.alt_text || item.title)}" loading="lazy">
          ${container.dataset.galleryCaption === "true" ? '<figcaption><span aria-hidden="true">DO’VEE ✳</span></figcaption>' : ""}
        </figure>`).join("");
  };

  const setupGalleryFilters = () => {
    const buttons = document.querySelectorAll("[data-gallery-filter]");
    const grid = document.querySelector(".gallery-page-grid");
    const empty = document.querySelector(".gallery-filter-empty");
    if (!buttons.length || !grid) {
        return;
    }

    buttons.forEach((button) => {
        button.addEventListener("click", () => {
          const selected = button.dataset.galleryFilter;
          let visibleCount = 0;
          buttons.forEach((filterButton) => {
            const active = filterButton === button;
            filterButton.classList.toggle("is-active", active);
            filterButton.setAttribute("aria-pressed", String(active));
          });
          grid.querySelectorAll("[data-gallery-category]").forEach((item) => {
            const visible =
              selected === "all" ||
              item.dataset.galleryCategory === selected;
            item.hidden = !visible;
            visibleCount += Number(visible);
          });
          if (empty) {
            empty.hidden = visibleCount > 0;
          }
        });
    });
  };

  const renderReviews = (container, reviews) => {
    container.innerHTML = reviews
      .map((review) => `
        <figure class="review-card">
          <div class="review-stars" aria-label="${review.rating} out of 5 stars">
            ${"★★★★★".split("").map((_, index) => index < review.rating ? "★" : "☆").join("")}
          </div>
          <blockquote>“${escapeHtml(review.message)}”</blockquote>
          <figcaption>
            <span class="review-avatar" aria-hidden="true">${escapeHtml(review.customer_name.charAt(0).toUpperCase())}</span>
            <span>${escapeHtml(review.customer_name)}<small>DO’VEE CLIENT</small></span>
          </figcaption>
        </figure>`).join("");
  };

  const populateServiceOptions = (select, services) => {
    const selected = new URLSearchParams(window.location.search).get("service");
    select.innerHTML = `
      <option value="" disabled selected>Choose your nail care or treatment</option>
      ${services.map((service) => `<option value="${service.id}" ${selected === String(service.id) ? "selected" : ""}>${escapeHtml(service.name)}</option>`).join("")}`;
  };

  const load = async () => {
    try {
      const settings = (await fetchCollection("business-settings"))[0];
      if (settings) {
        applySettings(settings);
      }

      const needsServices =
        document.querySelector("[data-api-services]") ||
        document.querySelector("[data-api-service-options]");
      if (needsServices) {
        const [categories, services] = await Promise.all([
          fetchCollection("categories"),
          fetchCollection("services"),
        ]);
        document.querySelectorAll("[data-api-services]").forEach((container) => {
          if (container.dataset.apiServices === "prices") {
            renderPrices(container, categories, services);
          } else {
            renderHomeServices(container, categories, services);
          }
        });
        document.querySelectorAll("[data-api-service-options]").forEach((select) =>
          populateServiceOptions(select, services),
        );
      }

      const galleryContainer = document.querySelector("[data-api-gallery]");
      if (galleryContainer) {
        const gallery = await fetchCollection("gallery");
        renderGallery(
          galleryContainer,
          gallery,
          galleryContainer.dataset.galleryLimit
            ? Number(galleryContainer.dataset.galleryLimit)
            : undefined,
        );
        setupGalleryFilters();
      }

      const reviewContainer = document.querySelector("[data-api-reviews]");
      if (reviewContainer) {
        renderReviews(reviewContainer, await fetchCollection("reviews"));
      }
    } catch (error) {
      console.error("DO’VEE API content could not be loaded.", error);
    }
  };

  document.addEventListener("DOMContentLoaded", load);
})();
