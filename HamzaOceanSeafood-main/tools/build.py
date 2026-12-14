"""Build the four static GitHub Pages entry points from catalogue.json."""
from html import escape
import json
from pathlib import Path
from urllib.parse import quote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / 'catalogue.json').read_text(encoding='utf-8'))
CONFIG = DATA['business']
PRODUCTS = [p for p in DATA['products'] if p['image']]  # products without a confirmed tray photo stay hidden
HOME = 'https://rehanreo.github.io/HamzaOceanSeafood/'
BRAND = 'Hamza Ocean Seafood'
WHATSAPP = 'https://wa.me/' + CONFIG['whatsapp']
SECONDARY_WHATSAPP = 'https://wa.me/' + CONFIG['secondaryWhatsapp']
BULK_MINIMUM = CONFIG['bulkMinimumKg']
TEMPLATES = ROOT / 'tools' / 'templates'
CUTS = {
    'ask': ['Confirm with us'],
    'whole': ['Whole cleaned', 'Confirm with us'],
    'large': ['Whole cleaned', 'Fish slices / steaks', 'Boneless fillets', 'Boneless fish biscuits', 'Curry cut', 'Confirm with us'],
    'prawns': ['Whole', 'Cleaned & peeled', 'Confirm with us'],
}
CHIPS = {'ask': [], 'whole': ['Whole'], 'large': ['Whole', 'Steaks', 'Fillets', 'Biscuits'], 'prawns': ['Whole', 'Peeled']}
CUT_GUIDE = [
    ('guide-whole', 'Whole fish', 'The fish as it comes, scaled and cleaned. Ask about keeping the head and tail.', 'Roast, grill or fry whole'),
    ('steaks', 'Fish slices / steaks', 'Crosswise slices with the centre bone in. Tell us the thickness you want.', 'Pan-fry, grill or curry'),
    ('guide-fillet', 'Boneless fillets', 'Flesh cut away from the backbone and trimmed. Ask about skin-on or skin-off.', 'Pan-sear or portion for service'),
    ('guide-biscuit', 'Boneless fish biscuits', 'Thick, boneless rectangular portions of even size, a separate cut from ordinary fillets.', 'Uniform portions for plating'),
    ('guide-whole-prawns', 'Whole prawns', 'Prawns with head and shell on, as received.', 'Grill, curry or stock'),
    ('guide-peeled', 'Cleaned & peeled prawns', 'Shell and vein removed. Ask about keeping the tail on.', 'Biryani, stir-fry or pasta'),
]


def display_number(number):
    return f'+{number[:2]} {number[2:5]} {number[5:]}'


def safe_json(data):
    return json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')


def icon(which):
    paths = {
        'bag': '<path d="M5 8h14l1 13H4L5 8Z"/><path d="M9 10V6a3 3 0 0 1 6 0v4"/>',
        'arrow': '<path d="M4 12h15m-6-6 6 6-6 6"/>',
        'fish': '<path d="M3 12c4-5 9-8 15-3l3-2v10l-3-2C12 20 7 17 3 12Z"/><path d="M8 12h.01"/>',
        'menu': '<path d="M3 6h18M3 12h18M3 18h18"/>',
        'pin': '<path d="M20 10c0 5-8 11-8 11S4 15 4 10a8 8 0 1 1 16 0Z"/><circle cx="12" cy="10" r="2.5"/>',
    }
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths[which]}</svg>'


def button(url, label, classes='btn btn-primary'):
    return f'<a class="{classes}" href="{escape(url, quote=True)}">{escape(label)} {icon("arrow")}</a>'


def message_link(message):
    return f'{WHATSAPP}?text={quote(message)}'


