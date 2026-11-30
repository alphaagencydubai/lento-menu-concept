"""Build the static branch menus from the verified Lento inventory."""
import json
from hashlib import sha256
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CSS_VERSION = sha256((ROOT / 'site.css').read_bytes()).hexdigest()[:10]
JS_VERSION = sha256((ROOT / 'app.js').read_bytes()).hexdigest()[:10]
CATALOG = json.loads((ROOT / 'catalog.json').read_text())
BRANCHES = {'dubai': ('Dubai', 'Umm Al Sheif', 'Al Wasl Road'),
            'abu-dhabi': ('Abu Dhabi', 'Al Danah', 'Hazza Bin Zayed The First Street')}
MAPS = {'dubai': 'https://www.google.com/maps/place/Lento/@25.1388323,55.2038211,15z/data=!4m2!3m1!1s0x0:0x6cdd3f4ba81a370a',
        'abu-dhabi': 'https://www.google.com/maps/place/LENTO/@24.4794898,54.3831255,15z/data=!4m2!3m1!1s0x0:0x92348bbc4fb86b62'}
PAGES = {'dubai': ('menu.html', 'tray.html'), 'abu-dhabi': ('abu-dhabi.html', 'abu-dhabi-tray.html')}
NOTES = {'Breakfast & Brunch': 'Weekdays 8am–4pm · Weekends 9am–4pm', 'Taco Tuesday': 'Served on Tuesdays', 'Thursday Special': 'Served on Thursdays', 'Little Lento': 'Kids menu', 'Coffee & Tea': 'Hot and cold'}

def slug(name):
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')

def page(filename, title, body, branch='dubai'):
    menu, tray = PAGES[branch]
    nav = []
    for href, label in [(menu, 'Menu'), ('visit.html', 'Visit'), (tray, 'Tray <span data-count>0</span>')]:
        cls = ' class="traylink"' if href == tray else ''
        active = ' aria-current="page"' if href == filename else ''
        nav.append(f'<a href="{href}"{active}{cls}>{label}</a>')
    data = [dict(item, category=category) for category, items in CATALOG[branch].items() for item in items]
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><meta name="theme-color" content="#f8f2df"><title>{escape(title)} · Lento</title><link rel="stylesheet" href="site.css?v={CSS_VERSION}"><link rel="manifest" href="./manifest.webmanifest"><link rel="apple-touch-icon" sizes="180x180" href="./home-icons/apple-touch-icon.png"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Lento"></head>
<body data-branch="{branch}"><a class="skip" href="#main">Skip to content</a>
<header><a class="logo" href="./" aria-label="Lento home">lento<i>.</i></a><nav aria-label="Main">{''.join(nav)}</nav></header>
<main id="main" class="wrap">{body}</main><footer><a class="logo" href="./" aria-label="Lento home">lento<i>.</i></a><span>Unofficial concept by <a href="https://alphaa.agency">Alpha Agency</a></span></footer>
<div id="feedback" class="feedback" role="status"></div><script type="application/json" id="catalog">{payload}</script><script defer src="app.js?v={JS_VERSION}"></script></body></html>'''
    (ROOT / filename).write_text(html)

def branch_switch(branch, index=0):
    links = []
    for b,(city,*_) in BRANCHES.items():
        active = ' aria-current="page"' if branch == b else ''
        links.append(f'<a href="{PAGES[b][index]}"{active}>{city}</a>')
    return '<nav class="branch-switch" aria-label="Choose a branch">' + ''.join(links) + '</nav>'

def photo(item, **kwargs):
    return f'<img alt="" src="{item["photo"]}" loading="{kwargs.get("load","lazy")}" decoding="async" width="350" height="270">'

def branches():
    rows = []
    for b,(city,area,street) in BRANCHES.items():
        menu,_ = PAGES[b]
        rows.append(f'<article class="branch"><p class="label">{area}</p><h2>{city}<span class="dot">.</span></h2><p>{street}</p><div class="links"><a class="action" href="{menu}">{city} menu →</a><a class="textlink" href="{MAPS[b]}" aria-label="Directions to Lento {city}">Directions ↗</a></div></article>')
    return '<div class="branches">'+''.join(rows)+'</div>'

def feature(category, index):
    item = CATALOG['dubai'][category][index]
    return f'<a class="pick" href="menu.html#dish-{item["id"]}">{photo(item)}<div><p class="label">{escape(category)}</p><h3>{escape(item["name"])}</h3><span>AED {item["price"]} &nbsp; ↗</span></div></a>'

hero = '''<section class="hero"><div><p class="label">By chef Faisal Naser</p><h1>Smashed<br>burgers<span class="dot">.</span><br>Fried chicken<span class="dot">.</span></h1><div class="links"><a class="action" href="menu.html">Explore the menu →</a><a class="textlink" href="visit.html">Find Lento</a></div></div>
<div class="poster" aria-hidden="true"><div class="wrapper"><div class="sticker"><span class="stamp">Faisal Naser</span><b>lento.</b><span class="stamp">Street eatery</span></div></div></div></section>'''
picks = feature('Smashed Wagyu Burgers',2)+feature('Fried Chicken Burgers',0)+feature('Breakfast & Brunch',15)
page('index.html','Lento Street Eatery',hero+f'<section class="band"><div class="bar"><h2>On the Dubai menu<span class="dot">.</span></h2><a class="textlink" href="menu.html">All dishes →</a></div><div class="picks">{picks}</div></section><section class="band"><h2>Find Lento<span class="dot">.</span></h2>{branches()}</section>')
page('visit.html','Visit','<section class="pagehead"><p class="label">Lento street eatery</p><h1>Visit Lento<span class="dot">.</span></h1></section>'+branches())

def dish(item):
    title=escape(item['name'])
    desc=escape(item.get('description',''))
    status='Coming back soon' if item.get('unavailable') else 'View dish →'
    return f'<article class="dish" id="dish-{item["id"]}" data-search="{escape((item["name"]+" "+item.get("description","")).lower(),quote=True)}"><a class="dish-link" aria-label="{title}" href="#dish-{item["id"]}">{photo(item)}<div class="dish-copy"><h3>{title}</h3><p>{desc}</p><div class="dish-meta"><span class="price">AED {item["price"]}</span><span>{status}</span></div></div></a></article>'

def menu_page(branch, groups):
    name,area,_=BRANCHES[branch]
    menu,tray=PAGES[branch]
    anchors=[]; sections=[]
    for category,items in groups.items():
        key=slug(category); label=escape(category)
        anchors.append(f'<a href="#{key}">{label} <span class="category-count">{len(items)}</span></a>')
        note=NOTES.get(category,'')
        sections.append(f'<section id="{key}" class="group"><h2>{label}<span class="dot">.</span></h2>'+ (f'<p class="service-note">{note}</p>' if note else '')+'<div class="dish-grid">'+''.join(map(dish,items))+'</div></section>')
    page(menu, name+' menu', f'''<section class="menu-head"><div><p class="label">{name} / {area}</p><h1>The menu<span class="dot">.</span></h1></div>{branch_switch(branch)}</section>
