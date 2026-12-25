import { BILLING_NOTES, computePlanView } from "./pricing.js";
import { validateDemoForm } from "./validation.js";

const params = new URLSearchParams(window.location.search);
const root = document.documentElement;

/* ---------- 主题（浅色 / 深色） ---------- */
const THEME_KEY = "cx-theme";
const themeToggle = document.querySelector(".theme-toggle");

function readStoredTheme() {
  try {
    return window.localStorage.getItem(THEME_KEY);
  } catch (error) {
    return null;
  }
}

function storeTheme(theme) {
  try {
    window.localStorage.setItem(THEME_KEY, theme);
  } catch (error) {
    /* 隐私模式下忽略 */
  }
}

function applyTheme(theme) {
  root.dataset.theme = theme;
  if (themeToggle) {
    const isDark = theme === "dark";
    themeToggle.setAttribute("aria-pressed", String(isDark));
    themeToggle.setAttribute("aria-label", isDark ? "切换浅色模式" : "切换深色模式");
  }
}

function initTheme() {
  const fromUrl = params.get("theme");
  let theme = fromUrl === "dark" || fromUrl === "light" ? fromUrl : readStoredTheme();
  if (theme !== "dark" && theme !== "light") {
    const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    theme = prefersDark ? "dark" : "light";
  }
  applyTheme(theme);

  if (themeToggle) {
    themeToggle.addEventListener("click", function () {
      const next = root.dataset.theme === "dark" ? "light" : "dark";
      applyTheme(next);
      storeTheme(next);
    });
  }
}

/* ---------- 计费周期切换 ---------- */
const billingGroup = document.querySelector(".billing");
const billingOptions = Array.from(document.querySelectorAll("[data-billing-option]"));
const billingNote = document.getElementById("billing-note");
const plans = Array.from(document.querySelectorAll("[data-plan]"));

function setBilling(billing) {
  const mode = billing === "annual" ? "annual" : "monthly";

  if (billingGroup) {
    billingGroup.dataset.billing = mode;
  }
  billingOptions.forEach(function (option) {
    option.setAttribute("aria-pressed", String(option.dataset.billingOption === mode));
  });
  if (billingNote) {
    billingNote.textContent = BILLING_NOTES[mode];
  }

  plans.forEach(function (plan) {
    const amountEl = plan.querySelector(".plan__amount");
    const noteEl = plan.querySelector(".plan__billing");
    if (!amountEl) {
      return;
    }
    const monthly = Number(amountEl.dataset.priceMonthly || 0);
    const view = computePlanView(monthly, mode);
    amountEl.textContent = String(view.amount);
    if (noteEl) {
      noteEl.textContent = view.note;
    }
  });
}

function initBilling() {
  billingOptions.forEach(function (option) {
    option.addEventListener("click", function () {
      setBilling(option.dataset.billingOption);
    });
  });
  setBilling(params.get("billing") === "annual" ? "annual" : "monthly");
}

/* ---------- FAQ 手风琴 ---------- */
const faqItems = Array.from(document.querySelectorAll("[data-faq] .faq__item"));

function openFaq(index) {
  faqItems.forEach(function (item, itemIndex) {
    const trigger = item.querySelector(".faq__trigger");
    const panel = item.querySelector(".faq__panel");
    const isOpen = itemIndex === index;
    if (trigger && panel) {
      trigger.setAttribute("aria-expanded", String(isOpen));
      panel.hidden = !isOpen;
    }
  });
}

function initFaq() {
  const triggers = faqItems.map(function (item) {
    return item.querySelector(".faq__trigger");
  });

  triggers.forEach(function (trigger, index) {
    if (!trigger) {
      return;
    }
    trigger.addEventListener("click", function () {
      const isOpen = trigger.getAttribute("aria-expanded") === "true";
      openFaq(isOpen ? -1 : index);
    });

    trigger.addEventListener("keydown", function (event) {
      let nextIndex = null;
      if (event.key === "ArrowDown") {
        nextIndex = (index + 1) % triggers.length;
      } else if (event.key === "ArrowUp") {
        nextIndex = (index - 1 + triggers.length) % triggers.length;
      } else if (event.key === "Home") {
        nextIndex = 0;
      } else if (event.key === "End") {
        nextIndex = triggers.length - 1;
      }
      if (nextIndex !== null) {
        event.preventDefault();
        triggers[nextIndex].focus();
      }
    });
  });

  if (params.has("faq")) {
    const requested = Number(params.get("faq"));
    if (Number.isInteger(requested) && requested >= 1 && requested <= faqItems.length) {
      openFaq(requested - 1);
    } else {
      openFaq(-1);
    }
  } else {
    openFaq(0);
  }
}