def layout(path, title, description, body, *, schema=None):
    prefix = '../' if path else './'
    url = HOME + path
    ga = escape(CONFIG['analyticsId'])
    homepage_url = urlsplit(HOME)
    live_origin = f'{homepage_url.scheme}://{homepage_url.netloc}'
    org = {
        '@context': 'https://schema.org', '@type': 'OnlineStore', 'name': BRAND,
        'url': HOME, 'logo': HOME + 'assets/images/Logo.png',
        'image': HOME + 'assets/catalogue/social-preview.jpg',
        'email': CONFIG['email'], 'telephone': '+' + CONFIG['whatsapp'],
        'areaServed': {'@type':'Country', 'name':'Pakistan'},
        'sameAs': ['https://www.instagram.com/hamzaoceanseafood', 'https://www.tiktok.com/@hamzaoceanseafood',
                   'https://www.linkedin.com/company/hamza-ocean-seafood/'],
    }
    data = {'whatsapp': CONFIG['whatsapp'], 'metaPixelId': CONFIG['metaPixelId'], 'bulkMinimumKg': BULK_MINIMUM, 'liveOrigin': live_origin, 'products': [
        {'id': p['id'], 'label': p['name'] + (f' ({p["local"]})' if p['local'] else ''), 'cuts': CUTS[p['cuts']]} for p in PRODUCTS
    ]}
    def localize(markup):
        values = {
            '@root/': prefix,
            '@HOME_PREFIX@': prefix if path else '',
            '@PRIMARY@': WHATSAPP,
            '@SECONDARY@': SECONDARY_WHATSAPP,
            '@PRIMARY_DISPLAY@': display_number(CONFIG['whatsapp']),
            '@SECONDARY_DISPLAY@': display_number(CONFIG['secondaryWhatsapp']),
            '@PRIMARY_TEL@': '+' + CONFIG['whatsapp'],
            '@EMAIL@': CONFIG['email'],
        }
        for token, value in values.items():
            markup = markup.replace(token, escape(value, quote=True))
        if path == 'products/':
            markup = markup.replace('href="../#products"', 'href="#catalogue"')
        return markup

    header = localize((TEMPLATES / 'header.html').read_text(encoding='utf-8'))
    footer = localize((TEMPLATES / 'footer.html').read_text(encoding='utf-8'))
    localized_body = localize(body)
    hero_preload = '<link rel="preload" as="image" href="assets/images/Hero-bg-1.jpg">' if not path else ''

    return f'''<!doctype html>
<html lang="en-PK">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#0B2942">
<title>{escape(title)}</title>
<meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:locale" content="en_PK">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOME}assets/catalogue/social-preview.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Hamza Ocean Seafood catalogue preview">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{prefix}assets/images/favicon.ico">
<link rel="apple-touch-icon" href="{prefix}assets/images/apple-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,400;1,9..144,500&amp;family=Manrope:wght@300;400;500;600;700;800&amp;display=swap">
{hero_preload}
<link rel="stylesheet" href="{prefix}style.css">
<script type="application/ld+json">{safe_json(schema or org)}</script>
<script>
  if (location.origin === {safe_json(live_origin)}) {{
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () {{ window.dataLayer.push(arguments); }};
    window.gtag('js', new Date());
    window.gtag('config', '{ga}');
    const tag = document.createElement('script');
    tag.src = 'https://www.googletagmanager.com/gtag/js?id={ga}';
    tag.async = true;
    document.head.append(tag);
  }}
</script>
<script id="site-data" type="application/json">{safe_json(data)}</script>
<script src="{prefix}script.js" defer></script>
</head>
<body class="{"home-page" if not path else "inner-page"}">
<a class="skip-link" href="#main-content">Skip to content</a>
{header}
<main id="main-content">
{localized_body}
</main>
{footer}
<dialog class="dialog item-dialog" id="item-dialog" aria-labelledby="item-title">
  <div class="dialog-heading"><h2 id="item-title">Add seafood</h2><button type="button" class="close-button" data-close aria-label="Close">×</button></div>
  <form id="item-form">
    <p id="item-description" class="muted"></p>
    <label for="item-qty">Quantity (kg)</label>
    <input id="item-qty" name="quantity" type="number" min="0.5" max="1000" step="0.5" inputmode="decimal" required>
    <label for="item-cut">Preferred cut</label><select name="cut" id="item-cut" required></select>
    <label for="item-note">Item notes <span>(optional)</span></label><textarea name="note" id="item-note" rows="2" maxlength="120"></textarea>
    <p class="help">Cut and availability are confirmed on WhatsApp. <a href="{prefix}products/#cutting-guide">See cut options</a>.</p>
    <button type="submit" class="btn btn-primary" id="item-submit">Add to cart</button>
  </form>
</dialog>
<dialog class="dialog cart-dialog" id="cart-dialog" aria-labelledby="cart-title">
  <div class="dialog-heading"><h2 id="cart-title">Your cart</h2><button type="button" class="close-button" data-close aria-label="Close">×</button></div>
  <div id="cart-items"></div>
  <form id="checkout-form" hidden>
    <p class="cart-total">Requested weight <strong id="cart-weight"></strong></p>
    <p id="bulk-note" class="bulk-note" hidden>Your order qualifies for bulk pricing at {BULK_MINIMUM} kg or more. Ask for the discounted rate on WhatsApp.</p>
    <label for="delivery-city">Delivery city</label><input id="delivery-city" name="city" autocomplete="address-level2" maxlength="60" required placeholder="e.g. Karachi or Lahore">
    <p class="help">We’ll confirm today’s rates, availability, cuts and delivery in chat. Send the prefilled message in WhatsApp to request your order.</p>
    <button type="submit" class="btn btn-whatsapp">Continue to WhatsApp {icon('arrow')}</button>
    <div id="whatsapp-parts" class="whatsapp-parts"></div>
  </form>
</dialog>
<div class="toast" role="status" id="toast"></div>
<noscript><p class="noscript">Order or request a quote directly on <a href="{WHATSAPP}">WhatsApp</a>.</p></noscript>
</body>
</html>
'''


