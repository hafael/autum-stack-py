// Theme switcher (System -> Light -> Dark)
const themeMeta = document.querySelector('meta[name="color-scheme"]');
const themeToggle = document.getElementById("theme-toggle");
const themeLabel = document.getElementById("theme-label");

const THEME_CYCLE = ["light dark", "light", "dark"];
const THEME_NAMES = {
  "light dark": "Sistema",
  light: "Claro",
  dark: "Escuro",
};

function applyTheme(value, persist = false) {
  if (!themeMeta) return;
  themeMeta.content = value;
  if (themeLabel) {
    themeLabel.textContent = THEME_NAMES[value] || "Tema";
  }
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
  }
});

// Mobile sidebar drawer
const sidebarToggle = document.getElementById("sidebar-toggle");
const sidebar = document.getElementById("docs-sidebar");
const backdrop = document.getElementById("sidebar-backdrop");

function setSidebarOpen(open) {
  if (!sidebar || !sidebarToggle || !backdrop) return;
  sidebar.classList.toggle("open", open);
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
  btn.textContent = "Copiar";
  btn.setAttribute("aria-label", "Copiar código");

  btn.addEventListener("click", async () => {
    const code = pre.querySelector("code")?.textContent || pre.textContent || "";
    try {
      await navigator.clipboard.writeText(code.trim());
      btn.textContent = "Copiado!";
      setTimeout(() => {
        btn.textContent = "Copiar";
      }, 1600);
    } catch (_) {
      btn.textContent = "Erro";
    }
  });

  wrapper.appendChild(btn);
});
