// Scroll reveal animations and staggered content
const prefersReducedMotion = window.matchMedia(
  "(prefers-reduced-motion: reduce)",
).matches;

const themeStorageKey = "do-vee-theme";
const themeToggle = document.querySelector("[data-theme-toggle]");
const themeIcon = document.querySelector("[data-theme-icon]");
const themeLabel = document.querySelector("[data-theme-label]");
const themeColorMeta = document.querySelector('meta[name="theme-color"]');

const applyTheme = (theme) => {
  const isDark = theme === "dark";
  document.documentElement.dataset.theme = isDark ? "dark" : "light";

  if (themeToggle) {
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeToggle.setAttribute(
      "aria-label",
      `Switch to ${isDark ? "light" : "dark"} mode`,
    );
  }

  if (themeIcon) {
    themeIcon.textContent = isDark ? "☀" : "☾";
  }

  if (themeLabel) {
    themeLabel.textContent = isDark ? "Light mode" : "Dark mode";
  }

  if (themeColorMeta) {
    themeColorMeta.setAttribute(
      "content",
      isDark ? "#11121a" : "#ffffff",
    );
  }
};

applyTheme(localStorage.getItem(themeStorageKey) === "dark" ? "dark" : "light");

if (themeToggle) {
  themeToggle.addEventListener("click", () => {
    const nextTheme =
      document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(nextTheme);
    localStorage.setItem(themeStorageKey, nextTheme);
  });
}
document.documentElement.classList.add("theme-enhanced");

const siteHeader = document.querySelector(".site-header");
const navToggle = document.querySelector("[data-nav-toggle]");
const primaryNavigation = document.querySelector("#primary-navigation");
const navLabel = document.querySelector("[data-nav-label]");

if (siteHeader && navToggle && primaryNavigation) {
  const setNavigationOpen = (isOpen) => {
    navToggle.setAttribute("aria-expanded", String(isOpen));
    navToggle.setAttribute(
      "aria-label",
      isOpen ? "Close navigation menu" : "Open navigation menu",
    );
    navToggle.classList.toggle("is-open", isOpen);
    primaryNavigation.classList.toggle("is-open", isOpen);

    if (navLabel) {
      navLabel.textContent = isOpen ? "Close" : "Menu";
    }
  };

  navToggle.addEventListener("click", () => {
    setNavigationOpen(navToggle.getAttribute("aria-expanded") !== "true");
  });

  primaryNavigation.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("a")) {
      setNavigationOpen(false);
    }
  });

  document.addEventListener("click", (event) => {
    if (
      navToggle.getAttribute("aria-expanded") === "true" &&
      event.target instanceof Node &&
      !siteHeader.contains(event.target)
    ) {
      setNavigationOpen(false);
    }
  });

  document.addEventListener("keydown", (event) => {
    if (
      event.key === "Escape" &&
      navToggle.getAttribute("aria-expanded") === "true"
    ) {
      setNavigationOpen(false);
      navToggle.focus();
    }
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 1024) {
      setNavigationOpen(false);
    }
  });

  document.documentElement.classList.add("menu-enhanced");
}

const progressBar = document.querySelector(".scroll-progress");
let scrollUpdateScheduled = false;

// Keep the cobalt progress indicator in sync without updating on every scroll event.
const updateScrollProgress = () => {
  if (!progressBar) {
    return;
  }

  const scrollableHeight =
    document.documentElement.scrollHeight - window.innerHeight;
  const progress =
    scrollableHeight > 0 ? window.scrollY / scrollableHeight : 0;

  progressBar.style.transform = `scaleX(${Math.min(progress, 1)})`;
  scrollUpdateScheduled = false;
};

window.addEventListener(
  "scroll",
  () => {
    if (!scrollUpdateScheduled) {
      window.requestAnimationFrame(updateScrollProgress);
      scrollUpdateScheduled = true;
    }
  },
  { passive: true },
);
window.addEventListener("resize", updateScrollProgress);
updateScrollProgress();