def card(product):
    photo = product['image']
    category = escape(product['category'])
    name = escape(product['name'])
    local = f'<p class="local-name">{escape(product["local"])}</p>' if product['local'] else ''
    label = product['name'] + (f' ({product["local"]})' if product['local'] else '')
    chips = CHIPS[product['cuts']] or ['Ask about cuts']
    chip_list = ''.join(f'<li>{escape(c)}</li>' for c in chips)
    alt = escape(f'{label} on a serving tray', quote=True)
    img = (f'<img src="@root/assets/catalogue/{escape(photo, quote=True)}" alt="{alt}" width="{product.get("imageWidth", 800)}" height="{product.get("imageHeight", 600)}" loading="lazy" decoding="async">')
    ask = message_link(f'Hello Hamza Ocean Seafood, I would like to inquire about {label}.')
    return f'''<article class="product-card catalogue-card" data-category="{category}" data-search="{escape(' '.join([product['name'], product['local'], product['category'], 'jheenga' if product['category'] == 'Prawns' else '']).casefold(), quote=True)}">
      <div class="product-image-wrap">{img}<span class="product-tag">{category}</span></div>
      <div class="product-body"><div><h3 class="product-name">{name}</h3>{local}</div>
        <p class="product-desc">{escape(product['description'])}</p>
        <ul class="cut-chips" aria-label="Preparation options">{chip_list}</ul>
        <p class="product-price">Contact for price · Subject to availability</p>
        <div class="product-actions">
          <button class="btn btn-primary add-button" type="button" data-add="{escape(product['id'])}" aria-label="Add {escape(label, quote=True)} to cart"><span>Add to cart</span><span aria-hidden="true">+</span></button>
          <a class="btn btn-outline ask-link" href="{escape(ask, quote=True)}">Ask on WhatsApp</a>
        </div>
      </div>
    </article>'''


def product_cards(ids):
    index = {p['id']: p for p in PRODUCTS}
    return '\n'.join(card(index[ident]) for ident in ids)


def heading(title, subtitle):
    return f'<div class="section-header"><h2 class="section-title">{escape(title)}</h2><p class="section-subtitle">{escape(subtitle)}</p></div>'


featured = f'''
<section class="products" id="products">
  <div class="container">
    <div class="featured-head">
      {heading('Explore the seafood catalogue', 'Choose your seafood, weight and preferred cut. We confirm today’s prices and availability on WhatsApp.')}
      {button('@root/products/', f'View all {len(PRODUCTS)} products')}
    </div>
    <div class="catalogue-grid">{product_cards(['red-snapper', 'indian-salmon', 'white-pomfret', 'tiger-prawns'])}</div>
  </div>
</section>
'''
wholesale_band = f'''
<section class="wholesale-band" id="wholesale">
  <div class="container">
    {heading('Seafood for restaurants, hotels and caterers', f'Ask for a quote for your preferred species, size, cut and delivery city. Bulk pricing applies from {BULK_MINIMUM} kg.')}
    {button('@root/wholesale/', 'Get a wholesale quote')}
  </div>
</section>
'''
homepage = (TEMPLATES/'home.html').read_text(encoding='utf-8').replace('@FEATURED@', featured).replace('@WHOLESALE_BAND@', wholesale_band)

