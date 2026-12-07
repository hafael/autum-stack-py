import { SUPPORTED_LOCALES, TRANSLATIONS } from "./i18n.js";

// Locale management (en, pt-BR, es)
const langSelect = document.getElementById("lang-select");
const metaDesc = document.querySelector('meta[name="description"]');
const ogTitle = document.querySelector('meta[property="og:title"]');
const ogDesc = document.querySelector('meta[property="og:description"]');
const ogLocale = document.querySelector('meta[property="og:locale"]');
const twitterTitle = document.querySelector('meta[name="twitter:title"]');
const twitterDesc = document.querySelector('meta[name="twitter:description"]');
const OG_LOCALES = { en: "en_US", "pt-BR": "pt_BR", es: "es_ES" };

function detectInitialLocale() {
  const urlLang = new URLSearchParams(window.location.search).get("lang");
  if (urlLang && SUPPORTED_LOCALES.includes(urlLang)) return urlLang;

  try {
    const saved = localStorage.getItem("docs-locale");
    if (saved && SUPPORTED_LOCALES.includes(saved)) return saved;
  } catch (_) {}

  const browserLang = (navigator.language || "en").toLowerCase();
  if (browserLang.startsWith("pt")) return "pt-BR";
  if (browserLang.startsWith("es")) return "es";
  return "en";
}

let currentLocale = detectInitialLocale();

function t(key) {
  return TRANSLATIONS[currentLocale]?.[key] ?? TRANSLATIONS.en[key] ?? key;
}

function applyTranslations(locale) {
  currentLocale = SUPPORTED_LOCALES.includes(locale) ? locale : "en";
  document.documentElement.lang = currentLocale;
  if (langSelect) langSelect.value = currentLocale;

  const title = t("meta.title");
  const desc = t("meta.description");
  document.title = title;
  if (metaDesc) metaDesc.setAttribute("content", desc);
  if (ogTitle) ogTitle.setAttribute("content", title);
  if (ogDesc) ogDesc.setAttribute("content", desc);
  if (ogLocale) ogLocale.setAttribute("content", OG_LOCALES[currentLocale] || "en_US");
  if (twitterTitle) twitterTitle.setAttribute("content", title);
  if (twitterDesc) twitterDesc.setAttribute("content", desc);

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (key) el.textContent = t(key);
  });

  document.querySelectorAll("[data-i18n-html]").forEach((el) => {
    const key = el.getAttribute("data-i18n-html");
    if (key) el.innerHTML = t(key);
  });

  document.querySelectorAll(".copy-btn").forEach((btn) => {
    btn.textContent = t("ui.copy");
  });

  updateThemeLabel();
}

langSelect?.addEventListener("change", (e) => {
  const nextLocale = e.target.value;
  try {
    localStorage.setItem("docs-locale", nextLocale);
  } catch (_) {}
  applyTranslations(nextLocale);
});

// Theme switcher (System -> Light -> Dark)
const themeMeta = document.querySelector('meta[name="color-scheme"]');
const themeToggle = document.getElementById("theme-toggle");
const themeLabel = document.getElementById("theme-label");

const THEME_CYCLE = ["light dark", "light", "dark"];
const THEME_KEYS = {
  "light dark": "ui.theme.system",
  light: "ui.theme.light",
  dark: "ui.theme.dark",
};

function updateThemeLabel() {
  if (!themeLabel) return;
  const current = themeMeta?.content || "light dark";
  themeLabel.textContent = t(THEME_KEYS[current] || "ui.theme.system");
}

function applyTheme(value, persist = false) {
  if (!themeMeta) return;
  themeMeta.content = value;
  updateThemeLabel();
  if (persist) {
    try {
      if (value === "light dark") {
        localStorage.removeItem("color-scheme");
      } else {
        localStorage.setItem("color-scheme", value);
      }
    } catch (_) {}
  }
}

applyTheme(themeMeta?.content || "light dark", false);

themeToggle?.addEventListener("click", () => {
  const current = themeMeta?.content || "light dark";
  const nextIdx = (THEME_CYCLE.indexOf(current) + 1) % THEME_CYCLE.length;
  applyTheme(THEME_CYCLE[nextIdx], true);
});

