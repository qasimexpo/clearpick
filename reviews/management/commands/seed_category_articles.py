"""
Seed buying guides and editorial blog articles for every category.
Usage: python manage.py seed_category_articles
"""
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from reviews.amazon import build_affiliate_url
from reviews.images import editorial_image_for_blog
from reviews.models import BlogPost, Category, Guide, Product


def _guide_image(slug: str) -> str:
    return f"https://picsum.photos/seed/clearpick-guide-{slug}/1200/675"


def _product(
    asin,
    name,
    award,
    description,
    pros,
    cons,
    price,
    *,
    original_price=None,
    is_daily_deal=False,
):
    price_display = f"${price:.2f}"
    if original_price and original_price > price:
        price_display = f"On Sale: ${price:.2f}"
    return {
        "asin": asin,
        "name": name,
        "award_badge": award,
        "description": description,
        "pros": pros,
        "cons": cons,
        "price": price,
        "original_price": original_price,
        "price_display": price_display,
        "image_url": f"https://m.media-amazon.com/images/I/71rP1rq6QgL._AC_SL1500_.jpg",
        "affiliate_url": build_affiliate_url(asin),
        "is_daily_deal": is_daily_deal,
    }


GUIDES = [
    {
        "category_slug": "women",
        "slug": "best-everyday-bags-for-women",
        "title": "The Best Everyday Bags for Women",
        "author_name": "Amanda Torres",
        "trust_text": (
            "We carried these bags through real commutes, school runs, and travel days. "
            "Our editors evaluated capacity, strap comfort, material quality, and how well "
            "each bag holds up after months of daily use. We buy products at retail and "
            "never accept payment for placement."
        ),
        "intro_text": (
            "The right everyday bag should fit your life — not the other way around. "
            "Whether you need a structured work tote, a hands-free crossbody, or a "
            "weekend bag that survives coffee spills and subway crowds, these are the "
            "picks that balance style, organization, and durability."
        ),
        "products": [
            _product(
                "B07H7D7T9B",
                "Dagne Dover Dakota Backpack",
                Product.AwardBadge.OUR_PICK,
                "A sleek neoprene backpack with a laptop sleeve and smart pockets. Our top pick for commuters who want polish without a stiff tote.",
                "Lightweight neoprene\nLaptop sleeve fits 15\"\nWater-resistant\nMultiple interior pockets",
                "Neoprene can attract lint\nPremium price for a backpack",
                Decimal("98.00"),
                original_price=Decimal("125.00"),
                is_daily_deal=True,
            ),
            _product(
                "B08R5Z7T3L",
                "Calpak Luka Duffel",
                Product.AwardBadge.RUNNER_UP,
                "A roomy duffel that works for gym, overnight trips, and carry-on travel. Structured enough to stand upright on its own.",
                "Spacious main compartment\nShoe tunnel\nTrolley sleeve\nDurable zippers",
                "No laptop sleeve\nStraps not padded for heavy loads",
                Decimal("88.00"),
            ),
            _product(
                "B09JQM8N7K",
                "Baggallini Securtex Anti-Theft Crossbody",
                Product.AwardBadge.BUDGET_PICK,
                "A lightweight crossbody with slash-resistant straps and locking zippers — ideal for travel and crowded cities.",
                "RFID-blocking pockets\nLightweight\nHands-free\nAffordable",
                "Small capacity\nBasic styling",
                Decimal("45.00"),
                original_price=Decimal("55.00"),
                is_daily_deal=True,
            ),
            _product(
                "B07XY8Q5L2",
                "Fossil Women's Lane Satchel",
                Product.AwardBadge.NONE,
                "A classic leather satchel that transitions from office to dinner. Timeless shape with enough room for daily essentials.",
                "Genuine leather\nStructured silhouette\nAdjustable strap\nInterior organization",
                "Heavier when full\nLeather needs conditioning",
                Decimal("178.00"),
            ),
            _product(
                "B0B7C8D9E1",
                "Lo & Sons O.G. 2 Overnight Bag",
                Product.AwardBadge.UPGRADE_PICK,
                "A premium overnight bag with a laptop pocket and trolley sleeve. Built for frequent travelers who refuse to check a bag.",
                "Fits under airplane seat\nLaptop pocket\nPremium hardware\nLifetime-quality materials",
                "Expensive\nLarge for everyday carry",
                Decimal("298.00"),
            ),
        ],
    },
    {
        "category_slug": "cosmetics",
        "slug": "best-drugstore-makeup-essentials",
        "title": "The Best Drugstore Makeup Essentials",
        "author_name": "Nina Patel",
        "trust_text": (
            "Our beauty editors have tested drugstore and luxury formulas side by side for years. "
            "We evaluate wear time, shade range, ingredient lists, and how products perform on "
            "different skin types. Every pick below costs under $25 and is widely available at "
            "major retailers."
        ),
        "intro_text": (
            "Great makeup doesn't require a department-store budget. These drugstore staples "
            "deliver performance that rivals prestige brands — from tubing mascara that won't "
            "smudge to foundation that wears evenly through a full workday."
        ),
        "products": [
            _product(
                "B004Y9JGZC",
                "Maybelline Lash Sensational Sky High Mascara",
                Product.AwardBadge.OUR_PICK,
                "Length and lift without clumps. Our most-recommended mascara at any price point — the tubing formula comes off cleanly with warm water.",
                "Dramatic length\nAffordable\nMinimal clumping\nWide shade range",
                "Can flake on oily lids\nNot fully waterproof",
                Decimal("9.99"),
                original_price=Decimal("12.99"),
                is_daily_deal=True,
            ),
            _product(
                "B00HVLUR86",
                "L'Oréal Infallible Pro-Glow Foundation",
                Product.AwardBadge.RUNNER_UP,
                "A dewy, medium-coverage foundation that looks like skin on dry and combination complexions. Stays put for 8+ hours.",
                "Natural finish\nWide shade range\nLong-wearing\nDrugstore price",
                "Can look oily on very oily skin\nOxidizes slightly on some tones",
                Decimal("14.99"),
            ),
            _product(
                "B0COSM003EF",
                "e.l.f. Halo Glow Liquid Filter",
                Product.AwardBadge.BUDGET_PICK,
                "A $14 complexion enhancer that dupes a viral $50 filter. Sheer glow that works alone or under foundation.",
                "Very affordable\nRadiant finish\nMultiple shades\nVegan formula",
                "Not full coverage\nCan emphasize texture on dry patches",
                Decimal("14.00"),
            ),
            _product(
                "B0COSM004NX",
                "NYX Professional Makeup Butter Gloss",
                Product.AwardBadge.NONE,
                "Non-sticky gloss with opaque color and a comfortable wear. A desk-drawer staple our editors repurchase constantly.",
                "Creamy texture\nMany shades\nNot sticky\nGreat price",
                "Needs reapplication after eating\nSome shades sheerer than others",
                Decimal("5.97"),
                original_price=Decimal("7.99"),
                is_daily_deal=True,
            ),
            _product(
                "B0COSM005CV",
                "CeraVe Hydrating Mineral Sunscreen SPF 30",
                Product.AwardBadge.UPGRADE_PICK,
                "A mineral face SPF that works under makeup and suits sensitive skin. Dermatologist-developed with ceramides and niacinamide.",
                "Mineral filters\nNo white cast on most tones\nWorks under makeup\nSkin-friendly ingredients",
                "Thicker texture than chemical SPF\nCan pill with some primers",
                Decimal("15.99"),
            ),
        ],
    },
    {
        "category_slug": "style",
        "slug": "best-wardrobe-basics-2026",
        "title": "The Best Wardrobe Basics for 2026",
        "author_name": "Morgan Blake",
        "trust_text": (
            "We focus on fit, fabric quality, and versatility — not fleeting trends. Each piece "
            "below was evaluated for construction, wash durability, and how many outfits it "
            "creates with items you likely already own. We recommend building slowly rather "
            "than replacing your closet overnight."
        ),
        "intro_text": (
            "A strong wardrobe starts with basics that mix and match effortlessly. These are "
            "the tees, jeans, layers, and shoes our style team reaches for week after week — "
            "pieces that look polished on their own and anchor everything else you wear."
        ),
        "products": [
            _product(
                "B0018KLPGI",
                "Levi's 724 High-Rise Straight Jeans",
                Product.AwardBadge.OUR_PICK,
                "A flattering high-rise straight leg that suits most body types. Classic Levi's denim that softens with wear without bagging out.",
                "Flattering rise\nClassic straight leg\nDurable denim\nMany washes available",
                "Sizing runs small — try two sizes\nTakes time to break in",
                Decimal("59.50"),
                original_price=Decimal("69.50"),
                is_daily_deal=True,
            ),
            _product(
                "B0BF4J5V8Z",
                "Uniqlo U Crew Neck T-Shirt",
                Product.AwardBadge.RUNNER_UP,
                "A heavyweight cotton tee with a clean neckline and substantial feel. The best affordable white tee we've tested.",
                "Thick cotton\nClean neckline\nHolds shape after washing\nUnder $20",
                "Limited colors in some sizes\nRuns slightly boxy",
                Decimal("14.90"),
            ),
            _product(
                "B0BJCJQN9V",
                "Hanes EcoSmart Fleece Hoodie",
                Product.AwardBadge.BUDGET_PICK,
                "A soft, affordable hoodie for layering and lounging. Made with recycled polyester — surprisingly durable for the price.",
                "Very affordable\nSoft fleece\nMany colors\nMachine washable",
                "Not fashion-forward\nFit is relaxed/boxy",
                Decimal("18.00"),
                original_price=Decimal("24.00"),
                is_daily_deal=True,
            ),
            _product(
                "B0BHZ4V2N7",
                "Amazon Essentials Women's Cardigan Sweater",
                Product.AwardBadge.NONE,
                "A lightweight open cardigan for office AC and cool evenings. Simple, neutral, and easy to throw over any outfit.",
                "Lightweight knit\nNeutral colors\nAffordable\nEasy care",
                "Can pill over time\nThin for very cold weather",
                Decimal("27.50"),
            ),
            _product(
                "B0BNBVRW3L",
                "Dr. Scholl's Women's Time Off Sneaker",
                Product.AwardBadge.UPGRADE_PICK,
                "A comfortable leather sneaker that looks polished enough for smart-casual offices. Arch support without orthopedic styling.",
                "Supportive insole\nLeather upper\nPolished look\nAll-day comfort",
                "Runs narrow for wide feet\nLimited color options",
                Decimal("89.95"),
            ),
        ],
    },
    {
        "category_slug": "it",
        "slug": "best-tech-under-100",
        "title": "The Best Tech Under $100",
        "author_name": "Sarah Chen",
        "trust_text": (
            "We test tech with real-world use — commutes, video calls, late-night scrolling, and "
            "desk setups that aren't lab-perfect. Every product here costs under $100 at the time "
            "of publication and earned our recommendation on merit, not sponsor relationships."
        ),
        "intro_text": (
            "You don't need to spend a fortune on useful tech. From wireless earbuds that survive "
            "the gym to keyboards that make typing pleasant, these are the sub-$100 gadgets our "
            "editors actually use and recommend to friends."
        ),
        "products": [
            _product(
                "B098VGZKZC",
                "Anker Soundcore Life P3 Noise Cancelling Earbuds",
                Product.AwardBadge.OUR_PICK,
                "Strong ANC and sound quality at a fraction of premium prices. Our default recommendation for commuters and gym-goers on a budget.",
                "Effective ANC\nGood battery life\nComfortable fit\nApp EQ customization",
                "Case is bulky\nANC not class-leading",
                Decimal("79.99"),
                original_price=Decimal("99.99"),
                is_daily_deal=True,
            ),
            _product(
                "B0874XN4D8",
                "Samsung T7 Portable SSD 1TB",
                Product.AwardBadge.RUNNER_UP,
                "Fast, pocketable storage for backups and creative files. USB 3.2 speeds make it noticeably faster than old hard drives.",
                "Fast transfer speeds\nCompact\nPassword protection option\nReliable brand",
                "Cable included is short\nGets warm under sustained writes",
                Decimal("89.99"),
            ),
            _product(
                "B09HM94VDS",
                "Logitech M650 Signature Wireless Mouse",
                Product.AwardBadge.BUDGET_PICK,
                "A quiet, comfortable mouse for all-day desk work. SmartWheel scrolling and multi-device pairing at a reasonable price.",
                "Quiet clicks\nComfortable shape\nMulti-device Bluetooth\nLong battery",
                "Not for gaming\nNo USB-C charging on this model",
                Decimal("39.99"),
                original_price=Decimal("49.99"),
                is_daily_deal=True,
            ),
            _product(
                "B0B3F3TM6L",
                "Anker 737 Power Bank (PowerCore 24K)",
                Product.AwardBadge.NONE,
                "Charges laptops and phones with 140W output. The power bank our travel editors pack for long flight days.",
                "High wattage output\nCharges laptops\nDigital display\nSolid build",
                "Heavy for pocket carry\nPremium price for category",
                Decimal("94.99"),
            ),
            _product(
                "B0DZDC3WW5",
                "Logitech C920x HD Pro Webcam",
                Product.AwardBadge.UPGRADE_PICK,
                "Still the benchmark for video calls under $100. Sharp 1080p image, reliable autofocus, and wide software support.",
                "Reliable 1080p\nGood low-light for price\nUniversal compatibility\nPrivacy shutter",
                "Not 4K\nBuilt-in mics are just okay",
                Decimal("69.99"),
            ),
        ],
    },
]