products_page = f'''
<section class="page-intro"><div class="container">
  <h1>Seafood catalogue</h1><p>Choose your seafood, weight and preferred preparation. Prices and availability are confirmed on WhatsApp, and we can arrange other varieties depending on the fresh catch.</p>
  <div class="actions">{button('#catalogue', 'Browse products')}{button('#cutting-guide', 'See the cutting guide', 'btn btn-outline')}</div>
</div></section>
<section class="container catalogue-section" id="catalogue">
  <div class="catalogue-tools">
    <div class="filter-tabs" aria-label="Filter products">
      <button type="button" data-filter="All" aria-pressed="true">All seafood</button>
      <button type="button" data-filter="Fish" aria-pressed="false">Fish</button>
      <button type="button" data-filter="Small fish" aria-pressed="false">Small fish</button>
      <button type="button" data-filter="Prawns" aria-pressed="false">Prawns</button>
      <button type="button" data-filter="Other seafood" aria-pressed="false">Other seafood</button>
    </div>
    <label class="form-field">Search seafood<input id="catalogue-search" type="search" placeholder="e.g. Pomfret or Paplet" autocomplete="off" maxlength="60"></label>
  </div>
  <p class="result-count" id="results-count" role="status">{len(PRODUCTS)} products</p>
  <div class="catalogue-grid" id="catalogue-grid">{''.join(card(p) for p in PRODUCTS)}</div>
  <div id="empty-results" class="empty-state" hidden><p>No seafood matches your search.</p><button class="btn btn-outline" id="reset-filters" type="button">Clear filters</button></div>
  <div class="catalogue-footer"><div><h2 class="section-title">Looking for another catch?</h2><p>Send us the name and we’ll check what’s available.</p></div>{button(message_link('Hi Hamza Ocean Seafood! Can you check availability for a specific seafood item?'), 'Ask on WhatsApp', 'btn btn-outline')}</div>
</section>
'''

CITIES = ['Karachi', 'Lahore', 'Islamabad', 'Rawalpindi', 'Faisalabad', 'Multan', 'Peshawar', 'Quetta']
wholesale_page = f'''
<section class="page-intro wholesale-intro"><div class="container">
  <p class="eyebrow">Restaurants · Hotels · Caterers · Retailers</p>
  <h1>Your trusted seafood supply partner.</h1>
  <p>Fish, prawns and squid sourced through Karachi’s seafood market and prepared to your specification. Request a quote for your business anywhere in Pakistan.</p>
  <p class="offer">Orders of {BULK_MINIMUM} kg or more qualify for bulk pricing. Contact us to discuss rates.</p>
  <div class="actions">{button('#quote', 'Request a wholesale quote', 'btn btn-primary')}{button('@root/products/', 'Browse seafood', 'btn btn-outline')}</div>
</div></section>
<section class="container wholesale-section" id="supply">
  {heading('Built for commercial kitchens', 'Tell us what your menu needs and we will quote for it.')}
  <div class="b2b-grid">
    <article class="b2b-card"><h3>Bulk seafood orders</h3><p>Larger quantities of fish, prawns and squid, with bulk pricing from {BULK_MINIMUM} kg.</p></article>
    <article class="b2b-card"><h3>Prepared to specification</h3><p>Whole fish, slices and steaks, boneless fillets, boneless fish biscuits, whole or peeled prawns.</p></article>
    <article class="b2b-card"><h3>Regular supply inquiries</h3><p>Weekly or recurring requirements can be discussed so your quote matches how you order.</p></article>
    <article class="b2b-card"><h3>Mixed and custom orders</h3><p>Combine several species and cuts in one inquiry. We can also arrange other varieties depending on the fresh catch.</p></article>
  </div>
</section>
<section class="guide-section b2b-serve"><div class="container">
  {heading('Who we supply', 'Commercial buyers with a clear specification.')}
  <ul class="serve-list"><li>Restaurants and cafes</li><li>Hotels and catering companies</li><li>Seafood retailers and wholesalers</li><li>Food businesses needing bulk seafood</li></ul>
</div></section>
<section class="container wholesale-section">
  {heading('How a wholesale order works', 'Simple, and handled directly on WhatsApp.')}
  <ol class="b2b-steps">
    <li><strong>Send your requirement</strong><span>Species, cut, estimated weight and delivery city.</span></li>
    <li><strong>We confirm the details</strong><span>Availability, rates and delivery arrangements for your location.</span></li>
    <li><strong>Confirm your order</strong><span>Approve the quote in chat and we arrange your order.</span></li>
  </ol>
</section>
<section class="container wholesale-section wholesale-grid" id="quote">
  <div>{heading('Request a wholesale quote', 'Send your requirements directly to our team on WhatsApp.')}
    <div class="wholesale-details"><h3>Supplying cities across Pakistan</h3>
    <p>We receive wholesale inquiries from {', '.join(CITIES[:4])} and other cities across Pakistan. Delivery arrangements and charges are confirmed for your location when you order.</p>
    <h3>How the bulk discount works</h3><p>Orders of {BULK_MINIMUM} kg or more qualify for bulk pricing. Prices change with the catch, so we confirm the rate with your quote.</p></div>
  </div>
  <form id="wholesale-form" class="quote-form">
    <label for="business">Business name</label><input id="business" name="business" autocomplete="organization" maxlength="80" required>
    <label for="wholesale-city">Delivery city</label><input id="wholesale-city" name="city" autocomplete="address-level2" maxlength="60" required>
    <label for="seafood">Seafood, cut or size grade</label><textarea id="seafood" name="seafood" rows="3" maxlength="400" placeholder="e.g. 25 kg snapper fillets and 10 kg medium prawns" required></textarea>
    <div class="form-row"><div><label for="wholesale-weight">Estimated total (kg)</label><input id="wholesale-weight" name="weight" type="number" min="0.5" max="10000" step="0.5" inputmode="decimal" required></div>
    <div><label for="date">Required by <span>(optional)</span></label><input id="date" name="date" type="date"></div></div>
    <label for="frequency">Order frequency</label><select id="frequency" name="frequency"><option>One-time order</option><option>Weekly supply</option><option>Other recurring supply</option></select>
    <p id="quote-bulk-note" class="bulk-note" hidden>Your order qualifies for bulk pricing.</p>
    <p class="help">WhatsApp opens with your details. Send the prefilled message to request your quote.</p>
    <button class="btn btn-whatsapp" type="submit">Continue to WhatsApp {icon('arrow')}</button>
  </form>
</section>
'''

