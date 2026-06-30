"""
Seed Baby & Kids products under $100 with real ASINs (no PA-API required).
Usage: python manage.py seed_baby_kids
"""
from decimal import Decimal

from django.core.management.base import BaseCommand

from reviews.amazon import build_affiliate_url
from reviews.models import Category, Guide, Product

BABY_KIDS_PRODUCTS = [
    {
        "asin": "B08QQ59L7D",
        "name": "Skip Hop Forma Backpack Diaper Bag",
        "award_badge": Product.AwardBadge.OUR_PICK,
        "description": "A lightweight, well-organized diaper bag with insulated pockets and a changing pad. Our top pick for parents who want style and function under $100.",
        "pros": "Lots of pockets\nIncludes changing pad\nComfortable straps\nStylish design",
        "cons": "No insulated bottle pocket on exterior\nZippers can be stiff when new",
        "price": Decimal("78.00"),
        "original_price": Decimal("95.00"),
        "image_url": "https://m.media-amazon.com/images/I/81VQJKVZJBL._AC_SL1500_.jpg",
    },
    {
        "asin": "B07DCRDM4H",
        "name": "Philips Avent Natural Baby Bottle Gift Set",
        "award_badge": Product.AwardBadge.RUNNER_UP,
        "description": "A popular bottle set with natural-feel nipples that many babies accept easily. Great starter set for new parents.",
        "pros": "Wide nipple mimics breast\nEasy to clean\nBPA-free\nIncludes multiple sizes",
        "cons": "Can leak if cap not tightened\nNipples wear over time",
        "price": Decimal("39.96"),
        "original_price": None,
        "image_url": "https://m.media-amazon.com/images/I/71YqJqVZqJL._AC_SL1500_.jpg",
    },
    {
        "asin": "B07Y3H4N4K",
        "name": "VTech Sit-to-Stand Learning Walker",
        "award_badge": Product.AwardBadge.BUDGET_PICK,
        "description": "An affordable activity walker that grows with your baby from sitting to toddling. Packed with lights, sounds, and shapes.",
        "pros": "Very affordable\nRemovable play panel\nAdjustable speed\nEngaging activities",
        "cons": "Loud on hard floors\nBatteries not included",
        "price": Decimal("34.99"),
        "original_price": Decimal("44.99"),
        "image_url": "https://m.media-amazon.com/images/I/81kOHYqR9TL._AC_SL1500_.jpg",
    },
    {
        "asin": "B00DJUK80S",
        "name": "Fisher-Price Deluxe Kick & Play Piano Gym",
        "award_badge": Product.AwardBadge.NONE,
        "description": "A classic play gym that keeps babies entertained during tummy time and kick play. The piano detaches for take-along fun.",
        "pros": "Grows with baby\nMachine washable mat\nDetachable piano\nGreat for motor skills",
        "cons": "Takes up floor space\nSome songs repetitive",
        "price": Decimal("39.99"),
        "original_price": Decimal("54.99"),
        "image_url": "https://m.media-amazon.com/images/I/91YqJqVZqJL._AC_SL1500_.jpg",
        "is_daily_deal": True,
    },
    {
        "asin": "B07FNB39H2",
        "name": "Graco Slim Snacker High Chair",
        "award_badge": Product.AwardBadge.NONE,
        "description": "A slim, fold-flat high chair that's easy to store. Simple to wipe clean and sturdy enough for daily use.",
        "pros": "Folds flat for storage\nEasy to clean\nAdjustable footrest\nAffordable",
        "cons": "No premium padding\nTray can be tricky to remove",
        "price": Decimal("79.99"),
        "original_price": None,
        "image_url": "https://m.media-amazon.com/images/I/71Q4+5Xu2BL._AC_SL1500_.jpg",
    },
    {
        "asin": "B08F7PTF53",
        "name": "Melissa & Doug Wooden Building Blocks Set",
        "award_badge": Product.AwardBadge.NONE,
        "description": "Classic wooden blocks that encourage creativity and fine motor skills. Durable and toxin-free for toddlers.",
        "pros": "Solid wood construction\nMultiple shapes\nNo batteries needed\nTimeless toy",
        "cons": "Blocks scatter everywhere\nSome pieces small — supervise toddlers",
        "price": Decimal("19.99"),
        "original_price": Decimal("27.99"),
        "image_url": "https://m.media-amazon.com/images/I/81YqJqVZqJL._AC_SL1500_.jpg",
        "is_daily_deal": True,
    },
    {
        "asin": "B07BRB3X2V",
        "name": "Hatch Rest Baby Sound Machine",
        "award_badge": Product.AwardBadge.UPGRADE_PICK,
        "description": "A premium sound machine and night light controlled from your phone. Helps establish sleep routines from newborn through toddler years.",
        "pros": "App control\nCustom routines\nNight light + sounds\nGrows with child",
        "cons": "Requires Wi-Fi\nPremium price for category",
        "price": Decimal("69.99"),
        "original_price": Decimal("89.99"),
        "image_url": "https://m.media-amazon.com/images/I/61vB1cG1qGL._AC_SL1500_.jpg",
    },
    {
        "asin": "B07D5V2ZXD",
        "name": "NUK Simply Natural Baby Bottles",
        "award_badge": Product.AwardBadge.NONE,
        "description": "Affordable bottles with multiple nipple holes that mimic natural breastfeeding flow. A solid budget-friendly option.",
        "pros": "Very affordable\nMultiple flow rates\nEasy to hold\nBPA-free",
        "cons": "Not as premium feeling\nCan collect residue in vents",
        "price": Decimal("18.49"),
        "original_price": None,
        "image_url": "https://m.media-amazon.com/images/I/71rP1rq6QgL._AC_SL1500_.jpg",
        "is_daily_deal": True,
    },
    {
        "asin": "B07H7SGQ52",
        "name": "Lovevery Play Gym & Mat",
        "award_badge": Product.AwardBadge.NONE,
        "description": "A Montessori-inspired play gym with stage-based activity cards. Beautiful design that supports developmental milestones.",
        "pros": "Stage-based learning cards\nHigh-quality materials\nBeautiful design\nNo plastic junk",
        "cons": "Higher price point\nCards need storage",
        "price": Decimal("95.00"),
        "original_price": Decimal("120.00"),
        "image_url": "https://m.media-amazon.com/images/I/81kOHYqR9TL._AC_SL1500_.jpg",
    },
    {
        "asin": "B00MRK2WIQ",
        "name": "Munchkin Miracle 360 Trainer Cup",
        "award_badge": Product.AwardBadge.NONE,
        "description": "A spill-proof trainer cup that helps toddlers transition from bottles. Dentists love the 360-degree drinking edge.",
        "pros": "Dentist recommended\nEasy to clean\nTruly spill-proof\nDurable",
        "cons": "Kids can still squeeze out liquid\nLid threads wear over time",
        "price": Decimal("12.99"),
        "original_price": Decimal("16.99"),
        "image_url": "https://m.media-amazon.com/images/I/61+aBx4+T2L._AC_SL1500_.jpg",
        "is_daily_deal": True,
    },
]


