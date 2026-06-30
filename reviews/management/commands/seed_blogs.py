"""Seed editorial blog posts across all categories."""
from django.core.management.base import BaseCommand
from django.utils import timezone

from reviews.images import editorial_image_for_blog
from reviews.models import BlogPost, Category, Product


def _blog(
    slug,
    title,
    excerpt,
    body,
    category_slug,
    author,
    keywords=None,
    *,
    is_featured=False,
):
    return {
        "slug": slug,
        "title": title,
        "excerpt": excerpt,
        "body": body,
        "featured_image_url": editorial_image_for_blog(slug),
        "category_slug": category_slug,
        "author_name": author,
        "product_keywords": keywords or [],
        "is_featured": is_featured,
    }


BLOGS = [
    # —— Kids & Baby ——
    _blog(
        "nursery-essentials-new-parents",
        "5 Nursery Essentials Every New Parent Actually Needs",
        "Skip the clutter. These are the baby gear items our editors use daily — all under $100.",
        """Setting up a nursery can feel overwhelming. Store displays push dozens of gadgets, but most new parents only need a handful of well-chosen items.

After talking to pediatricians, experienced parents, and testing products ourselves, we narrowed the list to five essentials that earn their place in your home.

A good diaper bag is non-negotiable. You'll carry it everywhere for the first two years. Look for insulated bottle pockets, a wipe-clean changing pad, and comfortable straps.

Sound machines help babies (and parents) sleep through the night. White noise mimics the womb and masks household sounds that might startle a light sleeper.

Play gyms support tummy time and sensory development from week one. Choose one with detachable toys so it grows with your baby.

Finally, don't overspend on bottles before your baby arrives. Start with a small set of highly rated bottles and expand once you know what your little one prefers.""",
        "baby-and-kid",
        "Caitlin Giddings",
        ["diaper", "hatch", "fisher", "avent"],
    ),
    _blog(
        "best-budget-baby-toys",
        "The Best Budget Baby Toys That Actually Hold Their Attention",
        "You don't need expensive electronics. These affordable picks keep babies engaged for months.",
        """Babies don't need the latest smart toy with an app. The best playthings are simple, safe, and designed for developmental stages.

Wooden blocks remain unbeatable for toddlers. They build fine motor skills, creativity, and hand-eye coordination without screens or batteries.

Activity walkers bridge the gap between sitting and walking. Choose one with adjustable speed and a removable play panel for floor play.

For under $20, stacking cups and soft books deliver hours of exploration. Rotate toys weekly to keep things fresh without buying more.

Our editors tested these picks with real families. Every recommendation costs under $100 and holds up to daily use.""",
        "baby-and-kid",
        "Joshua Lyon",
        ["block", "walker", "vtech", "melissa"],
    ),
    _blog(
        "daily-deals-worth-buying",
        "Today's Best Deals: What We'd Actually Buy",
        "Not every sale is worth it. These discounted picks passed our quality bar.",
        """Sale season brings endless discounts, but most aren't worth your money. We track prices on products we've already tested and recommend.

A good deal has three qualities: it's a product we'd recommend at full price, the discount is meaningful (at least 15% off), and it's sold by a reputable seller.

Baby gear deals are especially common right now. Bottles, trainer cups, and play gyms frequently drop below their usual price — perfect for stocking up or gifting.

Tech deals on headphones and accessories rotate weekly. We only feature items with strong review scores and reliable return policies.

Bookmark our daily deals section and check back often. We update picks as prices change.""",
        "baby-and-kid",
        "Maxine Builder",
        ["munchkin", "nuk", "fisher", "huggies"],
        is_featured=True,
    ),
    _blog(
        "baby-sleep-routine-guide",
        "How to Build a Baby Sleep Routine That Actually Works",
        "Pediatric sleep consultants share the simple habits that help newborns (and parents) rest better.",
        """Sleep deprivation is the hardest part of early parenthood. A consistent routine won't fix every rough night, but it gives your baby predictable cues that bedtime is coming.

Start with a short wind-down: dim lights, a warm bath, and a feeding in the same order each night. Keep the room cool and use white noise at a safe volume.

Swaddles work for many newborns but transition out once rolling starts. Sleep sacks are a safer long-term option.

Avoid overstimulating play in the hour before bed. The goal is calm, not entertaining.

If your baby wakes frequently, check basics first: hunger, diaper, temperature, and whether the sleep environment is safe and comfortable. When in doubt, ask your pediatrician.""",
        "baby-and-kid",
        "Elena Morales",
        ["hatch", "swaddle", "halosleepsack"],
    ),
    _blog(
        "feeding-gear-first-year",
        "Feeding Gear for the First Year: What to Buy and When",
        "From bottles to sippy cups — a month-by-month guide to baby feeding essentials.",
        """You don't need every feeding gadget on the market. Most families do fine with a small set of bottles, burp cloths, and a comfortable nursing pillow if breastfeeding.

Newborns often prefer slow-flow nipples. Buy two brands in small quantities before committing to a full set.

Around six months, introduce a trainer cup with handles. Look for spill-resistant designs that are easy to disassemble and clean.

High chairs matter once solids begin. A footrest and adjustable tray help with posture and reduce mess.

Walmart and Amazon both stock trusted brands like Philips Avent and NUK at competitive prices — compare before you buy.""",
        "baby-and-kid",
        "Priya Shah",
        ["avent", "nuk", "boppy", "graco"],
    ),
    # —— Women ——
    _blog(
        "everyday-bag-essentials-women",
        "The Everyday Bag Essentials Every Woman Should Own",
        "From work totes to crossbodies — how to pick one bag that works for real life.",
        """The perfect everyday bag holds your phone, wallet, keys, and whatever else you actually carry — without weighing you down.

For work, look for a structured tote with a laptop sleeve and interior pockets. Leather or vegan leather in neutral tones pairs with most outfits.

Weekend errands call for a crossbody: hands-free, secure, and small enough that you won't accumulate clutter.

Quality hardware matters. Zippers should glide smoothly and straps should be reinforced at stress points.

Invest in one great bag rather than three mediocre ones. A well-made piece lasts years and often costs less per use than fast fashion alternatives.""",
        "women",
        "Amanda Torres",
    ),
    _blog(
        "comfortable-work-shoes-guide",
        "Comfortable Work Shoes That Still Look Polished",
        "Standing or walking all day? These styles balance support with a professional look.",
        """Comfort and style aren't opposites — but finding work shoes that deliver both takes research.

Look for arch support, a cushioned insole, and a heel height you can actually walk in. Block heels and low wedges often beat stilettos for all-day wear.

Leather uppers breathe better than synthetic materials. If you're on your feet, consider styles with room for orthotic inserts.

Rotate between two pairs during the week. Shoes need time to dry and recover their cushioning.

Break in new shoes at home before a long workday. Blister prevention beats blister treatment every time.""",
        "women",
        "Rachel Kim",
    ),
    _blog(
        "self-care-routine-busy-women",
        "A 15-Minute Self-Care Routine for Busy Women",
        "Small habits that fit between meetings, school runs, and everything else.",
        """Self-care doesn't require a spa day. Fifteen intentional minutes can reset your mood and energy.

Start with skincare basics: cleanse, moisturize, sunscreen in the morning. Consistency beats a ten-step routine you'll abandon.

Keep a lip balm and hand cream at your desk. Dry air and frequent washing wreck skin in winter.

Movement counts — a short walk, stretching, or dancing to one song while dinner cooks.

Protect your sleep like a meeting you can't cancel. Screens off thirty minutes before bed when possible.""",
        "women",
        "Jordan Ellis",
    ),
    _blog(
        "jewelry-styling-basics",
        "Jewelry Styling 101: Less Noise, More Intention",
        "How to layer necklaces, stack rings, and choose metals that work together.",
        """Great jewelry doesn't shout — it complements. Start with one focal piece and build around it.

Mixing metals is fine in 2026. Rose gold, silver, and yellow gold can coexist if textures and proportions feel balanced.

Layer necklaces at different lengths so pendants don't tangle. Delicate chains work better for daily wear than heavy statement pieces.

For work, stud earrings and a simple watch read polished without distraction.

Store pieces separately to prevent scratches. A small dish by the bed catches rings before sleep.""",
        "women",
        "Sofia Martinez",
    ),
    # —— Cosmetics ——
    _blog(
        "drugstore-makeup-must-haves",
        "Drugstore Makeup Must-Haves That Rival Luxury Brands",
        "Mascara, foundation, and lip color our editors buy on repeat — all under $20.",
        """Prestige price tags don't guarantee better results. Many drugstore formulas use the same manufacturers as high-end labels.

Mascara is the category where drugstore wins most often. Tubing and volumizing formulas at $12 often outperform $35 department store tubes.

For foundation, match undertone first, depth second. Test along your jaw in natural light when possible.

Cream blush and multi-use sticks simplify your routine and travel well.

Replace mascara every three months and sunscreen every year. Fresh product performs better and reduces irritation risk.""",
        "cosmetics",
        "Nina Patel",
    ),
    _blog(
        "sunscreen-face-guide-2026",
        "The Best Face Sunscreens for Every Skin Type (2026)",
        "SPF you'll actually wear daily — lightweight, no white cast, works under makeup.",
        """Daily sunscreen is the single best anti-aging product you can use. The trick is finding one you'll apply every morning.

Oily skin: gel or fluid formulas labeled oil-free. Dry skin: look for SPF with hyaluronic acid or ceramides.

Mineral filters (zinc oxide, titanium dioxide) suit sensitive skin. Chemical filters often feel lighter on darker skin tones when formulated well.

Apply a nickel-sized amount to face and neck. Reapply every two hours if you're outdoors.

Makeup wearers should try SPF designed as a primer base — it reduces pilling and extends wear.""",
        "cosmetics",
        "Dr. Leila Hassan",
    ),
    _blog(
        "skincare-routine-minimalist",
        "The Minimalist Skincare Routine That Actually Works",
        "Cleanser, treatment, moisturizer, SPF — cut the rest until you need it.",
        """Ten-step routines sell products; they don't always sell results. Most people need four steps.

Cleanse gently — over-washing strips skin and triggers more oil production. Use lukewarm water.

Vitamin C in the morning brightens and supports sunscreen. Retinol at night helps texture and fine lines — start slow, once or twice weekly.

Moisturizer locks in hydration. Even oily skin needs it.

If something stings consistently, stop using it. Skincare should not hurt.""",
        "cosmetics",
        "Emma Walsh",
    ),
    _blog(
        "best-lip-products-dry-lips",
        "Best Lip Products for Dry, Chapped Lips",
        "Balms, masks, and habits that heal lips instead of just coating them.",
        """Lip balm addiction is real — but some formulas make dryness worse by creating dependency on occlusive layers.

Look for humectants (hyaluronic acid, glycerin) plus occlusives (shea butter, petrolatum) in the same product.

Exfoliate gently once or twice a week with a sugar scrub or soft toothbrush — not daily.

Drink water and run a humidifier in heated rooms. Lips reflect overall hydration.

Stop licking your lips. Saliva evaporates and leaves skin drier than before.""",
        "cosmetics",
        "Chloe Nguyen",
    ),
    # —— Style ——
    _blog(
        "capsule-wardrobe-basics-2026",
        "How to Build a Capsule Wardrobe in 2026",
        "Fewer pieces, more outfits — a practical formula for everyday style.",
        """A capsule wardrobe isn't about owning nothing — it's about owning the right things.

Start with neutrals: navy, black, white, camel, and one accent color you love. Build outfits that mix without thinking.

Invest in fit. Tailoring a $40 blazer often beats buying a $200 one that hangs wrong.

The core list: well-fitting jeans, tailored trousers, white shirt, neutral tee, versatile jacket, comfortable shoes.

Shop your closet before buying new. Photograph combinations that work so you remember them.""",
        "style",
        "Morgan Blake",
    ),
    _blog(
        "best-jeans-every-body-type",
        "Finding Jeans That Fit Your Body Type",
        "Rise, stretch, and wash matter more than size on the label.",
        """Jean shopping frustrates everyone because sizing varies wildly between brands.

High rise supports the midsection and pairs well with tucked tops. Mid rise suits most body types. Low rise returns in fashion but isn't for everyone — wear what feels comfortable.

Stretch above 2% helps movement but too much elastane loses shape by afternoon. Look for 1–2% stretch in cotton-denim blends.

Dark washes dress up easily. Light washes skew casual. Distressing draws the eye — place it where you want attention.

Try the sit-down test in the fitting room. If waistbands dig or gaps appear, try another cut before another size.""",
        "style",
        "Taylor Brooks",
    ),
    _blog(
        "affordable-winter-layers",
        "Affordable Winter Layers That Look Expensive",
        "Coats, knits, and scarves that keep you warm without blowing the budget.",
        """Winter style is about layers — and the smartest layers aren't always the priciest.

A wool-blend coat in camel or charcoal elevates everything underneath. Check lining quality and button stitching before buying.

Fine-gauge turtlenecks layer under blazers without bulk. Buy two neutrals and one color.

Scarves add warmth at the neck where heat escapes fastest. Oversized wraps double as airplane blankets.

Boots need tread for ice and room for thick socks. Waterproof spray extends life on suede and nubuck.""",
        "style",
        "Alex Rivera",
    ),
    _blog(
        "office-style-casual-friday",
        "Office Style: From Monday Meetings to Casual Friday",
        "Dress codes are looser now — here's how to stay professional without a full suit.",
        """Modern offices rarely demand suits, but polished still matters.

Monday through Thursday: structured trousers or a midi skirt, closed-toe shoes, and one refined layer (blazer, cardigan, or clean jacket).

Casual Friday doesn't mean gym clothes. Dark jeans without distressing, clean sneakers or loafers, and a crisp top keep you credible.

Fit and grooming do more work than expensive labels. Ironed shirts, trimmed nails, and shoes in good condition signal professionalism.

When in doubt, match the smartest person on your team and dial back one notch.""",
        "style",
        "Victoria Chen",
    ),
    # —— IT ——
    _blog(
        "laptop-buying-guide-2026",
        "How to Choose the Right Laptop in 2026 (Without Overspending)",
        "Mac or Windows? Ultrabook or budget? Our editors break down what matters — and what doesn't.",
        """Buying a laptop in 2026 means navigating M-series MacBooks, OLED Windows machines, and budget options that punch above their weight.

Start with how you'll use it. Students and office workers need all-day battery and a comfortable keyboard. Creatives need RAM and a good display. Gamers need a discrete GPU.

For most people, a MacBook Air with Apple Silicon remains the default recommendation for anyone in the Apple ecosystem.

Windows users who want a premium experience should look at ultrabooks with OLED screens. Budget shoppers can find capable machines under $500 — just manage expectations on build quality and battery life.

Read our full buying guide for detailed picks with pros, cons, and current prices.""",
        "it",
        "Sarah Chen",
    ),
    _blog(
        "home-office-monitor-setup",
        "The Ideal Home Office Monitor Setup for Productivity",
        "Single vs dual screens, resolution, and ergonomics — what actually helps you focus.",
        """Your monitor affects posture, eye strain, and how much you get done.

For most desk work, 27 inches at 1440p is the sweet spot — sharp text without scaling headaches. Ultrawides replace dual monitors for some workflows.

Position the top of the screen at or slightly below eye level. Arm's length distance reduces neck craning.

Blue light filters help some people sleep better, but reducing evening screen time matters more.

Cable management and a monitor arm free desk space and make adjustments easy. Don't overlook the stand.""",
        "it",
        "David Okonkwo",
    ),
    _blog(
        "wireless-earbuds-under-50",
        "Best Wireless Earbuds Under $50 in 2026",
        "Solid sound, reliable Bluetooth, and a case that lasts the commute — without AirPods pricing.",
        """You don't need $200 earbuds for podcasts, calls, and gym sessions.

Look for IPX4 water resistance minimum for workouts. Battery life should exceed six hours per charge with 24+ in the case.

Codec support (AAC, aptX) improves quality on compatible phones. iPhone users benefit most from AAC; many Android phones like aptX.

Fit matters more than driver size. Try multiple ear tip sizes — a secure seal improves bass and noise isolation.

Read return policies before buying. Ear shape is personal and reviews can't predict your fit.""",
        "it",
        "Marcus Webb",
    ),
    _blog(
        "cloud-storage-backup-basics",
        "Cloud Storage and Backup Basics Everyone Should Know",
        "Google Drive, iCloud, OneDrive — how to protect photos and files before a hard drive dies.",
        """One backup is not enough. The 3-2-1 rule still applies: three copies, two media types, one off-site.

Cloud sync is not the same as backup. Deleted files can sync deletion across devices. Use a backup service with version history.

Photos and documents are irreplaceable. Prioritize those over large media libraries you can re-download.

Enable two-factor authentication on every cloud account. Your backup is only as secure as your password.

Test restores once a year. A backup you've never recovered from is a hope, not a plan.""",
        "it",
        "Anika Desai",
    ),
    _blog(
        "smart-home-starter-kit",
        "A Smart Home Starter Kit That Isn't Overwhelming",
        "Start with lights, a speaker, and a thermostat — skip the gadget overload.",
        """Smart homes fail when people buy too many incompatible devices at once.

Pick an ecosystem: Apple HomeKit, Google Home, or Amazon Alexa. Mixing works but adds friction.

Smart bulbs are the easiest entry point — schedule lights for security and wake-up routines without rewiring.

A voice speaker handles timers, music, and basic automation. Place one in the kitchen first.

Add devices only when you have a specific problem to solve. "Because it's cool" leads to unused apps and dead batteries.""",
        "it",
        "Chris Lindholm",
    ),
]


