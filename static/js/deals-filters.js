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
    var abortController = null;
    var dealsUrl = form.getAttribute("data-deals-url") || "/deals/";
    var guidesApiUrl = form.getAttribute("data-guides-api-url") || "/api/guides/";
    var appendMode = false;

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

    function syncSortSelects(value) {
        var hidden = document.getElementById("sort");
        if (hidden) hidden.value = value;
        document.querySelectorAll(".deals-sort-select, #sort-bar").forEach(function (sel) {
            if (sel) sel.value = value;
        });
    }

    function setLoading(active, isAppend) {
        loading = active;
        var indicator = document.getElementById("deals-loading-indicator");
        if (indicator) {
            indicator.classList.toggle("hidden", !active);
        }
        var skeleton = document.getElementById("deals-skeleton");
        var grid = document.getElementById("deals-grid");
        if (skeleton && grid && active && !isAppend) {
            skeleton.classList.remove("hidden");
            grid.classList.add("deals-grid-loading");
        } else if (skeleton && grid && !active) {
            skeleton.classList.add("hidden");
            grid.classList.remove("deals-grid-loading");
        }
        var sentinelLabel = document.getElementById("deals-load-more-label");
        if (sentinelLabel && active && isAppend) {
            sentinelLabel.textContent = "Loading more products…";
        }
    }

    function announceResults(count) {
        var live = document.getElementById("deals-aria-live");
        if (live) {
            live.textContent = "Showing " + count + " products";
        }
    }

    function showError(show) {
        var banner = document.getElementById("deals-error-banner");
        if (banner) {
            banner.classList.toggle("hidden", !show);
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
                syncSortSelects("featured");
                fetchDeals(1, false);
            });
        }

        document.querySelectorAll(".deals-suggest-filter").forEach(function (btn) {
            btn.addEventListener("click", function () {
                if (btn.getAttribute("data-clear-all")) {
                    form.reset();
                    syncSortSelects("featured");
                    fetchDeals(1, false);
                } else if (btn.getAttribute("data-clear-price")) {
                    var price = document.getElementById("price");
                    var minInput = form.querySelector('input[name="min_price"]');
                    var maxInput = form.querySelector('input[name="max_price"]');
                    if (price) price.value = "";
                    if (minInput) minInput.value = "";
                    if (maxInput) maxInput.value = "";
                    syncCustomPrice();
                    fetchDeals(1, false);
                }
            });
        });
    }

    function bindSortBar() {
        var sortBar = document.getElementById("sort-bar");
        if (!sortBar) return;
        sortBar.addEventListener("change", function () {
            syncSortSelects(sortBar.value);
            fetchDeals(1, false);
        });
    }

    function bindLoadMore() {
        var btn = document.getElementById("deals-load-more-btn");
        if (!btn) return;
        btn.addEventListener("click", function () {
            var sentinel = document.getElementById("deals-load-more-sentinel");
            var nextPage = sentinel && sentinel.getAttribute("data-next-page");
            if (nextPage && !loading) {
                fetchDeals(parseInt(nextPage, 10), true);
            }
        });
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
        syncSortSelects(params.get("sort") || "featured");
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
        syncSortSelects(params.get("sort") || "featured");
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

    function updateGuideOptions(categorySlug, selectedGuide) {
        var guideSelect = document.getElementById("guide");
        if (!guideSelect) return;

        var url = guidesApiUrl + (categorySlug ? "?category=" + encodeURIComponent(categorySlug) : "");
        fetch(url)
            .then(function (r) { return r.json(); })
            .then(function (data) {
                var current = selectedGuide || guideSelect.value;
                guideSelect.innerHTML = '<option value="">All guides</option>';
                (data.guides || []).forEach(function (g) {
                    var opt = document.createElement("option");
                    opt.value = g.slug;
                    opt.textContent = g.title;
                    if (g.slug === current) opt.selected = true;
                    guideSelect.appendChild(opt);
                });
                if (current && !Array.from(guideSelect.options).some(function (o) { return o.value === current; })) {
                    guideSelect.value = "";
                }
            })
            .catch(function () { /* keep existing options */ });
    }

    function fetchDeals(page, append) {
        if (loading) {
            return;
        }
        appendMode = append;
        setLoading(true, append);
        showError(false);

        if (abortController) {
            abortController.abort();
        }
        abortController = new AbortController();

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

        var url = params.toString() ? dealsUrl + "?" + params.toString() : dealsUrl;

        fetch(url, { headers: headers, signal: abortController.signal })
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
                        var loadBtn = document.getElementById("deals-load-more-btn");
                        if (newSentinel.getAttribute("data-next-page")) {
                            if (label) label.textContent = "Scroll for more products…";
                            if (loadBtn) loadBtn.classList.remove("hidden");
                            oldSentinel.classList.remove("hidden");
                        } else {
                            if (label) label.textContent = "All products loaded";
                            if (loadBtn) loadBtn.classList.add("hidden");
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
                    var count = total ? total.getAttribute("data-total") || "0" : "0";
                    updateHeroCount(count);
                    announceResults(count);
                    bindFilterChips();
                    bindSortBar();
                    bindLoadMore();
                    var historyUrl = params.toString() ? dealsUrl + "?" + params.toString() : dealsUrl;
                    window.history.replaceState(null, "", historyUrl);
                }
                updateFilterToggleBadge();
                setupInfiniteScroll();
            })
            .catch(function (err) {
                if (err && err.name === "AbortError") {
                    return;
                }
                showError(true);
            })
            .finally(function () {
                setLoading(false, false);
                appendMode = false;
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

    form.addEventListener("change", function (event) {
        var target = event.target;
        if (target && target.id === "category") {
            var guideSelect = document.getElementById("guide");
            if (guideSelect) guideSelect.value = "";
            updateGuideOptions(target.value, "");
        }
        if (target && target.classList && target.classList.contains("deals-sort-select")) {
            syncSortSelects(target.value);
        }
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
            syncSortSelects("featured");
            updateGuideOptions("", "");
            fetchDeals(1, false);
        });
    }

    var retryBtn = document.getElementById("deals-retry-btn");
    if (retryBtn) {
        retryBtn.addEventListener("click", function () {
            fetchDeals(1, false);
        });
    }

    resultsHost.addEventListener("click", function (event) {
        if (event.target && event.target.id === "deals-retry-btn") {
            fetchDeals(1, false);
        }
    });

    if (filterToggle && filterPanel) {
        filterToggle.addEventListener("click", function () {
            filterPanel.classList.toggle("filter-panel-open");
            filterPanel.classList.toggle("hidden");
        });
    }

    applyParamsToForm(currentParams);
    syncCustomPrice();
    bindFilterChips();
    bindSortBar();
    bindLoadMore();
    setupInfiniteScroll();

    var categorySelect = document.getElementById("category");
    if (categorySelect && categorySelect.value) {
        updateGuideOptions(categorySelect.value, form.elements.namedItem("guide") ? form.elements.namedItem("guide").value : "");
    }
})();
