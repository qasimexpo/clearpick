(function () {
    "use strict";

    var form = document.getElementById("deals-filter-form");
    var resultsHost = document.getElementById("deals-results-host");
    var filterToggle = document.getElementById("filter-toggle");
    var filterPanel = document.getElementById("deals-filter-panel");
    var heroCount = document.getElementById("deals-hero-count");

    if (!form || !resultsHost) {
        return;
    }

    var debounceTimer = null;
    var loading = false;
    var observer = null;
    var currentParams = new URLSearchParams(window.location.search);

    function serializeForm() {
        var params = new URLSearchParams();
        var formData = new FormData(form);
        formData.forEach(function (value, key) {
            if (value !== null && value !== "") {
                params.set(key, value);
            }
        });
        return params;
    }

    function setLoading(active) {
        loading = active;
        var indicator = document.getElementById("deals-loading-indicator");
        if (indicator) {
            indicator.classList.toggle("hidden", !active);
        }
        var sentinelLabel = document.getElementById("deals-load-more-label");
        if (sentinelLabel && active) {
            sentinelLabel.textContent = "Loading more products…";
        }
    }

    function updateHeroCount(count) {
        if (heroCount) {
            heroCount.textContent = count;
        }
    }

    function updateFilterToggleBadge() {
        if (!filterToggle) {
            return;
        }
        var badge = filterToggle.querySelector("[data-filter-badge]");
        var chips = document.querySelectorAll(".deals-clear-filter");
        if (badge) {
            badge.textContent = chips.length ? chips.length + " active" : "Show";
        }
    }

    function bindFilterChips() {
        document.querySelectorAll(".deals-clear-filter").forEach(function (btn) {
            btn.addEventListener("click", function () {
                applyParamsFromClearUrl(btn.getAttribute("data-clear-url") || "");
            });
        });

        var clearAll = document.getElementById("deals-clear-all");
        if (clearAll) {
            clearAll.addEventListener("click", function () {
                form.reset();
                fetchDeals(1, false);
            });
        }
    }

    function applyParamsFromClearUrl(clearUrl) {
        var params = new URLSearchParams(clearUrl.replace(/^\?/, ""));
        ["q", "sort", "deals", "merchant", "category", "guide", "price", "min_price", "max_price", "badge"].forEach(function (key) {
            var el = form.elements.namedItem(key);
            if (!el) {
                return;
            }
            var value = params.get(key) || "";
            if (el.type === "radio") {
                form.querySelectorAll('input[name="' + key + '"]').forEach(function (radio) {
                    radio.checked = radio.value === value;
                });
            } else {
                el.value = value;
            }
        });
        syncCustomPrice();
        fetchDeals(1, false);
    }

    function applyParamsToForm(params) {
        ["q", "sort", "merchant", "category", "guide", "price", "min_price", "max_price", "badge"].forEach(function (key) {
            var el = form.elements.namedItem(key);
            if (el && params.has(key)) {
                el.value = params.get(key);
            } else if (el && !params.has(key)) {
                el.value = "";
            }
        });
        var dealsValue = params.get("deals") || "";
        form.querySelectorAll('input[name="deals"]').forEach(function (radio) {
            radio.checked = radio.value === dealsValue;
        });
        syncCustomPrice();
    }

    function setupInfiniteScroll() {
        if (observer) {
            observer.disconnect();
        }
        var sentinel = document.getElementById("deals-load-more-sentinel");
        if (!sentinel || !sentinel.getAttribute("data-next-page")) {
            return;
        }
        observer = new IntersectionObserver(
            function (entries) {
                entries.forEach(function (entry) {
                    if (entry.isIntersecting && !loading) {
                        var nextPage = sentinel.getAttribute("data-next-page");
                        if (nextPage) {
                            fetchDeals(parseInt(nextPage, 10), true);
                        }
                    }
                });
            },
            { rootMargin: "400px 0px" }
        );
        observer.observe(sentinel);
    }

    function fetchDeals(page, append) {
        if (loading) {
            return;
        }
        setLoading(true);

        var params = serializeForm();
        if (page && page > 1) {
            params.set("page", String(page));
        } else {
            params.delete("page");
        }
        currentParams = params;

        var headers = { "X-Requested-With": "XMLHttpRequest" };
        if (append) {
            headers["X-Deals-Append"] = "1";
        }

        fetch("/deals/?" + params.toString(), { headers: headers })
            .then(function (response) {
                if (!response.ok) {
                    throw new Error("Request failed");
                }
                return response.text();
            })
            .then(function (html) {
                if (append) {
                    var grid = document.getElementById("deals-grid");
                    var temp = document.createElement("div");
                    temp.innerHTML = html;
                    var cards = temp.querySelectorAll(".deal-card");
                    cards.forEach(function (card) {
                        grid.appendChild(card);
                    });
                    var newSentinel = temp.querySelector("#deals-load-more-sentinel");
                    var oldSentinel = document.getElementById("deals-load-more-sentinel");
                    if (oldSentinel && newSentinel) {
                        oldSentinel.setAttribute("data-next-page", newSentinel.getAttribute("data-next-page") || "");
                        oldSentinel.setAttribute("data-total-pages", newSentinel.getAttribute("data-total-pages") || "1");
                        var label = document.getElementById("deals-load-more-label");
                        if (label) {
                            label.textContent = newSentinel.getAttribute("data-next-page")
                                ? "Scroll for more products…"
                                : "All products loaded";
                        }
                    } else if (oldSentinel) {
                        oldSentinel.setAttribute("data-next-page", "");
                        oldSentinel.classList.add("hidden");
                    }
                    var pageInfo = document.getElementById("deals-page-info");
                    if (pageInfo && newSentinel) {
                        var totalPages = newSentinel.getAttribute("data-total-pages");
                        pageInfo.textContent = " · page " + page + " of " + totalPages;
                    }
                } else {
                    resultsHost.innerHTML = html;
                    var total = document.getElementById("deals-results");
                    if (total) {
                        updateHeroCount(total.getAttribute("data-total") || "0");
                    }
                    bindFilterChips();
                    var url = params.toString() ? "/deals/?" + params.toString() : "/deals/";
                    window.history.replaceState(null, "", url);
                }
                updateFilterToggleBadge();
                setupInfiniteScroll();
            })
            .catch(function () {
                form.submit();
            })
            .finally(function () {
                setLoading(false);
            });
    }

    function syncCustomPrice() {
        var priceSelect = document.getElementById("price");
        var minInput = form.querySelector('input[name="min_price"]');
        var maxInput = form.querySelector('input[name="max_price"]');
        if (!priceSelect || !minInput || !maxInput) {
            return;
        }
        var hasCustom = minInput.value || maxInput.value;
        priceSelect.disabled = !!hasCustom;
        priceSelect.classList.toggle("opacity-50", !!hasCustom);
    }

    form.addEventListener("submit", function (event) {
        event.preventDefault();
        fetchDeals(1, false);
    });

    form.addEventListener("change", function () {
        fetchDeals(1, false);
    });

    form.addEventListener("input", function (event) {
        var name = event.target && event.target.name;
        if (name === "q" || name === "min_price" || name === "max_price") {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(function () {
                fetchDeals(1, false);
            }, 400);
        }
    });

    var clearLink = document.getElementById("deals-clear-all-link");
    if (clearLink) {
        clearLink.addEventListener("click", function (event) {
            event.preventDefault();
            form.reset();
            fetchDeals(1, false);
        });
    }

    if (filterToggle && filterPanel) {
        filterToggle.addEventListener("click", function () {
            filterPanel.classList.toggle("filter-panel-open");
            filterPanel.classList.toggle("hidden");
        });
    }

    applyParamsToForm(currentParams);
    syncCustomPrice();
    bindFilterChips();
    setupInfiniteScroll();
})();
