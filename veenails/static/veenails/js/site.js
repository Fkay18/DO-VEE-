// Shared preferences and page-wide state.
const prefersReducedMotion = window.matchMedia(
  "(prefers-reduced-motion: reduce)",
).matches;

const progressBar = document.querySelector(".scroll-progress");
let scrollUpdateScheduled = false;

// Theme preference and accessible control state.
const themeToggle = document.querySelector("[data-theme-toggle]");
const themeColor = document.querySelector('meta[name="theme-color"]');

if (themeToggle) {
  const updateThemeControl = () => {
    const isDark = document.documentElement.dataset.theme === "dark";
    const nextThemeLabel = isDark ? "Switch to light mode" : "Switch to dark mode";

    themeToggle.setAttribute("aria-label", nextThemeLabel);
    themeToggle.setAttribute("title", nextThemeLabel);
    themeColor?.setAttribute("content", isDark ? "#11131b" : "#171fc5");
  };

  updateThemeControl();
  themeToggle.addEventListener("click", () => {
    const nextTheme =
      document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = nextTheme;
    updateThemeControl();

    try {
      localStorage.setItem("dovee-theme", nextTheme);
    } catch (error) {
      console.error("DO’VEE could not save the theme preference.", error);
    }
  });
}

const navToggle = document.querySelector("[data-nav-toggle]");
const siteNav = document.querySelector("#site-nav-menu");

// Responsive navigation and keyboard dismissal.
if (navToggle && siteNav) {
  const closeNavigation = () => {
    navToggle.setAttribute("aria-expanded", "false");
    navToggle.setAttribute("aria-label", "Open navigation menu");
    siteNav.classList.remove("is-open");
  };

  navToggle.addEventListener("click", () => {
    const isOpen = navToggle.getAttribute("aria-expanded") !== "true";
    navToggle.setAttribute("aria-expanded", String(isOpen));
    navToggle.setAttribute(
      "aria-label",
      isOpen ? "Close navigation menu" : "Open navigation menu",
    );
    siteNav.classList.toggle("is-open", isOpen);
  });

  siteNav.addEventListener("click", (event) => {
    if (event.target instanceof Element && event.target.closest("a")) {
      closeNavigation();
    }
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeNavigation();
    }
  });

  document.addEventListener("click", (event) => {
    if (
      event.target instanceof Node &&
      !siteNav.contains(event.target) &&
      !navToggle.contains(event.target)
    ) {
      closeNavigation();
    }
  });

  window.addEventListener("resize", () => {
    if (window.innerWidth > 1100) {
      closeNavigation();
    }
  });
}

// Send valid booking and contact form details directly to the studio on WhatsApp.
document.querySelectorAll("[data-whatsapp-form]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (!(form instanceof HTMLFormElement)) {
      return;
    }

    const whatsappUrl = form.dataset.whatsappUrl;
    const intro = form.dataset.whatsappIntro;
    if (!whatsappUrl || !intro) {
      return;
    }

    const details = Array.from(new FormData(form).entries())
      .filter(
        ([name, value]) =>
          name !== "csrfmiddlewaretoken" &&
          name !== "form_type" &&
          typeof value === "string" &&
          value.trim(),
      )
      .map(([name, value]) => {
        const control = form.elements.namedItem(name);
        const label =
          control instanceof HTMLInputElement ||
          control instanceof HTMLSelectElement ||
          control instanceof HTMLTextAreaElement
            ? control.labels?.[0]?.textContent.trim().replace(/:\s*$/, "") ||
              name
            : name;
        const detail =
          control instanceof HTMLSelectElement
            ? control.selectedOptions[0]?.textContent.trim() || value
            : value;
        return `${label}: ${detail}`;
      });

    try {
      const destination = new URL(whatsappUrl);
      destination.searchParams.set(
        "text",
        [intro, ...details].join("\n"),
      );
      event.preventDefault();
      window.location.assign(destination.toString());
    } catch (error) {
      console.error("Could not prepare the WhatsApp message.", error);
    }
  });
});