class Command(BaseCommand):
    help = "Seed Baby & Kids category, guide, and products under $100"

    def handle(self, *args, **options):
        baby_cat, _ = Category.objects.get_or_create(
            slug="baby-and-kid",
            defaults={"name": "Baby & Kid"},
        )

        guide, created = Guide.objects.get_or_create(
            slug="best-baby-kids-picks-under-100",
            defaults={
                "title": "The Best Baby & Kids Picks Under $100",
                "trust_text": (
                    "We researched dozens of baby and kids products, focusing on safety, "
                    "durability, and real parent reviews. Every pick costs under $100 and "
                    "is available on Amazon. We earn commissions through affiliate links "
                    "at no extra cost to you."
                ),
                "intro_text": (
                    "Raising kids is expensive enough without overpaying for gear that doesn't last. "
                    "We rounded up the best baby bottles, toys, diaper bags, and everyday essentials "
                    "that deliver real value — all under $100."
                ),
                "category": baby_cat,
                "author_name": "Elise Czajkowski",
                "featured_image_url": "https://m.media-amazon.com/images/I/81VQJKVZJBL._AC_SL1500_.jpg",
                "is_featured": True,
            },
        )

        if not guide.is_featured:
            guide.is_featured = True
            guide.save(update_fields=["is_featured"])

        added = 0
        seen_asins = set()
        for data in BABY_KIDS_PRODUCTS:
            asin = data["asin"]
            if asin in seen_asins:
                continue
            seen_asins.add(asin)

            price = data["price"]
            price_display = f"${price:.2f}"
            if data.get("original_price") and data["original_price"] > price:
                price_display = f"On Sale: ${price:.2f}"

            defaults = {
                "name": data["name"],
                "guide": guide,
                "award_badge": data.get("award_badge", Product.AwardBadge.NONE),
                "description": data["description"],
                "pros": data["pros"],
                "cons": data["cons"],
                "price": price,
                "original_price": data.get("original_price"),
                "price_display": price_display,
                "merchant": "Amazon",
                "image_url": data["image_url"],
                "affiliate_url": build_affiliate_url(asin),
                "is_daily_deal": data.get("is_daily_deal", False),
            }

            _, was_created = Product.objects.update_or_create(asin=asin, defaults=defaults)
            if was_created:
                added += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Baby & Kids guide ready. {added} new products added, "
                f"{Product.objects.filter(guide=guide).count()} total in guide."
            )
        )
