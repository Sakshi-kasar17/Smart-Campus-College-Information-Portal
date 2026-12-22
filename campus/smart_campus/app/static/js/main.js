/* ============================================================================
   SMART CAMPUS — Client Interactions (Theme, Reveal, Gallery, Confirmations)
   ============================================================================ */

document.addEventListener("DOMContentLoaded", () => {
  // 1. Dark / Light Theme Persistence
  const htmlEl = document.documentElement;
  const themeBtn = document.getElementById("themeToggleBtn");
  const themeIcon = document.getElementById("themeToggleIcon");

  const applyTheme = (theme) => {
    htmlEl.setAttribute("data-theme", theme);
    localStorage.setItem("sc-theme", theme);
    if (themeIcon) {
      themeIcon.className = theme === "dark" ? "bi bi-sun-fill text-warning" : "bi bi-moon-stars-fill";
    }
    document.dispatchEvent(new CustomEvent("sc-theme-change", { detail: theme }));
  };

  const savedTheme = localStorage.getItem("sc-theme") || "light";
  applyTheme(savedTheme);

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      const next = htmlEl.getAttribute("data-theme") === "dark" ? "light" : "dark";
      applyTheme(next);
    });
  }

  // 2. Sticky Navbar Elevation
  const navbar = document.querySelector(".sc-navbar");
  if (navbar) {
    const onScroll = () => {
      navbar.classList.toggle("scrolled", window.scrollY > 24);
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // 3. Smooth Scroll Reveal
  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && revealItems.length) {
    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.1 }
    );
    revealItems.forEach((el) => observer.observe(el));
  } else {
    revealItems.forEach((el) => el.classList.add("visible"));
  }

  // 4. Confirm Dialog for Destructive Forms
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      const msg = form.getAttribute("data-confirm") || "Are you sure you want to delete this item?";
      if (!window.confirm(msg)) {
        e.preventDefault();
      }
    });
  });

  // 5. Auto-dismiss flash alerts softly after 6s
  document.querySelectorAll(".alert.auto-dismiss").forEach((alertEl) => {
    setTimeout(() => {
      if (window.bootstrap && bootstrap.Alert) {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
        bsAlert.close();
      }
    }, 6000);
  });

  // 6. Gallery Lightbox Modal
  const lbModalEl = document.getElementById("galleryLightboxModal");
  if (lbModalEl) {
    const lbImg = document.getElementById("lbImage");
    const lbTitle = document.getElementById("lbTitle");
    const lbCaption = document.getElementById("lbCaption");
    document.querySelectorAll("[data-lightbox-src]").forEach((tile) => {
      tile.addEventListener("click", () => {
        lbImg.src = tile.getAttribute("data-lightbox-src");
        lbTitle.textContent = tile.getAttribute("data-lightbox-title") || "";
        lbCaption.textContent = tile.getAttribute("data-lightbox-caption") || "";
        const modal = bootstrap.Modal.getOrCreateInstance(lbModalEl);
        modal.show();
      });
    });
  }

  // 7. Quick Demo Account Fill Buttons on Login Page
  document.querySelectorAll("[data-demo-user]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const idInput = document.getElementById("identifier");
      const pwInput = document.getElementById("password");
      if (idInput && pwInput) {
        idInput.value = btn.getAttribute("data-demo-user");
        pwInput.value = btn.getAttribute("data-demo-pass");
      }
    });
  });

  // 8. Global Search Modal Quick Filter Chip Active Toggle
  const searchModal = document.getElementById("globalSearchModal");
  if (searchModal) {
    const syncChips = () => {
      searchModal.querySelectorAll(".filter-chip").forEach((chip) => {
        const input = chip.querySelector("input[type='radio']");
        chip.classList.toggle("active", Boolean(input && input.checked));
      });
    };
    searchModal.querySelectorAll("input[type='radio']").forEach((r) => {
      r.addEventListener("change", syncChips);
    });
    syncChips();
  }
});