class Command(BaseCommand):
    help = "Seed blog posts across Kids & Baby, Women, Cosmetics, Style, and IT"

    def handle(self, *args, **options):
        created_count = 0
        updated_count = 0
        skipped = 0

        for data in BLOGS:
            category = Category.objects.filter(slug=data["category_slug"]).first()
            if not category:
                skipped += 1
                self.stdout.write(self.style.WARNING(f"  ! Skipped (no category): {data['title']}"))
                continue

            blog, created = BlogPost.objects.update_or_create(
                slug=data["slug"],
                defaults={
                    "title": data["title"],
                    "excerpt": data["excerpt"],
                    "body": data["body"],
                    "featured_image_url": data["featured_image_url"],
                    "category": category,
                    "author_name": data["author_name"],
                    "is_featured": data.get("is_featured", False),
                    "published_at": timezone.now(),
                },
            )

            products = []
            for kw in data["product_keywords"]:
                matches = Product.objects.filter(name__icontains=kw)[:2]
                products.extend(matches)

            if products:
                blog.recommended_products.set(list({p.id: p for p in products}.values()))

            if created:
                created_count += 1
                self.stdout.write(f"  + [{category.name}] {data['title'][:50]}")
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Done: {created_count} new, {updated_count} updated, {skipped} skipped "
                f"({BlogPost.objects.count()} total blogs)."
            )
        )
