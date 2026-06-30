# Walmart Affiliates setup

ClearPick supports **Amazon + Walmart** as the two launch merchants.

## Sign up

1. Apply at [Walmart Affiliates](https://affiliates.walmart.com/) (powered by Impact).
2. After approval, open **Create Links** in the Impact dashboard.
3. Copy your tracking link prefix — it looks like:
   ```
   https://goto.walmart.com/c/1234567/56789/12345
   ```
4. Add it to `.env`:
   ```
   WALMART_GOTO_BASE=https://goto.walmart.com/c/1234567/56789/12345
   ```

Until `WALMART_GOTO_BASE` is set, Walmart products use plain `walmart.com/ip/...` URLs (no commission).

## Import curated Walmart products

No API keys required — products are defined in `reviews/walmart_catalog.py`:

```bash
python manage.py migrate
python manage.py import_walmart_products
python manage.py refresh_product_images
```

## How links work

Every **Check Price on Walmart** button goes through `/out/<product-id>/`, which:

1. Logs the click (hashed IP, user agent, referrer)
2. Redirects to your Impact tracking URL with the product deep link

## Adding more products

1. Find the item on walmart.com — the URL contains the item ID: `/ip/123456789`
2. Add an entry to `WALMART_PRODUCTS` in `reviews/walmart_catalog.py`
3. Run `python manage.py import_walmart_products`

Walmart CDN image URLs from the product page work without PA-API.
