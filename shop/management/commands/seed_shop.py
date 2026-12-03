"""Populate the shop with the launch collection. Safe to run repeatedly."""

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from shop.models import Category, Product

CATEGORIES = [
    ('Ceramics', 'ceramics'),
    ('Textiles', 'textiles'),
    ('Lighting', 'lighting'),
    ('Furniture', 'furniture'),
    ('Objects', 'objects'),
]

PRODUCTS = [
    {
        'category': 'ceramics',
        'name': 'Vessel No. 3',
        'slug': 'vessel-no-3',
        'tagline': 'Hand-thrown stoneware, ash glaze',
        'description': (
            'Thrown on the wheel in a single sitting, then fired twice. The ash glaze '
            'settles into the throwing lines so each vessel carries the record of the hand '
            'that made it. Watertight, and quiet enough to hold a single branch.'
        ),
        'materials': 'Stoneware, wood-ash glaze',
        'dimensions': 'H 32 × Ø 18 cm',
        'origin': 'Thrown in Kigali',
        'price': '185.00',
        'image': 'shop/img/vessel-no-3.jpg',
        'image_alt': 'shop/img/vessel-no-3-2.jpg',
        'featured': True,
        'sort_order': 1,
    },
    {
        'category': 'ceramics',
        'name': 'Kiln Cup',
        'slug': 'kiln-cup',
        'tagline': 'A daily cup with a soft, unglazed foot',
        'description': (
            'A generous cup for slow mornings. The rim is thinned by hand so it meets the '
            'lip softly; the foot is left unglazed and sanded smooth. Holds 300 ml.'
        ),
        'materials': 'Stoneware, satin glaze',
        'dimensions': 'H 9 × Ø 8.5 cm · 300 ml',
        'origin': 'Thrown in Kigali',
        'price': '48.00',
        'image': 'shop/img/kiln-cup.jpg',
        'image_alt': 'shop/img/kiln-cup-2.jpg',
        'sort_order': 2,
    },
    {
        'category': 'textiles',
        'name': 'Linen Throw',
        'slug': 'linen-throw',
        'tagline': 'Stonewashed European flax, hand-hemmed',
        'description': (
            'Woven from long-staple flax and stonewashed until it falls like water. Wide '
            'enough to cover two, light enough to leave out all summer. Softens with every wash.'
        ),
        'materials': '100% European flax linen',
        'dimensions': '140 × 220 cm',
        'origin': 'Woven in Lithuania',
        'price': '240.00',
        'image': 'shop/img/linen-throw.jpg',
        'image_alt': 'shop/img/linen-throw-2.jpg',
        'sort_order': 3,
    },
    {
        'category': 'lighting',
        'name': 'Brass Task Lamp',
        'slug': 'brass-task-lamp',
        'tagline': 'Solid brass, articulated arm',
        'description': (
            'A desk lamp with the weight of a small sculpture. The arm pivots on a single '
            'joint and holds its position without a clamp. Left unlacquered so the brass '
            'darkens where your hand rests.'
        ),
        'materials': 'Unlacquered solid brass, fabric cord',
        'dimensions': 'H 42 × W 18 cm · 2 m cord',
        'origin': 'Assembled in Nairobi',
        'price': '420.00',
        'image': 'shop/img/brass-task-lamp.jpg',
        'image_alt': 'shop/img/brass-task-lamp-2.jpg',
        'featured': True,
        'sort_order': 4,
    },
    {
        'category': 'furniture',
        'name': 'Ash Stool',
        'slug': 'ash-stool',
        'tagline': 'Solid ash, three legs, no hardware',
        'description': (
            'Cut from a single board of ash and joined without a single screw. Low enough '
            'to sit beside a bed, sturdy enough to stand on. Finished with hard wax oil that '
            'can be refreshed at home.'
        ),
        'materials': 'Solid ash, hard wax oil',
        'dimensions': 'H 45 × Ø 34 cm',
        'origin': 'Made in Kigali',
        'price': '360.00',
        'image': 'shop/img/ash-stool.jpg',
        'image_alt': 'shop/img/ash-stool-2.jpg',
        'sort_order': 5,
    },
    {
        'category': 'objects',
        'name': 'Stone Study',
        'slug': 'stone-study',
        'tagline': 'River stones, hand-polished over days',
        'description': (
            'A small arrangement of stones gathered from one riverbed and polished by hand '
            'until they hold the light. Each set is different; the photograph shows the '
            'shape of the set you will receive.'
        ),
        'materials': 'River stone, beeswax',
        'dimensions': 'Five stones · 6–14 cm',
        'origin': 'Gathered in Musanze',
        'price': '95.00',
        'image': 'shop/img/stone-study.jpg',
        'image_alt': 'shop/img/stone-study-2.jpg',
        'sort_order': 6,
    },
]


class Command(BaseCommand):
    help = 'Create the launch collection of categories and products.'

    @transaction.atomic
    def handle(self, *args, **options):
        categories = {}
        for order, (name, slug) in enumerate(CATEGORIES):
            category, _ = Category.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'sort_order': order},
            )
            categories[slug] = category

        for data in PRODUCTS:
            defaults = {key: value for key, value in data.items() if key != 'category'}
            defaults['category'] = categories[data['category']]
            defaults['price'] = Decimal(data['price'])
            Product.objects.update_or_create(slug=data['slug'], defaults=defaults)

        self.stdout.write(self.style.SUCCESS(
            f'Collection ready: {len(PRODUCTS)} products in {len(CATEGORIES)} categories.'
        ))
