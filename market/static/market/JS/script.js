// script.js — small UI interactions
document.addEventListener("DOMContentLoaded", function() {
  // Mobile nav toggle
  const navToggle = document.getElementById("nav-toggle");
  const mainNav = document.getElementById("main-nav");
  if (navToggle) {
    navToggle.addEventListener("click", () => {
      if (mainNav.style.display === "block") {
        mainNav.style.display = "";
      } else {
        mainNav.style.display = "block";
      }
    });
  }

  // small fade-in for product cards
  const cards = document.querySelectorAll(".card");
  cards.forEach((c, i) => {
    c.classList.add("fade-in");
    c.style.animationDelay = (i * 60) + "ms";
  });

  // optional: small "fly to cart" animation hook for add-to-cart buttons
  document.querySelectorAll(".add-to-cart").forEach(btn => {
    btn.addEventListener("click", function(e){
      // if the button is a link or form submit, let it proceed but run a visual effect where possible
      const img = this.closest(".card")?.querySelector("img");
      if (!img) return;
      const clone = img.cloneNode(true);
      clone.style.position = "fixed";
      const rect = img.getBoundingClientRect();
      clone.style.left = rect.left + "px";
      clone.style.top = rect.top + "px";
      clone.style.width = rect.width + "px";
      clone.style.height = rect.height + "px";
      clone.style.transition = "all 720ms cubic-bezier(.2,.9,.2,1)";
      clone.style.zIndex = 9999;
      document.body.appendChild(clone);

      // compute destination (cart count in header)
      const cartCount = document.getElementById("cart-count");
      const destRect = cartCount ? cartCount.getBoundingClientRect() : {left:window.innerWidth-30, top:20};
      requestAnimationFrame(() => {
        clone.style.left = (destRect.left) + "px";
        clone.style.top = (destRect.top) + "px";
        clone.style.width = "24px";
        clone.style.height = "24px";
        clone.style.opacity = "0.2";
        clone.style.transform = "rotate(10deg)";
      });

      setTimeout(()=> clone.remove(), 800);
    });
  });

}); // DOMContentLoaded end
