# Amazon Associates Setup

ClearPick launches with **Amazon + Walmart**. See [WALMART_AFFILIATES.md](WALMART_AFFILIATES.md) for Walmart setup.

Commissions come from the **Amazon Associates program**, not from logging into Amazon.

## Steps

1. **Sign up** at [Amazon Associates (US)](https://affiliate-program.amazon.com/).
2. **Get your Associate Tag** (Tracking ID), e.g. `clearpick-20`.
3. **Add to `.env`:**
   ```env
   AMAZON_ASSOCIATE_TAG=clearpick-20
   ```
4. **Apply for PA-API** (optional, for auto-import):
   - Associates dashboard → **Tools** → **Product Advertising API**
   - Create credentials (Access Key + Secret Key)
   - Add to `.env`:
     ```env
     AMAZON_ACCESS_KEY=your-access-key
     AMAZON_SECRET_KEY=your-secret-key
     AMAZON_PARTNER_TAG=clearpick-20
     ```
5. **Import products:**
   ```bash
   python manage.py import_amazon_products --curated   # 57 products, no API keys
   python manage.py import_walmart_products            # 12 Walmart products
   python manage.py import_amazon_products             # requires PA-API keys
   ```

## How affiliate links work

Every "Check Price on Amazon" (or Walmart) button goes through `/out/<product-id>/`, which:

1. Logs the click
2. Redirects to `https://www.amazon.com/dp/ASIN?tag=YOUR-TAG-20`

Purchases made through that link credit your Associates account.