/* ---------- 预约表单校验 ---------- */
const form = document.getElementById("demo-form");
const statusEl = document.getElementById("form-status");

const fields = {
  name: {
    input: document.getElementById("name"),
    error: document.getElementById("name-error")
  },
  email: {
    input: document.getElementById("email"),
    error: document.getElementById("email-error")
  },
  teamSize: {
    input: document.getElementById("team-size"),
    error: document.getElementById("team-size-error")
  }
};

function readForm() {
  return {
    name: fields.name.input ? fields.name.input.value : "",
    email: fields.email.input ? fields.email.input.value : "",
    teamSize: fields.teamSize.input ? fields.teamSize.input.value : ""
  };
}

function paintErrors(errors) {
  Object.keys(fields).forEach(function (key) {
    const field = fields[key];
    if (!field.input || !field.error) {
      return;
    }
    const message = errors[key];
    field.error.hidden = !message;
    if (message) {
      field.input.setAttribute("aria-invalid", "true");
    } else {
      field.input.removeAttribute("aria-invalid");
    }
  });
}

function validateAndPaint(options) {
  const result = validateDemoForm(readForm());
  paintErrors(result.errors);
  return result;
}

function initForm() {
  if (!form) {
    return;
  }

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    if (statusEl) {
      statusEl.hidden = true;
    }
    const result = validateAndPaint();
    if (!result.valid) {
      const firstKey = Object.keys(fields).find(function (key) {
        return Boolean(result.errors[key]);
      });
      const firstInput = firstKey && fields[firstKey].input;
      if (firstInput) {
        firstInput.focus();
      }
      return;
    }
    form.reset();
    if (statusEl) {
      statusEl.hidden = false;
    }
  });

  Object.keys(fields).forEach(function (key) {
    const field = fields[key];
    if (!field.input) {
      return;
    }
    const refresh = function () {
      if (field.input.getAttribute("aria-invalid") === "true") {
        validateAndPaint();
      }
      if (statusEl && !statusEl.hidden) {
        statusEl.hidden = true;
      }
    };
    field.input.addEventListener("input", refresh);
    field.input.addEventListener("change", refresh);
  });

  if (params.get("form") === "errors") {
    if (fields.email.input) {
      fields.email.input.value = "chen@";
    }
    validateAndPaint();
  }
}

/* ---------- 移动端菜单 ---------- */
const navToggle = document.querySelector(".nav-toggle");
const mobileMenu = document.getElementById("mobile-menu");

function setMenu(open) {
  if (!navToggle || !mobileMenu) {
    return;
  }
  mobileMenu.hidden = !open;
  navToggle.setAttribute("aria-expanded", String(open));
  navToggle.setAttribute("aria-label", open ? "关闭导航菜单" : "打开导航菜单");
}

function initMenu() {
  if (!navToggle || !mobileMenu) {
    return;
  }
  navToggle.addEventListener("click", function () {
    setMenu(mobileMenu.hidden);
  });
  mobileMenu.querySelectorAll("a").forEach(function (link) {
    link.addEventListener("click", function () {
      setMenu(false);
    });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !mobileMenu.hidden) {
      setMenu(false);
      navToggle.focus();
    }
  });
  if (window.matchMedia) {
    const desktop = window.matchMedia("(min-width: 1024px)");
    const closeOnDesktop = function (event) {
      if (event.matches) {
        setMenu(false);
      }
    };
    if (desktop.addEventListener) {
      desktop.addEventListener("change", closeOnDesktop);
    }
  }
}

initTheme();
initBilling();
initFaq();
initForm();
initMenu();
