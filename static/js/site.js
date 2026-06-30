(function () {
    "use strict";

    var modal = document.getElementById("subscribe-modal");
    var menuBtn = document.getElementById("mobile-menu-btn");
    var mobileMenu = document.getElementById("mobile-menu");

    function openModal() {
        if (!modal) return;
        modal.classList.remove("hidden");
        document.body.style.overflow = "hidden";
        var input = modal.querySelector('input[type="email"]');
        if (input) input.focus();
    }

    function closeModal() {
        if (!modal) return;
        modal.classList.add("hidden");
        document.body.style.overflow = "";
    }

    function closeMobileMenu() {
        if (!mobileMenu || !menuBtn) return;
        mobileMenu.classList.add("hidden");
        menuBtn.setAttribute("aria-expanded", "false");
        document.body.style.overflow = "";
    }

    function toggleMobileMenu() {
        if (!mobileMenu || !menuBtn) return;
        var isOpen = !mobileMenu.classList.contains("hidden");
        if (isOpen) {
            closeMobileMenu();
        } else {
            mobileMenu.classList.remove("hidden");
            menuBtn.setAttribute("aria-expanded", "true");
            document.body.style.overflow = "hidden";
        }
    }

    document.querySelectorAll("[data-subscribe-open]").forEach(function (btn) {
        btn.addEventListener("click", openModal);
    });

    document.querySelectorAll("[data-subscribe-close]").forEach(function (btn) {
        btn.addEventListener("click", closeModal);
    });

    if (modal) {
        modal.addEventListener("click", function (event) {
            if (event.target === modal) closeModal();
        });
    }

    if (menuBtn) {
        menuBtn.addEventListener("click", toggleMobileMenu);
    }

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeModal();
            closeMobileMenu();
        }
    });
})();
