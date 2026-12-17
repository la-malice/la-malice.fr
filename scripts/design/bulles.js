(() => {
  // Position horizontale, hauteur et diamètre en % de la largeur de la fenêtre.
  const scenes = {
    "#accueil": [
      [4, 78, 13],
      [9, 49, 2],
      [5, 33, 4],
      [33, 8, 1.3],
      [44, 12, 3],
      [92, 22, 2],
      [95, 43, 4.7],
      [91, 55, 1.6],
      [97, 65, 1],
      [89, 66, 5],
    ],
    ".spectator-info": [
      [5, 20, 3],
      [9, 14, 1.4],
      [2, 34, 8],
      [91, 0, 15],
      [96, 36, 3],
      [87, 68, 1.5],
      [95, 78, 6],
    ],
    "#actualites": [
      [3, 68, 12],
      [8, 52, 4],
      [8, 38, 1.5],
      [96, 22, 13],
      [90, 30, 3],
      [96, 62, 1.4],
    ],
    "#programmer": [
      [1, 18, 8],
      [6, 25, 2],
      [96, 9, 3],
      [97, 33, 14],
      [94, 48, 3],
      [4, 64, 5],
      [2, 77, 2],
      [92, 89, 6],
    ],
    "#presentation": [
      [4, 70, 15],
      [8, 55, 2],
      [94, 14, 10],
      [91, 42, 3],
      [95, 74, 1.7],
    ],
    "#contact": [
      [2, 97, 13],
      [92, 95, 9],
    ],
  };
  const button = document.querySelector(".motion");
  const media = matchMedia("(prefers-reduced-motion: reduce)");
  function pause(paused) {
    document.body.classList.toggle("still", paused);
    button.title = paused ? "Animer les bulles" : "Mettre les bulles en pause";
    button.setAttribute("aria-label", button.title);
  }
  pause(media.matches);
  button.hidden = false;
  button.onclick = () => pause(!document.body.classList.contains("still"));
  media.addEventListener("change", (event) => pause(event.matches));
  const observer = new IntersectionObserver(
    (entries) => {
      for (const entry of entries)
        entry.target.classList.toggle("near", entry.isIntersecting);
    },
    { rootMargin: "120px" },
  );
  for (const [selector, points] of Object.entries(scenes)) {
    const scene = document.querySelector(selector);
    if (!scene) continue;
    const layer = document.createElement("div");
    layer.className = "foam";
    layer.setAttribute("aria-hidden", "true");
    points.forEach(([x, y, size], j) => {
      const bubble = document.createElement("i");
      bubble.style.cssText = `--x:${x}%;--y:${y}%;--s:${size}vw;--t:${4 + (j % 5)}s;--d:-${j * 2.7}s`;
      layer.append(bubble);
    });
    scene.append(layer);
    observer.observe(layer);
  }
})();