guide_section = f'''
<section class="guide-section" id="cutting-guide">
  <div class="container">
    {heading('Seafood preparation guide', 'Six ways to order. Choose your preparation when adding seafood to your cart, or tell us on WhatsApp.')}
    <div class="guide-grid">
      {''.join(f'<article class="guide-card"><img src="@root/assets/cuts/{key}.webp" alt="{escape(name)} preparation example" width="800" height="600" loading="lazy"><div><h3>{escape(name)}</h3><p>{escape(desc)}</p><p class="guide-use">{escape(use)}</p></div></article>' for key, name, desc, use in CUT_GUIDE)}
    </div>
    <div class="catalogue-footer">{button('#catalogue', 'Back to products', 'btn btn-outline')}</div>
  </div>
</section>
'''


def main():
    pages = [
        ('', f'Fresh Seafood for Homes & Restaurants | {BRAND}', 'Shop fresh fish and prawns sourced through Karachi Fish Harbour. Choose your cuts, order on WhatsApp or request a bulk quote for your restaurant.', homepage),
        ('products/', f'Fresh Fish & Prawns Catalogue | {BRAND}', 'Browse fresh fish, small fish and prawns. Choose weight and cuts, build your seafood cart and ask for today’s prices on WhatsApp.', products_page + guide_section),
        ('wholesale/', f'Wholesale Seafood Supplier in Pakistan | {BRAND}', f'Wholesale fish, prawns and seafood for restaurants, hotels and caterers across Pakistan. Bulk pricing on orders of {BULK_MINIMUM} kg or more. Request a quote.', wholesale_page),
    ]
    for path, title, description, body in pages:
        folder = ROOT / path
        folder.mkdir(exist_ok=True)
        (folder / 'index.html').write_text(layout(path, title, description, body), encoding='utf-8')
    # Keep links to the old standalone guide working after the sections merge.
    legacy_guide = ROOT / 'cutting-guide'
    legacy_guide.mkdir(exist_ok=True)
    (legacy_guide / 'index.html').write_text(
        f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Seafood cutting guide</title>
<meta http-equiv="refresh" content="0; url=../products/#cutting-guide">
<link rel="canonical" href="{HOME}products/#cutting-guide">
</head><body><a href="../products/#cutting-guide">Open the seafood cutting guide</a></body></html>
''', encoding='utf-8')
    urls = '\n'.join(f'  <url><loc>{HOME}{path}</loc></url>' for path, *_ in pages)
    (ROOT / 'sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n', encoding='utf-8')
    (ROOT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {HOME}sitemap.xml\n', encoding='utf-8')


if __name__ == '__main__':
    main()
