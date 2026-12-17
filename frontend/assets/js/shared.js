(() => {
  try {
    const savedTheme = localStorage.getItem("dovee-theme");
    document.documentElement.dataset.theme =
      savedTheme === "light" || savedTheme === "dark"
        ? savedTheme
        : window.matchMedia("(prefers-color-scheme: dark)").matches
          ? "dark"
          : "light";
  } catch (_) {}

  const page = document.body.dataset.page;
  const header = document.querySelector("[data-site-header]");
  const footer = document.querySelector("[data-site-footer]");

  if (header) {
    header.innerHTML = `
      <header class="site-header">
        <a class="brand" href="index.html" aria-label="DO’VEE home">
          <span class="brand-mark" aria-hidden="true">D</span>
          <span class="brand-name">
            <span data-api-text="business_name">DO’VEE</span>
            <small>NAIL STUDIO</small>
          </span>
        </a>
        <nav class="site-nav" id="site-nav-menu" aria-label="Main navigation">
          <a href="index.html#services">Nail care</a>
          <a href="about.html" ${page === "about" ? 'aria-current="page"' : ""}>Our story</a>
          <a href="gallery.html" ${page === "gallery" ? 'aria-current="page"' : ""}>Our work</a>
          <a href="prices.html" ${page === "prices" ? 'aria-current="page"' : ""}>Price guide</a>
          <a href="contact.html" ${page === "contact" ? 'aria-current="page"' : ""}>Contact</a>
          <a class="nav-booking" href="index.html#book">Book a visit <span aria-hidden="true">↗</span></a>
        </nav>
        <div class="header-actions">
          <button class="theme-toggle" type="button" data-theme-toggle aria-label="Switch to dark mode" title="Switch to dark mode">
            <svg class="theme-toggle-icon theme-toggle-icon--moon" aria-hidden="true" viewBox="0 0 24 24"><path d="M20.2 15.6A8.5 8.5 0 0 1 8.4 3.8 8.6 8.6 0 1 0 20.2 15.6Z"></path></svg>
            <svg class="theme-toggle-icon theme-toggle-icon--sun" aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"></path></svg>
          </button>
          <button class="nav-toggle" type="button" data-nav-toggle aria-label="Open navigation menu" aria-expanded="false" aria-controls="site-nav-menu">
            <span></span><span></span><span></span>
          </button>
        </div>
      </header>`;
  }

  if (footer) {
    footer.innerHTML = `
      <footer class="site-footer">
        <div class="footer-main">
          <a class="brand footer-brand" href="index.html">
            <span class="brand-mark" aria-hidden="true">D</span>
            <span class="brand-name"><span data-api-text="business_name">DO’VEE</span><small>NAIL STUDIO</small></span>
          </a>
          <p class="footer-tagline" data-api-text="tagline">Creating the uniqueness in beauty.</p>
          <a class="back-to-top" href="#top">BACK TO TOP ↑</a>
        </div>
        <div class="footer-bottom">
          <p class="copyright">© ${new Date().getFullYear()} <span data-api-text="business_name">DO’VEE</span>. All rights reserved.</p>
          <div class="footer-socials" aria-label="Social media links">
            <a data-api-href="instagram_url" href="https://www.instagram.com/official_doveenails_/">Instagram <span aria-hidden="true">↗</span></a>
            <a data-api-href="tiktok_url" href="https://www.tiktok.com/@do%27veenails">TikTok <span aria-hidden="true">↗</span></a>
            <a data-api-href="whatsapp_url" href="https://wa.me/2348068548832">WhatsApp <span aria-hidden="true">↗</span></a>
          </div>
          <p class="designer-credit">Designed by <span>Fkay_18</span></p>
        </div>
      </footer>`;
  }
})();