BLOGS = [
    {
        "slug": "tote-vs-crossbody-which-bag",
        "title": "Tote vs. Crossbody: Which Everyday Bag Is Right for You?",
        "excerpt": "Capacity, comfort, and security — how to choose between the two most popular bag styles.",
        "body": """The tote versus crossbody debate isn't about fashion rules — it's about how you actually move through your day.

Totes win on capacity. If you carry a laptop, lunch, gym clothes, or kids' snacks, a structured tote with a reinforced bottom keeps everything organized and upright. Look for interior pockets so your keys don't sink to the bottom.

Crossbodies win on mobility. Hands-free carrying matters when you're pushing a stroller, holding coffee, or navigating transit. A crossbody with a wide strap distributes weight better than a thin chain.

Security is worth considering in crowded cities. Crossbodies worn in front are harder to pickpocket. Some totes offer zip closures and interior RFID pockets if security is a priority.

Many women own both and rotate by occasion. Commute days might call for a tote; weekends favor a smaller crossbody. The best bag is the one you'll actually carry — not the one that looks perfect in photos.""",
        "category_slug": "women",
        "author_name": "Rachel Kim",
    },
    {
        "slug": "work-travel-capsule-women",
        "title": "A 10-Piece Work Travel Capsule for Women",
        "excerpt": "Pack once, outfit twice a day — a practical formula for three-day business trips.",
        "body": """Business travel doesn't require a separate wardrobe. Ten well-chosen pieces create a week of polished outfits in a carry-on.

Start with two bottoms: one tailored trouser and one knee-length skirt in navy or black. Add three tops — a white blouse, a silk or knit shell, and a casual tee for downtime.

One blazer pulls everything together for meetings. A wrap dress works as a standalone outfit or layered over trousers.

Pack one comfortable closed-toe shoe for walking and one dressier option if dinners are on the schedule. Roll garments to reduce wrinkles and use packing cubes by outfit.

Jewelry should be minimal and versatile: small hoops, a watch, and one necklace that works with every neckline. Less packing means less decision fatigue — and more energy for the work you're traveling to do.""",
        "category_slug": "women",
        "author_name": "Jordan Ellis",
    },
    {
        "slug": "clean-beauty-starter-kit",
        "title": "A Clean Beauty Starter Kit That Won't Overwhelm You",
        "excerpt": "Swap one product at a time — the sensible path to cleaner formulas without wasting money.",
        "body": """Clean beauty marketing is loud, but the transition doesn't have to be all-or-nothing. Replace products as they run out, starting with items that stay on your skin longest.

Sunscreen and moisturizer touch your face daily — prioritize those first. Look for mineral SPF if chemical filters irritate you, and fragrance-free moisturizers if you have reactive skin.

Mascara and lipstick are sensible next swaps because eyes and lips are sensitive entry points. Many affordable brands now offer EWG-verified or dermatologist-tested lines.

Don't throw away working products to chase a label. "Clean" isn't regulated uniformly — read ingredient lists and patch-test new formulas.

Focus on performance first. A clean product you won't wear is still waste. Our drugstore makeup guide highlights picks that balance safety, price, and results.""",
        "category_slug": "cosmetics",
        "author_name": "Emma Walsh",
    },
    {
        "slug": "makeup-brush-care-guide",
        "title": "How to Clean Makeup Brushes (and How Often You Actually Should)",
        "excerpt": "Weekly washing prevents breakouts and extends brush life — here's the five-minute method.",
        "body": """Dirty brushes transfer oil, bacteria, and old pigment onto fresh makeup. If you're breaking out along your cheeks and jaw, your tools might be the culprit.

Wash foundation and concealer brushes weekly — they contact skin most directly. Eye brushes can go two weeks if you use them on powder products only.

Use gentle shampoo or dedicated brush cleanser. Wet bristles with lukewarm water, work cleanser through, rinse until water runs clear, and reshape bristles before drying flat on a towel.

Never soak the ferrule (metal part). Water loosens glue and shortens brush life.

Quick daily fix: spray bristles with 70% isopropyl alcohol between deep cleans. It dries fast and kills surface bacteria.

Replace brushes when bristles shed excessively or lose shape. A $8 brush that lasts two years beats a $40 brush you replace every six months.""",
        "category_slug": "cosmetics",
        "author_name": "Chloe Nguyen",
    },
    {
        "slug": "sustainable-fashion-on-budget",
        "title": "Sustainable Fashion on a Budget: What Actually Helps",
        "excerpt": "Buying less beats buying 'eco' — practical steps that don't require a new wardrobe.",
        "body": """Sustainability and affordability can coexist, but marketing often obscures the simplest truth: the most sustainable garment is one you'll wear for years.

Buy fewer, better basics. A $60 pair of jeans you wear 200 times costs less per wear than a $20 pair that stretches out in three months.

Shop secondhand for statement pieces and special occasions. Thrift and resale platforms extend garment life without manufacturing impact.

Care for what you own: cold washes, air drying, and prompt stain treatment dramatically extend clothing life. Mending a hem costs less than replacing pants.

When buying new, look for natural fibers, solid construction (tight stitches, finished seams), and brands with transparent supply chains — but don't let perfect be the enemy of good.

Our wardrobe basics guide focuses on versatile pieces designed for repeat wear, not one-season trends.""",
        "category_slug": "style",
        "author_name": "Alex Rivera",
    },
    {
        "slug": "color-coordination-outfits",
        "title": "Color Coordination 101: Outfits That Look Intentional",
        "excerpt": "Three simple rules for combining colors without a stylist — neutrals, accents, and repetition.",
        "body": """Color coordination isn't a talent — it's a system. Start with a neutral base: navy, black, white, camel, or gray. Neutrals mix without clashing and anchor louder pieces.

Add one accent color per outfit. A coral bag with a navy-and-white outfit reads deliberate; five competing colors read chaotic.

Repeat a color twice to tie an outfit together. Match your belt to your shoes, or pick up a thread from your scarf in your earrings.

When in doubt, monochromatic dressing — varying shades of one color — always looks sophisticated and requires minimal matching skill.

Keep a mental palette of colors that flatter your skin tone. Cool undertones often shine in jewel tones; warm undertones glow in earth tones. Rules bend — wear what makes you feel confident.""",
        "category_slug": "style",
        "author_name": "Victoria Chen",
    },
    {
        "slug": "mechanical-keyboard-starter-guide",
        "title": "Mechanical Keyboards: A Beginner's Guide for 2026",
        "excerpt": "Switches, layouts, and budgets — what to know before your first build or buy.",
        "body": """Mechanical keyboards feel better because each key has its own switch — tactile, clicky, or smooth linear. The right switch is personal; there's no universal best.

Tactile switches (like Brown) give a bump without loud clicks — great for shared offices. Clicky switches (Blue) are satisfying but noisy. Linear switches (Red) are smooth and popular for gaming.

Full-size boards include a number pad. TKL (tenkeyless) saves desk space. Compact 75% and 65% layouts trade keys for portability — learn the function layers before buying.

Hot-swappable boards let you change switches without soldering. Start there if you're experimenting.

Budget $60–100 for a solid prebuilt; enthusiast boards scale quickly. Our tech-under-$100 guide includes mice and accessories that pair well with a new keyboard setup.""",
        "category_slug": "it",
        "author_name": "Marcus Webb",
    },
    {
        "slug": "phone-accessories-worth-buying",
        "title": "Phone Accessories Worth Buying (and What's a Waste)",
        "excerpt": "Cases, chargers, and grips — skip the gimmicks and invest in these four categories.",
        "body": """The phone accessory aisle is full of impulse buys. Four categories actually improve daily use; the rest is mostly clutter.

A good case protects corners and raised edges around the screen. Slim TPU or hybrid cases beat bulky novelty designs. Replace when yellowing or cracks compromise protection.

Chargers: a reliable 20W+ USB-C brick and a braided cable last years. Avoid no-name fast chargers that overheat — stick to certified brands.

Screen protectors help resale value and prevent micro-scratches. Install carefully or pay a kiosk $10 — bubbles frustrate everyone.

PopSockets and phone grips reduce drop risk on large phones. Wireless chargers are convenient on desks but slower — they're a nice-to-have, not essential.

Skip diamond glass "military grade" marketing, overpriced cable bundles, and accessories that block your camera or ports. Buy once, buy sensibly.""",
        "category_slug": "it",
        "author_name": "Chris Lindholm",
    },
    {
        "slug": "toddler-travel-essentials",
        "title": "Toddler Travel Essentials That Fit in One Carry-On",
        "excerpt": "Snacks, entertainment, and sleep hacks for flights and road trips with a two-year-old.",
        "body": """Traveling with toddlers tests patience — and packing strategy. The goal is one bag of essentials you can reach without unpacking the entire suitcase.

Snacks are non-negotiable: pouches, crackers, and fruit that won't crush. Hungry toddlers don't care about your itinerary.

Screen time rules bend on planes. Load tablets with offline shows and bring wired headphones — Bluetooth pairing frustrates kids mid-tantrum.

A compact stroller or carrier depends on your destination. Cities favor carriers; resorts favor strollers for nap mobility.

Pack a change of clothes for you and the child in your personal item. Accidents happen at 30,000 feet.

Sleep aids: familiar lovey, sound machine app, and whatever blanket smells like home. Routine cues matter more than new gadgets.""",
        "category_slug": "baby-and-kid",
        "author_name": "Caitlin Giddings",
    },
    {
        "slug": "montessori-toys-home-guide",
        "title": "Montessori-Inspired Toys You Can Use at Home",
        "excerpt": "Open-ended play without the premium price tag — simple picks that support development.",
        "body": """Montessori toys aren't a brand — they're a philosophy. Choose simple, open-ended materials that let children lead play instead of pressing buttons for passive entertainment.

Wooden blocks, stacking cups, and shape sorters suit babies and toddlers across months of development. Rotate toys weekly to maintain interest without buying more.

Practical life tools — small pitchers, child-safe kitchen helpers, dressing frames — build independence and fine motor skills better than flashcards.

Avoid toys that do only one thing loudly. If it sings, lights up, and limits imagination, skip it.

You don't need expensive Montessori labels. Many mainstream toys follow the same principles at lower prices. Our baby picks guide highlights durable options under $100 that families actually use daily.""",
        "category_slug": "baby-and-kid",
        "author_name": "Joshua Lyon",
    },
]