window.addEventListener("storage", (e) => {
  if (e.key === "color-scheme") {
    applyTheme(e.newValue || "light dark", false);
  } else if (e.key === "docs-locale" && e.newValue) {
    applyTranslations(e.newValue);
  }
});

// Mobile sidebar drawer
const sidebarToggle = document.getElementById("sidebar-toggle");
const sidebar = document.getElementById("docs-sidebar");
const backdrop = document.getElementById("sidebar-backdrop");

function setSidebarOpen(open) {
  if (!sidebar || !sidebarToggle || !backdrop) return;
  sidebar.classList.toggle("open", open);
  document.body.classList.toggle("sidebar-open", open);
  sidebarToggle.setAttribute("aria-expanded", String(open));
  backdrop.hidden = !open;
}

sidebarToggle?.addEventListener("click", () => {
  setSidebarOpen(!sidebar?.classList.contains("open"));
});

backdrop?.addEventListener("click", () => setSidebarOpen(false));
sidebar?.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => setSidebarOpen(false));
});

// Scrollspy (native scroll-target-group + IntersectionObserver fallback)
const navLinks = Array.from(document.querySelectorAll(".sidebar-nav a"));
const sections = Array.from(document.querySelectorAll("main .doc-section"));

if (CSS.supports("scroll-target-group: auto")) {
  const syncAriaCurrent = () => {
    const current = document.querySelector(".sidebar-nav a:target-current");
    navLinks.forEach((link) => {
      link.setAttribute("aria-current", link === current ? "true" : "false");
    });
  };
  syncAriaCurrent();
  document.addEventListener("scrollend", syncAriaCurrent);
} else if (sections.length && navLinks.length) {
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          const id = entry.target.getAttribute("id");
          navLinks.forEach((link) => {
            const active = link.getAttribute("href") === `#${id}`;
            link.classList.toggle("target-current", active);
            link.setAttribute("aria-current", String(active));
          });
        }
      }
    },
    { rootMargin: "-30% 0px -60% 0px", threshold: 0 }
  );
  sections.forEach((section) => observer.observe(section));
}

// Accessible Tabs
document.querySelectorAll("[data-tabs]").forEach((tabGroup) => {
  const tabs = Array.from(tabGroup.querySelectorAll('[role="tab"]'));
  const panels = Array.from(tabGroup.querySelectorAll('[role="tabpanel"]'));

  function activateTab(tab) {
    tabs.forEach((t) => {
      const selected = t === tab;
      t.setAttribute("aria-selected", String(selected));
      t.tabIndex = selected ? 0 : -1;
    });
    panels.forEach((p) => {
      p.hidden = p.id !== tab.getAttribute("aria-controls");
    });
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateTab(tab));
    tab.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") {
        e.preventDefault();
        const next = tabs[(index + 1) % tabs.length];
        next.focus();
        activateTab(next);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        const prev = tabs[(index - 1 + tabs.length) % tabs.length];
        prev.focus();
        activateTab(prev);
      }
    });
  });
});

// Copy-to-clipboard buttons for code blocks
document.querySelectorAll("pre.code-block").forEach((pre) => {
  const wrapper = document.createElement("div");
  wrapper.className = "code-wrap";
  pre.parentNode?.insertBefore(wrapper, pre);
  wrapper.appendChild(pre);

  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "copy-btn";
  btn.textContent = t("ui.copy");
  btn.setAttribute("aria-label", "Copy code");

  btn.addEventListener("click", async () => {
    const code = pre.querySelector("code")?.textContent || pre.textContent || "";
    try {
      await navigator.clipboard.writeText(code.trim());
      btn.textContent = t("ui.copied");
      setTimeout(() => {
        btn.textContent = t("ui.copy");
      }, 1600);
    } catch (_) {
      btn.textContent = t("ui.copyError");
    }
  });

  wrapper.appendChild(btn);
});

// Apply initial translations on load
applyTranslations(currentLocale);