<div class="toolbar" id="searchbar" hidden><label for="search">Find a dish <input type="search" id="search" placeholder="Name or ingredient"></label><span id="result-count" role="status"></span><a href="{tray}" class="textlink">Your tray →</a></div>
<div class="menu-layout"><nav class="cats" aria-label="Menu categories">{''.join(anchors)}</nav><div class="list">{''.join(sections)}<div id="no-results" class="empty" hidden><h2>No dishes found.</h2><button class="light-action" id="clear">Clear search</button></div></div></div>
<dialog id="detail" aria-labelledby="item-title"><button class="close" aria-label="Close dish details">×</button><img id="item-photo" alt="" width="500" height="300"><div class="sheet-body"><p class="label" id="item-cat"></p><h2 id="item-title"></h2><p id="item-description"></p>
<form><div id="options"></div><div id="order-controls"><label>Quantity <input id="qty" type="number" required min="1" max="99" value="1"></label><button id="add" class="action">Add to tray</button></div></form><p id="unavailable" hidden>Coming back soon</p><a href="{tray}" class="textlink">View {name} tray →</a></div></dialog>''',branch)
    page(tray, name+' tray',f'''<section class="menu-head"><div><p class="label">{name} / Preview order</p><h1>Your tray<span class="dot">.</span></h1></div>{branch_switch(branch,1)}</section>
<p class="tray-note">Build a sample order for {name}. Orders stay on this device.</p><noscript>Enable JavaScript to build your tray.</noscript>
<section id="empty" class="empty"><h2>Your tray is empty.</h2><p>Start with the {name} menu.</p><a class="action" href="{menu}">Browse dishes →</a></section>
<div id="tray-layout" class="tray-layout" hidden><section><div id="lines"></div><a class="textlink" href="{menu}">← Add more dishes</a></section>
<aside class="ticket"><p class="label">{name} · Preview</p><h2>Order summary.</h2><div class="rowline"><strong>Subtotal</strong><strong id="total"></strong></div><button id="finish" class="action">Finish sample order →</button></aside></div>
<section class="receipt ticket" id="receipt" hidden tabindex="-1"><p class="label">Lento / {name}</p><h2>Sample order complete.</h2><p id="receipt-lines"></p><strong id="receipt-total"></strong><p>This is a demo receipt. Nothing was sent to the restaurant.</p><div class="links"><a class="action" href="{menu}">Back to the menu →</a></div></section>''',branch)

for branch,groups in CATALOG.items():
    menu_page(branch,groups)
