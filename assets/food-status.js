/* Food Security status board: choose a status to pick out its parts. */
(() => {
  const board = document.getElementById("fs-board");
  const buttons = [...document.querySelectorAll(".fs-key button")];
  if (!board) return;
  for (const button of buttons) {
    button.addEventListener("click", () => {
      const state = button.getAttribute("aria-pressed") === "true" ? "" : button.dataset.f;
      buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.f === state)));
      board.toggleAttribute("data-on", state !== "");
      if (state) document.getElementById("fs-all").open = true;
      board.querySelectorAll("[data-s]").forEach((el) => el.classList.toggle("on", el.dataset.s === state));
    });
  }
})();