// Filter gallery designs by their Admin-assigned category.
const galleryFilterButtons = document.querySelectorAll("[data-gallery-filter]");
const galleryItems = document.querySelectorAll("[data-gallery-category]");
const galleryFilterEmpty = document.querySelector(".gallery-filter-empty");
const galleryGrid = document.querySelector(".gallery-page-grid");

if (galleryFilterButtons.length && galleryGrid) {
  galleryFilterButtons.forEach((button) => {
    button.addEventListener("click", () => {
      const selectedCategory = button.dataset.galleryFilter;
      let visibleItems = 0;

      galleryFilterButtons.forEach((filterButton) => {
        const isSelected = filterButton === button;
        filterButton.classList.toggle("is-active", isSelected);
        filterButton.setAttribute("aria-pressed", String(isSelected));
      });

      galleryItems.forEach((item) => {
        const isVisible =
          selectedCategory === "all" ||
          item.dataset.galleryCategory === selectedCategory;
        item.hidden = !isVisible;
        visibleItems += Number(isVisible);
      });

      galleryGrid.classList.toggle("is-filtered", selectedCategory !== "all");

      if (galleryFilterEmpty) {
        galleryFilterEmpty.hidden = visibleItems > 0;
      }
    });
  });
}

if (!prefersReducedMotion) {
  // Add pointer-driven depth on devices with a precise pointer.
  const hero = document.querySelector(".hero");
  const heroImage = document.querySelector(".hero-image-wrap");
  const supportsHover = window.matchMedia("(hover: hover) and (pointer: fine)");

  if (hero && heroImage && supportsHover.matches) {
    hero.addEventListener("pointermove", (event) => {
      const bounds = hero.getBoundingClientRect();
      const offsetX = (event.clientX - bounds.left) / bounds.width - 0.5;
      const offsetY = (event.clientY - bounds.top) / bounds.height - 0.5;

      hero.style.setProperty("--ambient-x", `${offsetX * -28}px`);
      hero.style.setProperty("--ambient-y", `${offsetY * -22}px`);
      heroImage.style.setProperty("--image-shift-x", `${offsetX * -9}px`);
      heroImage.style.setProperty("--image-shift-y", `${offsetY * -9}px`);
    });

    hero.addEventListener("pointerleave", () => {
      hero.style.setProperty("--ambient-x", "0px");
      hero.style.setProperty("--ambient-y", "0px");
      heroImage.style.setProperty("--image-shift-x", "0px");
      heroImage.style.setProperty("--image-shift-y", "0px");
    });
  }
}

// Reveal sections as they enter the viewport.
if (!prefersReducedMotion && "IntersectionObserver" in window) {
  const revealTargets = document.querySelectorAll(
    [
      ".page-hero",
      ".studio-intro",
      ".services-section .section-heading",
      ".service-showcase-card",
      ".about-story-image",
      ".about-story-copy",
      ".value-card",
      ".booking-image",
      ".booking-content",
      ".gallery-section .section-heading",
      ".gallery-item",
      ".gallery-page-heading",
      ".gallery-page-item",
      ".reviews-heading",
      ".review-card",
      ".reviews-empty",
      ".contact-details",
      ".contact-form-panel",
      ".contact-page-details",
      ".contact-page-form",
      ".contact-booking-prompt",
      ".home-contact-cta",
    ].join(", "),
  );

  const revealObserver = new IntersectionObserver(
    (entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-visible");
          observer.unobserve(entry.target);
        }
      });
    },
    {
      rootMargin: "0px 0px -48px 0px",
      threshold: 0.16,
    },
  );

  document.documentElement.classList.add("motion-enabled");

  revealTargets.forEach((element) => {
    element.classList.add("reveal-on-scroll");
    revealObserver.observe(element);
  });
}
