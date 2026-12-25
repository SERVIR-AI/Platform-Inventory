/* Food Security and NRM pictures: choose a status to pick out its parts. */
for (const board of document.querySelectorAll(".fs-board")) {
  const buttons = [...board.parentElement.querySelectorAll(".fs-key button")];
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const state = button.getAttribute("aria-pressed") === "true" ? "" : button.dataset.f;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.f === state)));
      board.toggleAttribute("data-on", state !== "");
      board.querySelectorAll("[data-s]").forEach((el) => el.classList.toggle("on", el.dataset.s === state));
    });
  }
}
