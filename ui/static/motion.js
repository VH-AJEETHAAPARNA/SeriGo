// Respect reduced-motion preferences; CSS provides the UI animation.
if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
  document.documentElement.classList.add("reduced-motion");
}