// Show the extra address field only for home-service appointments.
document.querySelectorAll("[data-appointment-location]").forEach((locationField) => {
  if (!(locationField instanceof HTMLSelectElement)) {
    return;
  }

  const form = locationField.closest("form");
  const addressField = form?.querySelector("[data-home-address-field]");
  const addressInput = addressField?.querySelector("input");
  const studioAddressNote = form?.querySelector("[data-studio-address-note]");
  if (
    !(addressField instanceof HTMLElement) ||
    !(addressInput instanceof HTMLInputElement) ||
    !(studioAddressNote instanceof HTMLElement)
  ) {
    console.error("Appointment location details could not be initialized.");
    return;
  }

  const updateAddressField = () => {
    const isHomeService = locationField.value === "home";
    addressField.hidden = !isHomeService;
    addressInput.required = isHomeService;
    studioAddressNote.hidden = isHomeService;
  };

  locationField.addEventListener("change", updateAddressField);
  updateAddressField();
});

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

const heroCarousel = document.querySelector("[data-hero-carousel]");

// Accessible homepage hero carousel with reduced-motion support.
if (heroCarousel) {
  const heroSlides = Array.from(
    heroCarousel.querySelectorAll("[data-hero-slide]"),
  );
  const heroControls = Array.from(
    heroCarousel.querySelectorAll("[data-hero-slide-to]"),
  );

  if (heroSlides.length > 1 && heroControls.length === heroSlides.length) {
    let activeHeroSlide = Math.max(
      heroSlides.findIndex((slide) => slide.classList.contains("is-active")),
      0,
    );
    let rotationTimer;

    const showHeroSlide = (index) => {
      activeHeroSlide = index;
      heroSlides.forEach((slide, slideIndex) => {
        slide.classList.toggle("is-active", slideIndex === activeHeroSlide);
      });
      heroControls.forEach((control, controlIndex) => {
        const isActive = controlIndex === activeHeroSlide;
        control.classList.toggle("is-active", isActive);
        control.setAttribute("aria-pressed", String(isActive));
      });
    };

    const startHeroRotation = () => {
      window.clearInterval(rotationTimer);
      if (prefersReducedMotion || document.hidden) {
        return;
      }

      rotationTimer = window.setInterval(() => {
        showHeroSlide((activeHeroSlide + 1) % heroSlides.length);
      }, 5000);
    };

    heroControls.forEach((control, index) => {
      control.addEventListener("click", () => {
        showHeroSlide(index);
        startHeroRotation();
      });
    });

    document.addEventListener("visibilitychange", startHeroRotation);
    startHeroRotation();
  }
}

// Start Pinterest nail videos when visible and pause them when scrolled away.
const pinterestVideoCards = document.querySelectorAll(".pinterest-video-card");

if (pinterestVideoCards.length) {
  const visiblePinterestCards = new WeakSet();

  const playPinterestVideo = (card) => {
    const video = card.querySelector("video");
    if (!video || !video.paused) {
      return;
    }

    video.muted = true;
    video.playsInline = true;
    video.play().catch((error) => {
      if (error.name !== "NotAllowedError" && error.name !== "AbortError") {
        console.error("Pinterest video could not autoplay.", error);
      }
    });
  };

  const pausePinterestVideo = (card) => {
    card.querySelector("video")?.pause();
  };

  if ("IntersectionObserver" in window) {
    const videoVisibilityObserver = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            visiblePinterestCards.add(entry.target);
            playPinterestVideo(entry.target);
          } else {
            visiblePinterestCards.delete(entry.target);
            pausePinterestVideo(entry.target);
          }
        });
      },
      { threshold: 0.05 },
    );

    const videoEmbedObserver = new MutationObserver((entries) => {
      entries.forEach((entry) => {
        const card = entry.target.closest(".pinterest-video-card");
        if (card && visiblePinterestCards.has(card)) {
          playPinterestVideo(card);
        }
      });
    });

    pinterestVideoCards.forEach((card) => {
      videoVisibilityObserver.observe(card);
      videoEmbedObserver.observe(card, { childList: true, subtree: true });
    });
  }

  pinterestVideoCards.forEach((card) => {
    card.addEventListener("pointerover", (event) => {
      if (event.pointerType === "mouse" && !card.contains(event.relatedTarget)) {
        playPinterestVideo(card);
      }
    });

    card.addEventListener("focusin", () => {
      playPinterestVideo(card);
    });
  });
}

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
