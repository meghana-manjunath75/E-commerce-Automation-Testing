document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-password-toggle]").forEach((button) => {
    button.addEventListener("click", () => {
      const input = document.getElementById(button.dataset.passwordToggle);
      if (!input) return;
      const show = input.type === "password";
      input.type = show ? "text" : "password";
      button.textContent = show ? "Hide" : "Show";
      button.setAttribute("aria-label", `${show ? "Hide" : "Show"} password`);
    });
  });

  const menuButton = document.getElementById("react-burger-menu-btn");
  const accountMenu = document.getElementById("account-menu");
  if (menuButton && accountMenu) {
    menuButton.addEventListener("click", () => {
      const isOpen = !accountMenu.hidden;
      accountMenu.hidden = isOpen;
      menuButton.setAttribute("aria-expanded", String(!isOpen));
    });
  }

  const sortSelect = document.querySelector("[data-test='product-sort-container']");
  const filterForm = document.querySelector(".filter-form");
  const priceFilter = document.getElementById("price-filter");
  if (filterForm && priceFilter) {
    filterForm.addEventListener("submit", () => {
      if (!priceFilter.value) priceFilter.disabled = true;
    });
  }

  if (sortSelect) {
    sortSelect.addEventListener("change", () => sortSelect.form.requestSubmit());
  }
});
