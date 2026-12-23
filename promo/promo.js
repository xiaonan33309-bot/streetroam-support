{
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.querySelectorAll(".cmp").forEach((box, index) => {
    const input = box.querySelector("input");
    let touched = false;
    const set = value => box.style.setProperty("--x", value + "%");
    input.addEventListener("input", () => { touched = true; set(input.value); });
    // Dragging anywhere on the picture: iPhone's own range control only moves when its small thumb is caught.
    const follow = event => {
      const r = box.getBoundingClientRect();
      input.value = Math.max(0, Math.min(100, (event.clientX - r.left) / r.width * 100));
      touched = true;
      set(input.value);
    };
    box.addEventListener("pointerdown", event => {
      if (event.button) return;
      if (event.pointerType === "mouse") event.preventDefault();
      box.setPointerCapture(event.pointerId);
      follow(event);
    });
    box.addEventListener("pointermove", event => { if (box.hasPointerCapture(event.pointerId)) follow(event); });
    // The first picture sways once, to show that it slides.
    if (index === 0 && !still) {
      Promise.all([...box.querySelectorAll("img")].map(image => image.decode().catch(() => {}))).then(() => {
        const start = performance.now();
        const step = now => {
          if (touched) return;
          const t = Math.max(0, Math.min(1, (now - start) / 2600));
          set(50 + 26 * Math.sin(2 * Math.PI * t) * (1 - t * 0.4));
          if (t < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    }
  });
  document.querySelectorAll("a[data-l]").forEach(link => link.addEventListener("click", () => {
    try { localStorage.setItem("lang", link.dataset.l); } catch {}
  }));
  const menu = document.querySelector(".langs");
  document.addEventListener("click", event => { if (menu.open && !menu.contains(event.target)) menu.open = false; });
  document.addEventListener("keydown", event => { if (event.key === "Escape") menu.open = false; });
}
