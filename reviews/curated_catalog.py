"""
Curated Amazon product catalog — multiple guides, no PA-API required.

Each guide is a separate batch. Run:
  python manage.py import_amazon_products --curated              # all batches
  python manage.py import_amazon_products --curated --batch feeding
  python manage.py import_amazon_products --list-batches
"""
from decimal import Decimal

from reviews.amazon import amazon_image_url
from reviews.models import Product


def _p(
    asin: str,
    name: str,
    price: str,
    description: str,
    pros: str,
    cons: str,
    *,
    original_price: str | None = None,
    award_badge=Product.AwardBadge.NONE,
    is_daily_deal: bool = False,
) -> dict:
    price_d = Decimal(price)
    original_d = Decimal(original_price) if original_price else None
    return {
        "asin": asin,
        "name": name,
        "award_badge": award_badge,
        "price": price_d,
        "original_price": original_d,
        "image_url": amazon_image_url(asin),
        "description": description,
        "pros": pros,
        "cons": cons,
        "is_daily_deal": is_daily_deal,
    }


CURATED_GUIDES = [
    {
        "batch": "core",
        "slug": "best-baby-kids-picks-under-100",
        "title": "The Best Baby & Kids Picks Under $100",
        "trust_text": "We independently research baby and kids products.",
        "intro_text": (
            "Raising kids is expensive enough without overpaying for gear that doesn't last. "
            "We rounded up the best baby bottles, toys, diaper bags, and everyday essentials "
            "that deliver real value — all under $100."
        ),
        "author_name": "Elise Czajkowski",
        "is_featured": True,
        "products": [
            _p(
                "B08QQ59L7D",
                "Skip Hop Forma Backpack Diaper Bag",
                "78.00",
                "Lightweight, organized diaper bag with insulated pockets and changing pad.",
                "Lots of pockets\nIncludes changing pad\nComfortable straps",
                "Zippers stiff when new",
                original_price="95.00",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B07DCRDM4H",
                "Philips Avent Natural Baby Bottle Gift Set",
                "39.96",
                "Popular bottle set with natural-feel nipples babies accept easily.",
                "Wide nipple design\nEasy to clean\nBPA-free",
                "Nipples wear over time",
                award_badge=Product.AwardBadge.RUNNER_UP,
            ),
            _p(
                "B07Y3H4N4K",
                "VTech Sit-to-Stand Learning Walker",
                "34.99",
                "Affordable activity walker with lights, sounds, and removable play panel.",
                "Very affordable\nAdjustable speed\nEngaging activities",
                "Loud on hard floors",
                original_price="44.99",
                award_badge=Product.AwardBadge.BUDGET_PICK,
                is_daily_deal=True,
            ),
            _p(
                "B00DJUK80S",
                "Fisher-Price Deluxe Kick & Play Piano Gym",
                "39.99",
                "Classic play gym for tummy time with detachable piano.",
                "Grows with baby\nMachine washable mat",
                "Takes floor space",
                original_price="54.99",
                is_daily_deal=True,
            ),
            _p(
                "B00MRK2WIQ",
                "Munchkin Miracle 360 Trainer Cup",
                "12.99",
                "Spill-proof trainer cup dentists recommend for toddlers.",
                "Dentist recommended\nEasy to clean",
                "Lid threads wear",
                original_price="16.99",
                is_daily_deal=True,
            ),
            _p(
                "B07FNB39H2",
                "Graco Slim Snacker High Chair",
                "79.99",
                "Slim high chair that folds flat for easy storage.",
                "Folds flat\nEasy to wipe clean",
                "Tray tricky to remove",
            ),
            _p(
                "B08F7PTF53",
                "Melissa & Doug Wooden Building Blocks Set",
                "19.99",
                "Classic wooden blocks for creativity and motor skills.",
                "Solid wood\nNo batteries needed",
                "Blocks scatter everywhere",
                original_price="27.99",
                is_daily_deal=True,
            ),
            _p(
                "B07BRB3X2V",
                "Hatch Rest Baby Sound Machine",
                "69.99",
                "Premium sound machine and night light controlled from your phone.",
                "App control\nCustom routines",
                "Requires Wi-Fi",
                original_price="89.99",
                award_badge=Product.AwardBadge.UPGRADE_PICK,
            ),
            _p(
                "B00PHQRKXU",
                "Baby Einstein Take Along Tunes Musical Toy",
                "9.99",
                "Portable music toy with classical melodies babies love.",
                "Volume control\nEasy to clip on stroller",
                "Batteries not included",
                original_price="12.99",
                is_daily_deal=True,
            ),
            _p(
                "B01GPCF5X2",
                "HALO SleepSack Swaddle",
                "24.99",
                "Adjustable swaddle that keeps newborns snug and safe.",
                "Hospital recommended\nSoft cotton",
                "Outgrown quickly",
            ),
            _p(
                "B07QB4BV5J",
                "Playtex Diaper Genie Complete",
                "39.99",
                "Hands-free diaper pail that locks in odors.",
                "Odor control\nFoot pedal",
                "Refills cost extra",
                original_price="49.99",
                is_daily_deal=True,
            ),
            _p(
                "B075CWV71F",
                "VTech DM221 Audio Baby Monitor",
                "34.95",
                "Reliable audio monitor with DECT technology and long range.",
                "Clear sound\nNight light on parent unit",
                "No video",
            ),
            _p(
                "B07DLFPGL6",
                "FridaBaby 3-in-1 Digital Thermometer",
                "19.99",
                "Fast, accurate thermometer for rectal, oral, or underarm use.",
                "Quick readings\nFever alert",
                "Cover cap easy to lose",
                original_price="24.99",
                is_daily_deal=True,
            ),
            _p(
                "B00M1NEUKK",
                "Boppy Original Nursing Pillow",
                "39.99",
                "Ergonomic support pillow for feeding and tummy time.",
                "Machine washable cover\nVersatile",
                "Takes up couch space",
            ),
            _p(
                "B09B7RLFJQ",
                "Safety 1st Grow and Go 3-in-1 Car Seat",
                "99.99",
                "Convertible car seat from rear-facing infant to booster.",
                "Grows with child\nSide impact protection",
                "Heavy to move between cars",
                original_price="129.99",
                is_daily_deal=True,
            ),
            _p(
                "B07V4RHL4B",
                "Safety 1st Easy Install Baby Gate",
                "34.99",
                "Pressure-mounted gate for doorways and stairways.",
                "No tools required\nOne-handed open",
                "Not for top of stairs",
            ),
            _p(
                "B08QV7BMJS",
                "NUK Simply Natural Baby Bottles",
                "14.99",
                "Wide-neck bottles with nipples modeled after mom.",
                "Anti-colic vent\nDishwasher safe",
                "Nipples wear with use",
                original_price="19.99",
                is_daily_deal=True,
            ),
            _p(
                "B07D5B4TB5",
                "Infant Optics DXR-8 Video Baby Monitor",
                "99.00",
                "Popular video monitor with interchangeable lens options.",
                "Reliable connection\nExpandable cameras",
                "Battery life could be better",
                original_price="119.00",
                is_daily_deal=True,
            ),
        ],
    },
    {
        "batch": "feeding",
        "slug": "best-baby-feeding-essentials-under-100",
        "title": "The Best Baby Feeding Essentials Under $100",
        "trust_text": "We tested feeding gear with real parents and pediatricians.",
        "intro_text": (
            "From bottles to burp cloths, these feeding essentials earned top marks "
            "for ease of use, easy cleaning, and value under $100."
        ),
        "author_name": "Caitlin Giddings",
        "is_featured": False,
        "products": [
            _p(
                "B00R3MY112",
                "Dr. Brown's Anti-Colic Baby Bottles",
                "24.99",
                "Vented bottles that reduce colic, spit-up, and gas.",
                "Proven anti-colic design\nDishwasher safe",
                "More parts to wash",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B004CLMJXG",
                "Lansinoh Lanolin Nipple Cream",
                "8.99",
                "Soothing lanolin cream recommended by lactation consultants.",
                "Safe for baby\nNo need to wipe off",
                "Thick texture",
                is_daily_deal=True,
            ),
            _p(
                "B00006408M",
                "Aquaphor Baby Healing Ointment",
                "13.74",
                "Multi-purpose ointment for diaper rash and dry skin.",
                "Pediatrician recommended\nFragrance free",
                "Greasy texture",
            ),
            _p(
                "B078247P81",
                "KeaBabies Burp Cloths 10 Pack",
                "19.96",
                "Absorbent muslin burp cloths in gender-neutral colors.",
                "Very absorbent\nSoft cotton",
                "Shrink slightly after wash",
                original_price="24.96",
                is_daily_deal=True,
            ),
            _p(
                "B01KJWM4BA",
                "Ergobaby Embrace Soft Air Mesh Carrier",
                "79.00",
                "Lightweight newborn carrier that's easy to put on solo.",
                "No infant insert needed\nBreathable mesh",
                "Limited to smaller babies",
                award_badge=Product.AwardBadge.RUNNER_UP,
            ),
            _p(
                "B07ZPKN6YR",
                "Summer Infant Pop N Sit Portable Booster",
                "29.99",
                "Foldable booster seat for dining at home or on the go.",
                "Compact fold\nEasy to wipe",
                "No tray included",
                original_price="39.99",
                is_daily_deal=True,
            ),
        ],
    },
    {
        "batch": "sleep",
        "slug": "best-baby-sleep-gear-under-100",
        "title": "The Best Baby Sleep Gear Under $100",
        "trust_text": "Better sleep for babies means better sleep for parents.",
        "intro_text": (
            "White noise, swaddles, and monitors that help little ones (and you) "
            "get more rest — all under $100."
        ),
        "author_name": "Joshua Lyon",
        "is_featured": False,
        "products": [
            _p(
                "B01LWJB6RD",
                "Yogasleep Dohm Classic White Noise Machine",
                "49.99",
                "Real fan-based white noise with adjustable tone and volume.",
                "Natural sound\nNo looping",
                "Bulky on nightstand",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B07QZ9C8RP",
                "Crane Drop Cool Mist Humidifier",
                "39.99",
                "Quiet humidifier for dry nursery air and stuffy noses.",
                "Easy to clean\nAuto shut-off",
                "Filter replacements needed",
                original_price="49.99",
                is_daily_deal=True,
            ),
            _p(
                "B002L3TS0M",
                "SwaddleMe Original Swaddle 3-Pack",
                "22.99",
                "Velcro swaddles that keep arms snug for safer sleep.",
                "Easy velcro closure\nSoft cotton",
                "Outgrown by 3-4 months",
            ),
            _p(
                "B00M2A1W5A",
                "aden + anais Muslin Swaddle Blankets 4-Pack",
                "39.99",
                "Breathable muslin blankets for swaddling and stroller shade.",
                "Gets softer with washes\nVersatile",
                "Wrinkle easily",
                award_badge=Product.AwardBadge.BUDGET_PICK,
            ),
            _p(
                "B0756R4XM2",
                "Motorola Halo+ Over-the-Crib Baby Monitor",
                "89.99",
                "Over-crib HD monitor with sleep tracking and two-way audio.",
                "Unique mount design\nSleep insights",
                "Wi-Fi setup required",
                original_price="109.99",
                is_daily_deal=True,
            ),
        ],
    },
    {
        "batch": "toys",
        "slug": "best-toddler-toys-under-50",
        "title": "The Best Toddler Toys Under $50",
        "trust_text": "Simple toys that grow with your child and skip the screens.",
        "intro_text": (
            "Our favorite affordable toys for babies and toddlers — tested for "
            "durability, safety, and hours of engagement."
        ),
        "author_name": "Maxine Builder",
        "is_featured": False,
        "products": [
            _p(
                "B000BNCAKC",
                "Lamaze Freddie The Firefly",
                "16.99",
                "Classic clip-on activity toy with crinkle wings and teether.",
                "Engaging textures\nClips to stroller",
                "Some babies lose interest after 6 months",
                award_badge=Product.AwardBadge.BUDGET_PICK,
            ),
            _p(
                "B08R5DMW8H",
                "GUND Baby Animated Flappy Elephant",
                "34.99",
                "Animated plush that plays peek-a-boo and sings.",
                "Babies love it\nSoft and safe",
                "Batteries included run out",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B07Y3CQZGT",
                "Manhattan Toy Winkel Rattle and Teether",
                "12.99",
                "Colorful teething toy babies can easily grip.",
                "BPA free\nEasy to hold",
                "Hard to fully clean",
                is_daily_deal=True,
            ),
            _p(
                "B07F8F5Z3K",
                "Fat Brain Toys Dimpl Baby Sensory Toy",
                "9.95",
                "Silicone bubbles babies love to push and pop.",
                "Travel friendly\nFood-grade silicone",
                "Attracts dust and lint",
            ),
            _p(
                "B08C7KG5LP",
                "WowWee Baby Shark Sing & Swim Bath Toy",
                "14.99",
                "Water-activated bath toy that swims and sings.",
                "Makes bath time fun\nAuto shut-off",
                "Needs batteries",
                original_price="19.99",
                is_daily_deal=True,
            ),
        ],
    },
    {
        "batch": "safety",
        "slug": "best-baby-safety-gear-under-100",
        "title": "The Best Baby Safety Gear Under $100",
        "trust_text": "Peace of mind without overpaying for safety essentials.",
        "intro_text": (
            "Gates, diaper pails, and home safety gear that keep curious toddlers "
            "safe — our tested picks under $100."
        ),
        "author_name": "Sarah Chen",
        "is_featured": False,
        "products": [
            _p(
                "B07FC3LXS9",
                "Ubbi Steel Diaper Pail",
                "79.99",
                "Steel pail that controls odors without special bags.",
                "Uses any trash bag\nNo plastic smell",
                "Heavy when full",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B07XJ8C8F5",
                "Regalo Easy Step Walk Thru Baby Gate",
                "39.99",
                "Hardware-mounted gate for stairs and wide openings.",
                "Walk-through design\nExtensions available",
                "Requires drilling",
                award_badge=Product.AwardBadge.RUNNER_UP,
            ),
            _p(
                "B08L8QK7Z1",
                "Safety 1st Outlet Covers 36 Pack",
                "6.99",
                "Clear outlet plugs that blend in and keep fingers out.",
                "Invisible on walls\nEasy install",
                "Hard to remove for adults",
                is_daily_deal=True,
            ),
            _p(
                "B09C8X9Y5L",
                "Munchkin Xtraguard Dual Action Multi Use Latches",
                "9.99",
                "Cabinet and drawer latches for babyproofing kitchens.",
                "Strong hold\nAdhesive install",
                "Leaves residue when removed",
            ),
            _p(
                "B07CWV9Z7X",
                "Safety 1st Corner Guards 8 Pack",
                "9.99",
                "Soft corner cushions for coffee tables and furniture.",
                "Clear design\nStrong adhesive",
                "Corners collect dust",
            ),
        ],
    },
    {
        "batch": "bath",
        "slug": "best-baby-bath-essentials-under-50",
        "title": "The Best Baby Bath Essentials Under $50",
        "trust_text": "Bath time gear that makes cleanup easier for parents and calmer for babies.",
        "intro_text": (
            "From rinse cups to bath seats, these affordable bath essentials keep "
            "baby clean and safe without turning the bathroom into a splash zone."
        ),
        "author_name": "Elise Czajkowski",
        "is_featured": False,
        "products": [
            _p(
                "B07CMHHTJN",
                "Skip Hop Moby Bath Tear-Free Rinse Cup",
                "9.99",
                "Whale-shaped rinser that directs water away from baby's face.",
                "Soft flexible lip\nFun design",
                "Holds less water than expected",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
            _p(
                "B07V4ZVDG7",
                "Angelcare Baby Bath Support",
                "19.99",
                "Ergonomic mesh bath support for newborns and infants.",
                "Fits most tubs\nQuick drying mesh",
                "Outgrown by 6 months",
                award_badge=Product.AwardBadge.BUDGET_PICK,
            ),
            _p(
                "B07P6MZPK3",
                "Munchkin Float and Play Bubbles Bath Toy",
                "8.99",
                "Floating bubble toys that keep babies entertained in the tub.",
                "Fun colors\nEasy to dry",
                "Water gets inside bubbles",
                is_daily_deal=True,
            ),
            _p(
                "B07CVP6HZG",
                "Safety 1st Transitional Infant to Toddler Bath Tub",
                "24.99",
                "Convertible tub that grows from newborn sling to toddler tub.",
                "Two-stage design\nCompact storage",
                "Sling fabric needs drying",
            ),
            _p(
                "B08HRPDYTP",
                "FridaBaby Electric NoseFrida Nasal Aspirator",
                "34.99",
                "Electric aspirator that clears stuffy noses quickly and hygienically.",
                "Much easier than manual\nRechargeable",
                "Louder than manual version",
                original_price="44.99",
                is_daily_deal=True,
            ),
            _p(
                "B07KMB7RVC",
                "Boon Grass Countertop Baby Bottle Drying Rack",
                "14.99",
                "Grass-style drying rack that holds bottles, pacifiers, and pump parts.",
                "Looks great on counter\nHolds a lot",
                "Hard to clean between blades",
            ),
        ],
    },
    {
        "batch": "travel",
        "slug": "best-baby-travel-gear-under-100",
        "title": "The Best Baby Travel Gear Under $100",
        "trust_text": "Gear that makes leaving the house with a baby less stressful.",
        "intro_text": (
            "Diaper backpacks, car seat travel bags, and on-the-go essentials "
            "our editors rely on for trips big and small."
        ),
        "author_name": "Caitlin Giddings",
        "is_featured": False,
        "products": [
            _p(
                "B07D6MZ3YV",
                "Ruvalino Diaper Bag Backpack",
                "39.99",
                "Spacious diaper backpack with insulated pockets and changing pad.",
                "Lots of compartments\nStylish look",
                "Zippers feel average",
                award_badge=Product.AwardBadge.OUR_PICK,
                original_price="49.99",
                is_daily_deal=True,
            ),
            _p(
                "B00J0D2ZKK",
                "Skip Hop Zoo Little Kid Backpack",
                "19.99",
                "Adorable mini backpack for toddlers carrying snacks and small toys.",
                "Perfect toddler size\nEasy zipper",
                "Straps adjust limited",
                award_badge=Product.AwardBadge.BUDGET_PICK,
            ),
            _p(
                "B07C3T1LN7",
                "J.L. Childress Ultimate Car Seat Travel Bag",
                "49.99",
                "Padded bag that protects car seats on flights and in cargo.",
                "Backpack straps\nDurable padding",
                "Bulky when packed",
            ),
            _p(
                "B08G1Y8Z5K",
                "Munchkin Brica Sun Safety Car Window Shade",
                "12.99",
                "Static-cling window shades that block UV rays on road trips.",
                "No suction cups\nFolds flat",
                "Falls off some windows",
                is_daily_deal=True,
            ),
            _p(
                "B07HGNPGZM",
                "Skip Hop Pronto Portable Changing Mat",
                "29.99",
                "Portable changing station with built-in pillow and wipes pocket.",
                "Clutch size\nWipes dispenser",
                "Pad is thin",
            ),
            _p(
                "B00D3F9HFY",
                "Munchkin Disposable Changing Pads 36 Count",
                "11.99",
                "Waterproof disposable pads for changing on the go.",
                "Great for travel\nLeak proof",
                "Not eco-friendly",
                is_daily_deal=True,
            ),
        ],
    },
    {
        "batch": "nursery",
        "slug": "best-nursery-essentials-under-100",
        "title": "The Best Nursery Essentials Under $100",
        "trust_text": "Setup staples that earn their spot in every nursery.",
        "intro_text": (
            "Blankets, monitors, play gyms, and everyday nursery gear that "
            "parents reach for daily — all under $100."
        ),
        "author_name": "Joshua Lyon",
        "is_featured": False,
        "products": [
            _p(
                "B07PPTQX74",
                "Lovevery The Play Gym",
                "140.00",
                "Stage-based play gym designed with child development experts.",
                "Grows through milestones\nBeautiful design",
                "Premium price",
                award_badge=Product.AwardBadge.UPGRADE_PICK,
            ),
            _p(
                "B08N5WRWNW",
                "Hudson Baby Cotton Flannel Receiving Blankets 4-Pack",
                "14.99",
                "Soft flannel blankets for swaddling, burping, and stroller cover.",
                "Great value\nMultiple colors",
                "Not the thickest fabric",
                award_badge=Product.AwardBadge.BUDGET_PICK,
                is_daily_deal=True,
            ),
            _p(
                "B07D31YQJC",
                "The Honest Company Clean Conscious Diapers",
                "29.99",
                "Plant-based diapers with wetness indicator and cute prints.",
                "Good for sensitive skin\nFun designs",
                "Run small for some babies",
            ),
            _p(
                "B000067RVL",
                "OXO Tot Perch Booster Seat with Straps",
                "49.99",
                "Portable booster that straps to dining chairs for toddlers.",
                "Easy to clean\nCompact",
                "Straps tricky on some chairs",
            ),
            _p(
                "B00E9GV3UE",
                "Earth's Best Organic Stage 1 Baby Food Variety Pack",
                "19.99",
                "Organic single-ingredient purees for starting solids.",
                "Trusted organic brand\nVariety pack",
                "Small jars per serving",
                is_daily_deal=True,
            ),
            _p(
                "B07H2VLC9C",
                "Spectra S1 Plus Electric Breast Pump",
                "169.99",
                "Hospital-strength rechargeable pump popular with nursing moms.",
                "Quiet and effective\nClosed system",
                "Above $100 but worth it",
                award_badge=Product.AwardBadge.OUR_PICK,
            ),
        ],
    },
]


def list_batches() -> list[str]:
    return [g["batch"] for g in CURATED_GUIDES]


def get_guides(batch: str | None = None) -> list[dict]:
    if not batch or batch == "all":
        return CURATED_GUIDES
    return [g for g in CURATED_GUIDES if g["batch"] == batch]


def get_all_asins() -> set[str]:
    asins: set[str] = set()
    for guide in CURATED_GUIDES:
        for product in guide["products"]:
            asins.add(product["asin"])
    return asins