class Command(BaseCommand):
    help = "Seed buying guides and blog articles for all editorial categories"

    def handle(self, *args, **options):
        guides_created = 0
        guides_updated = 0
        products_added = 0
        blogs_created = 0
        blogs_updated = 0

        for data in GUIDES:
            category = Category.objects.filter(slug=data["category_slug"]).first()
            if not category:
                self.stdout.write(self.style.WARNING(f"  ! No category: {data['category_slug']}"))
                continue

            guide, created = Guide.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "trust_text": data["trust_text"],
                    "intro_text": data["intro_text"],
                    "category": category,
                    "author_name": data["author_name"],
                    "featured_image_url": _guide_image(data["slug"]),
                    "is_featured": False,
                },
            )
            if created:
                guides_created += 1
                self.stdout.write(f"  + Guide [{category.name}] {data['title']}")
            else:
                guides_updated += 1

            for pdata in data["products"]:
                defaults = {
                    "name": pdata["name"],
                    "guide": guide,
                    "award_badge": pdata["award_badge"],
                    "description": pdata["description"],
                    "pros": pdata["pros"],
                    "cons": pdata["cons"],
                    "price": pdata["price"],
                    "original_price": pdata.get("original_price"),
                    "price_display": pdata["price_display"],
                    "merchant": Product.Merchant.AMAZON,
                    "image_url": pdata["image_url"],
                    "affiliate_url": pdata["affiliate_url"],
                    "is_daily_deal": pdata.get("is_daily_deal", False),
                }
                _, was_created = Product.objects.update_or_create(
                    asin=pdata["asin"],
                    defaults=defaults,
                )
                if was_created:
                    products_added += 1

        for data in BLOGS:
            category = Category.objects.filter(slug=data["category_slug"]).first()
            if not category:
                self.stdout.write(self.style.WARNING(f"  ! No category for blog: {data['title']}"))
                continue

            blog, created = BlogPost.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "excerpt": data["excerpt"],
                    "body": data["body"],
                    "featured_image_url": editorial_image_for_blog(data["slug"]),
                    "category": category,
                    "author_name": data["author_name"],
                    "published_at": timezone.now(),
                },
            )
            if created:
                blogs_created += 1
                self.stdout.write(f"  + Blog [{category.name}] {data['title'][:55]}")
            else:
                blogs_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {guides_created} new guides, {guides_updated} updated guides, "
                f"{products_added} new products, {blogs_created} new blogs, {blogs_updated} updated blogs."
            )
        )
        self.stdout.write(
            f"Totals: {Guide.objects.count()} guides, {BlogPost.objects.count()} blogs across "
            f"{Category.objects.count()} categories."
        )
