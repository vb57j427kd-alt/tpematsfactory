# -*- coding: utf-8 -*-
"""
Generate the tpematsfactory.com static site.

Base: besthardwaretools.com generate.py. Five changes for the car-mat category
(see tpematsfactory-site-plan.md sections 3 and 5):
  1. every page is written as {dir}/index.html instead of a flat {name}.html
  2. vehicle_page(v)      -> /shop-by-vehicle/{make}/{model}/
  3. vehicle_index()      -> /shop-by-vehicle/
  4. vehicles.json        -> powers the home Year -> Make -> Model finder
  5. sitemap.xml          -> vehicle pages get priority 0.9 (above product 0.8)
"""
import os
import json
import re
from datetime import datetime
from products_data import (SITE, CATEGORIES, PRODUCTS, VEHICLES, RELATED_INDEX,
                           VEHICLE_INDEX, products_for_vehicle,
                           vehicles_for_product, category_name)

try:
    from blog_data import ARTICLES, ARTICLE_INDEX
except ImportError:            # blog is optional while the catalogue is empty
    ARTICLES, ARTICLE_INDEX = [], {}

try:
    from products_data import CATEGORY_COPY
except ImportError:
    CATEGORY_COPY = {}

BASE = os.path.dirname(os.path.abspath(__file__))
DOMAIN = SITE["domain"]
URL = f"https://{DOMAIN}/"
YEAR = datetime.now().year
WA = SITE["whatsapp"]
BRAND = SITE["brand"]
IS_LIVE = bool(SITE.get("ga4"))          # used to warn about placeholder config

# IndexNow key (Bing / Yandex instant indexing). Not a secret - it only proves
# we control the domain, and it is served as /<key>.txt from the site root.
INDEXNOW_KEY = "9f2c7a41d68b4e53a1c0f7e29d34b856"

# The stylesheet lives in theme.css, not in a Python string literal. It is
# inlined into every generated page at build time, so the deployed site still
# ships a single self-contained HTML file. See DESIGN.md for the system.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme.css"),
          encoding="utf-8") as _theme:
    CSS = _theme.read().strip()

# Homepage-only layer. Kept in its own file so the composition of index.html can
# change without touching theme.css, which is inlined into all 1323 pages. Empty
# string when the file is absent, so a checkout without it still builds.
_home_css_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "home.css")
HOME_CSS = ""
if os.path.isfile(_home_css_path):
    with open(_home_css_path, encoding="utf-8") as _home:
        HOME_CSS = "\n" + _home.read().strip()


JS = """
function openContact(){var m=document.getElementById('modal');if(m)m.classList.add('open')}
function closeQuote(){var m=document.getElementById('modal');if(m)m.classList.remove('open')}
 function qv(id){var e=document.getElementById(id);return e?e.value:''}
 function openQuote(el){
   var m=document.getElementById('qmodal'),f=document.getElementById('qform');
   if(!m||!f)return;
   var p=el&&el.getAttribute?el.getAttribute('data-product'):'';
   var hid=document.getElementById('qProduct'),line=document.getElementById('qfor');
   if(hid)hid.value=p||'';
   if(line)line.textContent=p?('Enquiring about: '+p):'TPE floor liners, all-weather mats and cargo liners - factory-direct FOB pricing.';
   if(typeof gtag==='function')gtag('event','form_start',{form_id:'quote_form',page_location:location.href});
   m.classList.add('open');
   var n=document.getElementById('qName');
   if(n)setTimeout(function(){n.focus()},60);
 }
 function closeQuoteForm(){
   var m=document.getElementById('qmodal');if(m)m.classList.remove('open');
   var b=document.getElementById('qSend'),s=document.getElementById('qStatus');
   if(b){b.disabled=false;b.textContent='Send Enquiry'}
   if(s)s.textContent='';
 }
 function sendQuote(ev){
   if(ev&&ev.preventDefault)ev.preventDefault();
   var f=document.getElementById('qform');
   if(!f)return false;
   var b=document.getElementById('qSend'),s=document.getElementById('qStatus');
   var name=qv('qName'),email=qv('qEmail');
   if(!name||!email){if(s)s.textContent='Please add your name and email so we can reply.';return false}
   var fd=new FormData(f);
   fd.append('access_key',__ACCESS_KEY__);
   fd.append('subject','TPE mats enquiry - '+name);
   fd.append('from_name','tpematsfactory.com enquiry form');
   fd.append('page_url',location.href);
   if(b){b.disabled=true;b.textContent='Sending...'}
   if(s)s.textContent='';
   fetch('https://api.web3forms.com/submit',{method:'POST',headers:{Accept:'application/json'},body:fd})
     .then(function(r){return r.json()})
     .then(function(d){
       if(d&&d.success){
         if(typeof gtag==='function')gtag('event','generate_lead',{method:'quote_form',page_location:location.href});
         f.reset();
         var hid=document.getElementById('qProduct');if(hid)hid.value='';
         if(b){b.textContent='Sent - thank you'}
         if(s){
           s.innerHTML='Enquiry sent. We reply within 24 hours on working days. To add photos or a vehicle list, email <a href="javascript:void(0)" data-em="__EMLOCAL__|__EMDOMAIN__" data-lbl="{e}" style="color:var(--accent)">Email us</a> or send it on WhatsApp.';
           if(typeof fillEmail==='function')fillEmail();
         }
         setTimeout(closeQuoteForm,9000);
       }else{
         if(b){b.disabled=false;b.textContent='Send Enquiry'}
         if(s)s.innerHTML='That did not go through. Please try again, or email <a href="javascript:void(0)" data-em="__EMLOCAL__|__EMDOMAIN__" data-lbl="{e}" style="color:var(--accent)">Email us</a>.';
         if(typeof fillEmail==='function')fillEmail();
       }
     })
     .catch(function(){
       if(b){b.disabled=false;b.textContent='Send Enquiry'}
       if(s)s.innerHTML='No connection to the form service. Please email <a href="javascript:void(0)" data-em="__EMLOCAL__|__EMDOMAIN__" data-lbl="{e}" style="color:var(--accent)">Email us</a> instead.';
       if(typeof fillEmail==='function')fillEmail();
     });
   return false;
 }
 function fillEmail(){
   // Assemble the address at runtime: Cloudflare's email obfuscation rewrites the
   // literal form into a /cdn-cgi path that 404s on this zone (see email_link()).
   var n=document.querySelectorAll('[data-em]');
   for(var i=0;i<n.length;i++){
     var e=n[i],p=(e.getAttribute('data-em')||'').split('|');
     if(p.length<2||!p[0]||!p[1])continue;
     var a=p[0]+'@'+p[1],su=e.getAttribute('data-subj')||'';
      e.href='mailto:'+a+(su?'?subject='+encodeURIComponent(su):'');
      var lb=e.getAttribute('data-lbl');
      if(lb)e.textContent=lb.replace('{e}',a);
   }
 }
 if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',fillEmail)}else{fillEmail()}
  document.addEventListener('DOMContentLoaded',function(){
    var m=document.getElementById('modal'),q=document.getElementById('qmodal');
    if(!m&&!q)return;
   document.addEventListener('keydown',function(e){
     if(e.key!=='Escape')return;
     if(q&&q.classList.contains('open')){closeQuoteForm();return}
     closeQuote();
   });
   if(m)m.addEventListener('click',function(e){if(e.target===m)closeQuote()});
   if(q)q.addEventListener('click',function(e){if(e.target===q)closeQuoteForm()});
 });
"""

FINDER_JS = """
(function(){
  var y=document.getElementById('fYear');
  if(!y)return;
  var mk=document.getElementById('fMake'),md=document.getElementById('fModel'),
      out=document.getElementById('fResult'),st=document.getElementById('fStatus'),DATA=[];
  function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
  function yearsOf(str){
    var set=[],re=/(\\d{4})\\s*-\\s*(\\d{4})/g,m;
    str=str||'';
    while((m=re.exec(str))){var a=+m[1],b=+m[2];if(b-a>40)b=a+40;for(var i=a;i<=b;i++)set.push(i)}
    if(!set.length){var s=/(\\d{4})/.exec(str);if(s)set.push(+s[1])}
    return set;
  }
  function fill(sel,list,ph){
    var h='<option value="">'+ph+'</option>';
    for(var i=0;i<list.length;i++)h+='<option value="'+esc(list[i])+'">'+esc(list[i])+'</option>';
    sel.innerHTML=h;sel.disabled=(list.length===0);
  }
  function uniq(a){var o=[],s={};for(var i=0;i<a.length;i++){if(!s[a[i]]){s[a[i]]=1;o.push(a[i])}}return o}
  function card(p){
    var src=(p.imgw?'<source srcset="'+esc(p.imgw)+'" type="image/webp">':'');
    return '<a class="pc" href="'+esc(p.url)+'"><div class="pc-img"><picture>'+src+'<img src="'+esc(p.imgc||p.img)+'" alt="'+esc(p.name)+'" width="400" height="280" loading="lazy" decoding="async"></picture>'+(p.badge?'<span class="badge">'+esc(p.badge)+'</span>':'')+'</div><div class="pc-body"><h3>'+esc(p.name)+'</h3><p>'+esc(p.desc)+'</p><div class="price-row"><span class="price">'+esc(p.price)+'</span><span class="moq">'+esc(p.moq)+'</span></div></div></a>';
  }
  function sync(){
    var Y=y.value,M=mk.value,pool=DATA;
    // A vehicle whose year range is unknown must NOT be filtered out by the
    // year selector - most of this catalogue has no stated years, and hiding
    // them makes e.g. Honda unreachable for anyone who picks a year first.
    if(Y)pool=pool.filter(function(v){return !v.years || yearsOf(v.years).indexOf(+Y)>=0});
    var makes=uniq(pool.map(function(v){return v.make}));
    if(makes.indexOf(M)<0){fill(mk,makes,'Select make');md.value='';fill(md,[],'Select model')}
    else{fill(mk,makes,'Select make');mk.value=M}
    if(mk.value){
      syncModels();
    }else{
      fill(md,[],'Select model');
    }
    render();
  }
  function syncModels(){
    var Y=y.value,M=mk.value;
    var pool=DATA.filter(function(v){
      if(M&&v.make!==M)return false;
      if(Y&&v.years&&yearsOf(v.years).indexOf(+Y)<0)return false;
      return true;
    });
    var models=uniq(pool.map(function(v){return v.model}));
    var keep=md.value;
    fill(md,models,'Select model');
    if(models.indexOf(keep)>=0)md.value=keep;
  }
  function render(){
    var Y=y.value,M=mk.value,MO=md.value;
    if(!M&&!MO&&!Y){out.innerHTML='';if(st)st.textContent='';return}
    var hits=DATA.filter(function(v){
      if(Y&&v.years&&yearsOf(v.years).indexOf(+Y)<0)return false;
      if(M&&v.make!==M)return false;
      if(MO&&v.model!==MO)return false;
      return true;
    });
    if(!hits.length){
      out.innerHTML='<div class="empty"><b>No listing for that combination yet.</b> Send us the make, model and year - we check tooling and come back with a price and sample lead time, or tell you plainly that we cannot make it. <a href="javascript:void(0)" data-em="yale|zzcbtech.com" style="color:var(--accent)">request this vehicle</a>.</div>';
      if(st)st.textContent='';return;
    }
    var cards='',n=0,vlist='';
    for(var i=0;i<hits.length;i++){
      var v=hits[i];
      vlist+='<a class="vcard" href="'+esc(v.url)+'"><b>'+esc(v.make)+' '+esc(v.model)+'</b><span>'+esc(v.years||'year range on request')+(v.body?' &middot; '+esc(v.body):'')+'</span><em>View liners &rarr;</em></a>';
      var ps=v.products||[];
      for(var j=0;j<ps.length;j++){cards+=card(ps[j]);n++}
    }
    out.innerHTML='<div class="vgrid">'+vlist+'</div>'+(n?'<div class="grid" style="margin-top:22px">'+cards+'</div>':'');
    if(st)st.textContent=hits.length+' vehicle'+(hits.length>1?'s':'')+' matched'+(n?', '+n+' product'+(n>1?'s':''):' - no product page yet, ask us for a quote');
  }
  y.addEventListener('change',function(){md.value='';sync()});
  mk.addEventListener('change',function(){md.value='';sync()});
  md.addEventListener('change',function(){render()});
  fetch('__VJSON__').then(function(r){return r.json()}).then(function(d){
    DATA=d||[];
    if(st)st.textContent=DATA.length?(DATA.length+' vehicle models indexed'):'Fitment index is being compiled - send us your make, model and year.';
    var ys=[];
    for(var i=0;i<DATA.length;i++)ys=ys.concat(yearsOf(DATA[i].years));
    ys=uniq(ys).sort(function(a,b){return b-a});
    fill(y,ys,'Select year');
    fill(mk,uniq(DATA.map(function(v){return v.make})).sort(),'Select make');
    fill(md,[],'Select model');
    render();
  }).catch(function(){if(st)st.textContent='Vehicle index unavailable.'});
})();
"""


def analytics():
    """GA4 / Clarity are injected only when configured - never paste BHT ids."""
    out = []
    g = SITE.get("ga4")
    if g:
        out.append(f'<script async src="https://www.googletagmanager.com/gtag/js?id={g}"></script>')
        out.append("<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}"
                   f"gtag('js',new Date());gtag('config','{g}');</script>")
    c = SITE.get("clarity")
    if c:
        out.append('<script type="text/javascript">(function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};'
                   't=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;'
                   'y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y)})(window,document,"clarity","script","' + c + '")</script>')
    return "\n".join(out)


def js():
    """Page script.

    The old Formspree branch is gone rather than kept "just in case": the JS
    template stopped carrying a __FORMSPREE__ placeholder when the quote form was
    pulled out on 2026-11-18, so that replace() emitted nothing and the site ended
    up with a dead `formspree: mvkgzrqr` config and no form on any page. Enquiries
    now post to Web3Forms; the access key is the only thing injected here, and it
    is safe to ship in public HTML - it can only send to the one bound inbox.
    """
    key = SITE.get("web3forms") or ""
    em = SITE.get("email") or ""
    local, _, domain = em.partition("@")
    return (JS.replace("__ACCESS_KEY__", json.dumps(key))
              .replace("__EMLOCAL__", local)
              .replace("__EMDOMAIN__", domain))


def finder_js():
    # Root-relative, NOT the absolute https://domain/... URL: the absolute form
    # works in production but makes the finder dead on any local preview or
    # staging host, which is exactly when you need to test it.
    return FINDER_JS.replace("__VJSON__", "/vehicles.json")


def img_exists(rel):
    if not rel:
        return False
    return os.path.isfile(os.path.join(BASE, rel.lstrip("/").replace("/", os.sep)))


def picture(jpg, alt, w, h, card=False, loading="lazy"):
    """<picture> with a WebP source plus a JPEG fallback.

    The <source> is only emitted when the WebP file is really on disk, so a
    build without the WebP step silently degrades to plain JPEG rather than
    404ing every image."""
    if not jpg:
        return ""
    base = jpg[:-4] if jpg.lower().endswith(".jpg") else jpg
    webp = base + ("-card.webp" if card else ".webp")
    src = (jpg[:-4] + "-card.jpg") if (card and jpg.lower().endswith(".jpg")) else jpg
    srcs = f'<source srcset="{webp}" type="image/webp">' if img_exists(webp) else ""
    return (f'<picture>{srcs}<img src="{src}" alt="{alt}" width="{w}" height="{h}" '
            f'loading="{loading}" decoding="async"></picture>')


def og_image(rel):
    """Absolute og:image URL - emitted only when the file really exists in the
    repo, so a half-loaded catalogue never ships a 404 image reference."""
    if not rel:
        return ""
    path = os.path.join(BASE, rel.lstrip("/").replace("/", os.sep))
    return (URL.rstrip("/") + rel) if os.path.isfile(path) else ""


def head(title, desc, canonical, ogimg, ld="", schema_title=None, extra_css=""):
    if ogimg:
        og_img = (f'<meta property="og:image" content="{ogimg}">\n'
                  f'<meta name="twitter:image" content="{ogimg}">')
    else:
        # No product image yet: omit rather than point og:image at a 404 file.
        og_img = ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="robots" content="index, follow">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
{og_img}
<meta name="theme-color" content="#FFFFFF">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<!-- one family only: hierarchy comes from weight and size, never from colour -->
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" media="print" onload="this.media='all';this.onload=null">
<noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap"></noscript>
{analytics()}
{ld}
<style>{CSS}{extra_css}</style>
</head>
"""


# ---------------------------------------------------------------------------
# shared chrome
# ---------------------------------------------------------------------------

def slugify(x):
    """URL and filesystem safe slug: lowercase, no reserved or non-ASCII chars.
    Matters because a mould list can contain 'V-Class', 'Mercedes-Benz: V' or
    an accented make - any of those would otherwise break makedirs() or ship an
    unencoded URL."""
    s = str(x).strip().lower()
    for bad in ("/", "\\", ":", "?", "*", '"', "<", ">", "|", ",", ".", "'", "&", "#", "+", "(", ")"):
        s = s.replace(bad, "-")
    s = "".join(ch if ((ch.isascii() and ch.isalnum()) or ch == "-") else "-" for ch in s)
    while "--" in s:
        s = s.replace("--", "-")
    return s.strip("-")


def vurl(v):
    """Vehicle landing-page URL: /shop-by-vehicle/{make}/{model}/

    Falls back to literal placeholders if a name slugifies to nothing, so a
    non-Latin or punctuation-only entry can never collapse to
    /shop-by-vehicle/// (which would overwrite the vehicle index page)."""
    make = slugify(v["make"]) or "vehicle"
    model = slugify(v["model"]) or "model"
    return f"/shop-by-vehicle/{make}/{model}/"


def vname(v):
    """'Make Model' with whitespace normalised (an empty years field used to
    leave a trailing space in titles and H1s)."""
    return " ".join(f'{v.get("make", "")} {v.get("model", "")}'.split())


def drop_trailing_years(name, years):
    """Same rule as tools/emit_site_data.py:drop_trailing_years (kept in sync by
    hand - generate.py must not import from tools/).

    The catalogue's model field often already carries the years, in a form the
    old substring guard could not see: 'A4L / 2017 / 2023' (mdisp join) or
    'CR V 2017 2022' (parser kept the tokens) against years='2017-2022'. So 38
    vehicle pages rendered 'Audi A4L / 2017 / 2023 2017-2023' in <title> and
    <h1>. Display only - v['model'] is untouched because vurl() slugifies it."""
    y = (years or "").strip()
    if not y:
        return name
    n = " ".join(str(name or "").split())
    if n.lower().endswith(y.lower()):
        return n[: len(n) - len(y)].rstrip(" -/")
    ynums = re.findall(r"(?:19|20)\d{2}", y)
    toks = re.split(r"\s*[/]\s*|\s+", n)
    if ynums and len(toks) > len(ynums) and toks[-len(ynums):] == ynums:
        return " ".join(toks[: -len(ynums)]).rstrip(" -/")
    return n


def vfull(v):
    """'Make Model Years' - years omitted when unknown, and also when the model
    string already carries them ('Territory Destroyer 2019-2023' + years
    '2019-2023' used to render as '... 2019-2023 2019-2023' in H1 and title)."""
    years = (v.get("years") or "").strip()
    name = drop_trailing_years(vname(v), years)
    if years and years.lower() in name.lower():
        years = ""
    return " ".join(f"{name} {years}".split())


def check_unique_vehicle_urls():
    """Fail loudly on colliding vehicle URLs instead of silently overwriting.

    Two entries like 'CR-V' and 'CR V' (or a blank slug) would otherwise write
    to the same directory with no warning."""
    seen = {}
    for v in VEHICLES:
        u = vurl(v)
        label = f'{v.get("make")} {v.get("model")}'
        if u in seen:
            raise ValueError(
                f"Duplicate vehicle URL {u}: {seen[u]!r} and {label!r}. "
                "Fix the make/model spelling so each entry gets its own page.")
        seen[u] = label


def logo():
    words = BRAND.upper().split()
    if len(words) >= 2:
        return f"{words[0]} <b>{words[1]}</b> " + " ".join(words[2:])
    return f"<b>{BRAND.upper()}</b>"


def vehicle_dropdown():
    if not VEHICLES:
        return ('<div class="dd-col"><h6>Coverage</h6>'
                '<a href="/shop-by-vehicle/">Vehicle index</a>'
                '<a href="javascript:void(0)" data-em="yale|zzcbtech.com">Ask for your model</a></div>')
    makes = {}
    for v in VEHICLES:
        makes.setdefault(v["make"], []).append(v)
    cols = []
    for make in sorted(makes):
        items = sorted(makes[make], key=lambda x: x["model"])
        links = "".join(f'<a href="{vurl(v)}">{v["model"]}</a>' for v in items[:9])
        more = f'<a href="/shop-by-vehicle/"><em>All {len(items)} models</em></a>' if len(items) > 9 else ""
        cols.append(f'<div class="dd-col"><h6>{make}</h6>{links}{more}</div>')
    return "".join(cols)


def nav(active=""):
    cats = ""
    for c in CATEGORIES:
        hl = ' style="color:var(--accent)"' if active == c["id"] else ""
        cats += f'<a href="/{c["id"]}/"{hl}>{c["nav"]}</a>'
    blog = '<a href="/blog/">Blog</a>' if ARTICLES else ""
    return f"""<nav><div class="wrap nav-in">
<a href="/" class="logo">{logo()}</a>
<a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-p nav-cta">Get Quote</a>
<div class="nav-links"><a href="/">Home</a>{cats}
<div class="dd"><a href="/shop-by-vehicle/" class="dd-t">Shop by Vehicle &#9662;</a><div class="dd-menu">{vehicle_dropdown()}</div></div>
{blog}<a href="javascript:void(0)" onclick="openQuote(this)" style="color:var(--accent)">Get Quote</a></div>
</div></nav>"""


def email_link(label="{e}", cls="", style="", subj="", keep_text=False):
    """An email anchor whose address never appears literally in the HTML.

    Cloudflare Email Address Obfuscation rewrote every literal address and every
    mailto: href on this zone into /cdn-cgi/l/email-protection#<hash>, and that
    endpoint answered 404 here, so the published "Email ..." button was dead
    (measured 2026-11-17; the feature is off now, but keeping the address out of
    the markup costs nothing and stays correct if it is switched back on).
    fillEmail() assembles href and, unless keep_text, the visible address too.
    """
    em = SITE.get("email") or ""
    if "@" not in em:
        return ""
    local, domain = em.split("@", 1)
    plain = local + "@" + domain
    attrs = ' class="%s"' % cls if cls else ""
    if style:
        attrs += ' style="%s"' % style
    sub = ' data-subj="%s"' % subj if subj else ""
    lbl = "" if keep_text else ' data-lbl="%s"' % label
    inner = label if keep_text else "Email us"
    return ('<a%s href="javascript:void(0)" data-em="%s|%s"%s%s>%s</a>'
            '<noscript><a%s href="mailto:%s">%s</a></noscript>'
            % (attrs, local, domain, lbl, sub, inner, attrs, plain, plain))


def quote_link(text, cls="", style="", subj=""):
    """A call to action that opens a mail draft. Its text is left as written."""
    return email_link(label=text, cls=cls, style=style, subj=subj, keep_text=True)

def quote_modal():
    bank = ""
    if SITE.get("bank_account"):
        bank = f"""<div class="bank"><h5>Bank Transfer Details</h5>
<div class="bank-row"><span class="blabel">Beneficiary</span><span class="bvalue">{SITE['bank_beneficiary']}</span></div>
<div class="bank-row"><span class="blabel">Account No.</span><span class="bvalue hl">{SITE['bank_account']}</span></div>
<div class="bank-row"><span class="blabel">Swift Code</span><span class="bvalue">{SITE['bank_swift']}</span></div>
<p class="bank-note">{SITE['bank_note']}</p></div>"""
    mail = email_link(label="Email {e}", cls="btn btn-p", subj="TPE mats enquiry")
    wa = ('<a class="btn btn-o" style="margin-top:10px" href="https://wa.me/%s" '
          'target="_blank" rel="noopener">WhatsApp +%s</a>' % (WA, WA))
    return f"""<div class="modal" id="modal"><div class="mbox">
<button class="mclose" onclick="closeQuote()">&times;</button>
<h3>Contact &amp; Payment Details</h3>
<p class="prod-line">Send your vehicle list, quantity and target market to the address below, or message us on WhatsApp. We reply within 24 hours on working days.</p>
<p style="margin:16px 0 8px">{mail}</p>
<p>{wa}</p>
{bank}
</div></div>"""

def quote_cta(text, cls="btn btn-p", product="", style=""):
    """A call to action that opens the enquiry form.

    Deliberately not an email_link: a mailto only fires for a visitor who has a
    mail client wired up, and most overseas buyers tap these on a phone where
    nothing at all happens. The form posts to Web3Forms and lands in the inbox
    that the access key is bound to.
    """
    attrs = ' class="%s"' % cls if cls else ""
    if style:
        attrs += ' style="%s"' % style
    prod = ' data-product="%s"' % product if product else ""
    return '<a href="javascript:void(0)" onclick="openQuote(this)"%s%s>%s</a>' % (attrs, prod, text)


def quote_form():
    """Enquiry form, rendered once per page inside #qmodal.

    Styling reuses the .fg / .fg2 / .mbtn classes that were already in theme.css
    from the form this site had before 2026-11-18. The access key is injected by
    js(); with no key configured the submit simply fails and the fallback email
    line is what the buyer sees, so the page never lies about having sent it.
    """
    return f"""<div class="modal" id="qmodal"><div class="mbox">
<button class="mclose" type="button" onclick="closeQuoteForm()">&times;</button>
<h3>Request a Wholesale Quote</h3>
<p class="prod-line" id="qfor">TPE floor liners, all-weather mats and cargo liners - factory-direct FOB pricing.</p>
<form id="qform" onsubmit="return sendQuote(event)" novalidate>
<div class="fg2">
<div class="fg"><label for="qName">Name *</label><input id="qName" name="name" type="text" autocomplete="name" required></div>
<div class="fg"><label for="qCompany">Company</label><input id="qCompany" name="company" type="text" autocomplete="organization"></div>
</div>
<div class="fg2">
<div class="fg"><label for="qEmail">Email *</label><input id="qEmail" name="email" type="email" autocomplete="email" required></div>
<div class="fg"><label for="qPhone">Phone / WhatsApp</label><input id="qPhone" name="phone" type="tel" autocomplete="tel"></div>
</div>
<div class="fg2">
<div class="fg"><label for="qCountry">Country</label><input id="qCountry" name="country" type="text" autocomplete="country-name"></div>
<div class="fg"><label for="qVehicle">Vehicle / model</label><input id="qVehicle" name="vehicle" type="text" placeholder="e.g. Toyota Hilux 2019"></div>
</div>
<div class="fg"><label for="qQty">Quantity</label><input id="qQty" name="quantity" type="text" placeholder="e.g. 300 sets, or one 20ft container"></div>
<div class="fg"><label for="qMsg">What do you need?</label><textarea id="qMsg" name="message" rows="4" placeholder="Vehicle list, target market, samples, OEM branding..."></textarea></div>
<input type="hidden" id="qProduct" name="product" value="">
<button class="mbtn" type="submit" id="qSend">Send Enquiry</button>
<p class="prod-line" id="qStatus" role="status" aria-live="polite" style="margin-top:12px"></p>
<noscript><p class="prod-line">This form needs JavaScript. Email {SITE.get('email','')} or message us on WhatsApp +{WA} instead.</p></noscript>
</form>
</div></div>"""


def footer():
    cat_links = "".join(f'<a href="/{c["id"]}/">{c["name"]}</a>' for c in CATEGORIES)
    if VEHICLES:
        top = sorted(VEHICLES, key=lambda v: (v["make"], v["model"]))[:6]
        veh_links = "".join(f'<a href="{vurl(v)}">{vname(v)}</a>' for v in top)
        veh_links += '<a href="/shop-by-vehicle/">All vehicles</a>'
    else:
        veh_links = '<a href="/shop-by-vehicle/">Shop by Vehicle</a>'
    veh_links += '<a href="/site-map/">Site map</a>'
    contact = email_link()
    return f"""<footer><div class="wrap">
<div class="foot">
<div><a href="/" class="logo">{logo()}</a><p style="color:var(--t3);font-size:.84rem;margin-top:12px">{SITE['tagline']}. OEM/ODM welcome, worldwide shipping.</p></div>
<div><h5>Categories</h5>{cat_links}</div>
<div><h5>Shop by Vehicle</h5>{veh_links}</div>
<div><h5>Contact</h5><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp: +{WA}</a>{contact}<a href="javascript:void(0)" onclick="openQuote(this)">Request a quote</a> <a href="javascript:void(0)" onclick="openContact()">Payment details</a></div>
 </div>
 <div class="copy"><a href="/privacy/" style="color:var(--t3);text-decoration:underline">Privacy &amp; cookies</a> &middot; &copy; {YEAR} {BRAND} ({DOMAIN}). All rights reserved. TPE floor liners, all-weather mats and cargo liners direct from the factory.</div>
 </div></footer>
 <script>var currentOrderProduct='';</script>
 {quote_modal()}
 {quote_form()}
 <script>{js()}</script>
</body></html>"""


def shell(title, desc, canonical, ogimg, body, ld="", extra_css=""):
    return head(title, desc, canonical, ogimg, ld, extra_css=extra_css) + body


def product_card(p):
    d = p["desc"][:110] + ("..." if len(p["desc"]) > 110 else "")
    url = f'/products/{p["slug"]}/'
    alt = p["name"]
    return (f'<a href="{url}" class="pc"><div class="pc-img">{picture(p["img"], alt, 400, 280, card=True)}'
            f'<span class="badge">{p["badge"]}</span></div><div class="pc-body"><h3>{p["name"]}</h3>'
            f'<p>{d}</p><div class="price-row"><span class="price">{p["price"]}</span>'
            f'<span class="moq">{p["moq"]}</span></div></div></a>')


def vehicle_card(v):
    n = len(products_for_vehicle(v))
    meta = (v["years"] or "year range on request") + (f' &middot; {v["body"]}' if v.get("body") else "")
    tag = f'{n} product{"s" if n != 1 else ""}' if n else "Ask for quote"
    return (f'<a class="vcard" href="{vurl(v)}"><b>{vname(v)}</b>'
            f'<span>{meta}</span><em>{tag} &rarr;</em></a>')


def ld_org():
    cert = ""
    return json.dumps({
        "@context": "https://schema.org", "@type": "Organization",
        "name": BRAND, "url": URL,
        "contactPoint": {"@type": "ContactPoint", "contactType": "sales",
                         "telephone": "+" + WA},
        "areaServed": {"@type": "Place", "name": "Worldwide"},
        "knowsAbout": ["TPE car floor liners", "3D floor liners", "all-weather floor mats",
                       "cargo liners", "car mat OEM ODM"],
    }, ensure_ascii=False)


def ld_crumbs(trail):
    items = []
    for i, (name, url) in enumerate(trail, start=1):
        items.append({"@type": "ListItem", "position": i, "name": name,
                      "item": url if url.startswith("http") else URL.rstrip("/") + url})
    return json.dumps({"@context": "https://schema.org", "@type": "BreadcrumbList",
                       "itemListElement": items}, ensure_ascii=False)


def ld_collection(name, desc, canonical):
    return json.dumps({"@context": "https://schema.org", "@type": "CollectionPage",
                       "name": name, "description": desc, "url": canonical}, ensure_ascii=False)


PRICE_RE = re.compile(r"^\s*\$?\s*([0-9]+(?:\.[0-9]+)?)\s*(?:-\s*([0-9]+(?:\.[0-9]+)?))?\s*/\s*([A-Za-z]+)\s*$")


def ld_offers(price, canonical):
    """Google requires offers.price; without it Product snippets and Merchant
    listings are both invalid (GSC 2026-10-22: "应指定 price ... 在 offers 中").

    The catalogue quotes a per-unit RANGE ("$8-19/set", 815 of 821 listings) and
    a few single prices. A range is expressed as AggregateOffer(lowPrice,
    highPrice) - the standard schema.org form for it - and a single quote as
    Offer(price). Both numbers are the listing's own; nothing is estimated.
    """
    base = {"priceCurrency": "USD",
            "availability": "https://schema.org/InStock",
            "url": canonical}
    m = PRICE_RE.match(price or "")
    if not m:
        return dict({"@type": "Offer"}, **base)
    low, high = m.group(1), m.group(2)
    if high:
        off = {"@type": "AggregateOffer", "lowPrice": low, "highPrice": high}
    else:
        off = {"@type": "Offer", "price": low}
    off.update(base)
    return off


def price_unit(price):
    """The unit the listing is quoted in - 'set', 'piece', 'bag' - or ''."""
    m = PRICE_RE.match(price or "")
    return (m.group(3) or "").lower() if m else ""


def unit_note(price):
    """State the unit beside the number, not only in the suffix.

    2026-12-09: the catalogue quotes 686 of 882 listings per set and 195 per
    piece. A buyer skimming "$19.90-49.80/piece" reads it as a set price, and one
    inbound enquiry rejected a USD 69/set quotation on exactly that reading ("I
    noticed ... approximately USD 20 per set"). The suffix is too easy to lose, so
    the unit is repeated here in words, and nothing about set composition or the
    set price is asserted that the listing itself does not state.
    """
    u = price_unit(price)
    if u.startswith("pie"):
        return ('<div class="pd-unit">Quoted <b>per piece</b>, not per set, and the MOQ is '
                'counted in pieces. A set is cut to the vehicle, so the number of pieces in a '
                'set depends on the model - the quotation states the set composition and the '
                'set price.</div>')
    if u.startswith("set"):
        return ('<div class="pd-unit">Quoted <b>per set</b> for the vehicle named above, and '
                'the MOQ is counted in sets. Set composition is confirmed on the quotation.</div>')
    if u.startswith("bag"):
        return '<div class="pd-unit">Quoted <b>per bag</b>, and the MOQ is counted in bags.</div>'
    return ""


def ld_product(p, canonical):
    props = []
    f = p.get("fitment") or {}
    if f.get("make"):
        props.append({"@type": "PropertyValue", "name": "Compatible Make", "value": f.get("make")})
    if f.get("model"):
        props.append({"@type": "PropertyValue", "name": "Compatible Model", "value": f.get("model")})
    if f.get("years"):
        props.append({"@type": "PropertyValue", "name": "Compatible Years", "value": f.get("years")})
    props.append({"@type": "PropertyValue", "name": "Material", "value": "TPE (Thermoplastic Elastomer)"})
    return json.dumps({
        "@context": "https://schema.org", "@type": "Product",
        "name": p["name"], "image": p["img"], "description": p["desc"],
        "brand": {"@type": "Brand", "name": BRAND},
        "additionalProperty": props,
        "offers": ld_offers(p.get("price", ""), canonical),
    }, ensure_ascii=False)


def ld_script(payload):
    return f'<script type="application/ld+json">{payload}</script>'


def faq_block(items, title="Frequently Asked Questions"):
    rows = "".join(
        f'<details class="faq"><summary>{q}</summary><div class="faq-a">{a}</div></details>'
        for q, a in items)
    return (f'<section><div class="wrap"><div class="sec-head"><div>'
            f'<span class="tag">FAQ</span><h2>{title}</h2></div></div>{rows}</div></section>')


def ld_faq(items):
    """Same source as the visible FAQ, so the markup and the rich-result data
    can never drift apart."""
    return json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q,
                        "acceptedAnswer": {"@type": "Answer", "text": a}}
                       for q, a in items]}, ensure_ascii=False)


def vehicle_faq(v):
    """Answers restate only what the catalogue actually knows; where a fact is
    missing they ask for it instead of asserting it."""
    year_line = (f'These listings are moulded for the {vfull(v)}.'
                 if v.get("years") else
                 f'These listings are moulded for the {vname(v)}; the catalogue does not state a year range for it.')
    hand_line = (f'This vehicle is listed as {v["hand"]}.'
                 if v.get("hand") else
                 'Both left- and right-hand drive versions can be tooled.')
    return [
        ("Will these liners fit my exact year?", year_line +
         " Fitment changes between generations, so send us the model year and body type and we confirm before you order."),
        ("Do you make left-hand and right-hand drive versions?", hand_line +
         " Tell us which side the driver sits on when you place the order."),
        ("Can I put my own brand on the mats?",
         "Yes. OEM and ODM orders can carry your brand mark, colour and packaging, subject to a tooling check and sample approval."),
        ("What is the minimum order quantity?",
         "The MOQ printed on each listing is that listing's own minimum. Send your target quantity and destination country and we confirm what we can do."),
        ("How do I get a sample before ordering in bulk?",
         "Use the quote form or WhatsApp with your vehicle, quantity and destination. A first-article sample can be arranged before mass production."),
    ]


def product_faq(p):
    f = p.get("fitment") or {}
    veh = f'{f.get("make", "")} {f.get("model", "")}'.strip()
    lead = (f'This listing is for the {veh}. ' if veh
            else 'Tell us your vehicle and we confirm the fitment. ')
    return [
        ("How do I confirm this fits my car?", lead +
         "Send the year, body type and drive side; we check the tooling and confirm before production."),
        ("What is it made of?",
         "TPE, a thermoplastic elastomer. It contains no plasticiser, so it does not give off the chemical smell PVC mats develop in a hot cabin, and it stays flexible in cold weather."),
        ("How do I clean it?",
         "Shake out loose dirt, then hose it down or wipe with a damp cloth. Mild detergent is enough - no solvent and no machine washing."),
        ("Can it be branded for my shop?",
         "Yes, OEM and ODM branding is available. Send your artwork, colour and packaging requirements with the enquiry."),
    ]


def breadcrumb(trail):
    parts = []
    for i, (name, url) in enumerate(trail):
        if url and i < len(trail) - 1:
            parts.append(f'<a href="{url}">{name}</a>')
        else:
            parts.append(name)
    return '<div class="wrap crumb">' + " &rsaquo; ".join(parts) + "</div>"


# ---------------------------------------------------------------------------
# home
# ---------------------------------------------------------------------------

def finder_block():
    return f"""<div class="finder">
<div class="finder-row">
<div><label>Year</label><select id="fYear"></select></div>
<div><label>Make</label><select id="fMake"></select></div>
<div><label>Model</label><select id="fModel"></select></div>
<div><a class="btn btn-p" href="javascript:void(0)" onclick="openQuote(this)">Get Quote</a></div>
</div>
<p class="finder-note" style="margin-top:14px">Not in the list? Send us the make, model and year - we check the tooling and come back with price and sample lead time. <a href="javascript:void(0)" data-em="yale|zzcbtech.com" style="color:var(--accent)">Request your vehicle</a></p>
<p class="finder-note" id="fStatus"></p>
<div class="finder-res" id="fResult"></div>
</div>"""


def tpe_table():
    rows = [
        ("Odour", "Odourless - no plasticiser to evaporate", "Smell from plasticiser release", "Strong rubber smell"),
        ("Cold weather", "Stays flexible at low temperature", "Hardens and can crack", "Stiffens when freezing"),
        ("Recycling", "100 percent recyclable", "Difficult to recycle", "Limited recyclability"),
        ("Halogen content", "Halogen-free", "Contains chlorine from PVC", "None"),
        ("Moulding accuracy", "Laser-measured 3D forms, deep trays", "Good but softer detail", "Limited shape complexity"),
        ("Feel and finish", "Matte, non-slip, low gloss", "Glossy, can feel slick", "Heavy, coarse grain"),
    ]
    body = "".join(f'<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>' for r in rows)
    return f"""<div class="tbl"><table class="specs">
<tr><td style="background:var(--card2);color:var(--t2)">Property</td><td style="background:var(--card2);color:var(--accent);font-weight:600">TPE</td><td style="background:var(--card2);color:var(--t2)">PVC</td><td style="background:var(--card2);color:var(--t2)">Rubber</td></tr>
{body}</table></div>
<p style="color:var(--t3);font-size:.78rem">Comparison based on general polymer properties. Ask for our own test reports for the compounds we mould.</p>"""


def index_html():
    nv = len(VEHICLES)
    np_ = len(PRODUCTS)

    # --- hero visual -------------------------------------------------------
    # A front+rear 3D set on a white backdrop, so the first screen shows the
    # product instead of only a paragraph. Checked against the repo at build
    # time: a missing file degrades to a text-only hero, never a broken image.
    hero_img = "/images/volvo-xc90-floor-liners.jpg"
    hero_shot = ""
    if img_exists(hero_img):
        hero_shot = ('<figure class="hp-shot">'
                     + picture(hero_img,
                               "3D TPE floor liner set moulded to one vehicle floor pan",
                               800, 800, loading="eager")
                     + '</figure>')

    # --- fact strip --------------------------------------------------------
    facts = [(str(nv) if nv else "New", "Vehicle Models Covered"),
             (str(np_) if np_ else "Soon", "Products Online"),
             ("4", "Mat Categories"),
             ("LHD / RHD", "Tooling Options")]
    facts_html = "".join(f"<div><b>{n}</b><span>{l}</span></div>" for n, l in facts)

    # --- category tiles ----------------------------------------------------
    # One real photo per category, picked per category rather than "first
    # listing in the file", so the trunk tile actually shows a cargo liner.
    cat_photo = {
        "floor-liners": "/images/xpeng-g3-floor-liners.jpg",
        "all-weather-mats": "/images/toyota-corolla-all-weather-mats-3.jpg",
        "trunk-mats": "/images/toyota-corolla-trunk-mats-2.jpg",
        "double-layer-mats": "/images/volkswagen-tiguan-double-layer-mats.jpg",
    }
    per_cat = {}
    for p in PRODUCTS:
        per_cat[p["cat"]] = per_cat.get(p["cat"], 0) + 1
    tiles = []
    for c in CATEGORIES:
        ph = cat_photo.get(c["id"], "")
        shot = ""
        if ph and img_exists(ph):
            shot = f'<div class="cat-img">{picture(ph, c["name"] + " sample", 800, 800)}</div>'
        n = per_cat.get(c["id"], 0)
        tiles.append(f'<a href="/{c["id"]}/" class="cat-card">{shot}'
                     f'<div class="cat-body"><h3>{c["name"]}</h3><p>{c["blurb"]}</p>'
                     f'<span>{n} products &middot; Browse &rarr;</span></div></a>')
    cat_cards = "".join(tiles)

    # --- featured products -------------------------------------------------
    if PRODUCTS:
        cards = "".join(product_card(p) for p in PRODUCTS[:9])
        best = f'<div class="grid">{cards}</div>'
        best_more = f'<div style="text-align:center;margin-top:34px"><a href="/shop-by-vehicle/" class="btn btn-o">Browse by vehicle ({nv})</a></div>' if nv else ""
    else:
        best = ('<div class="empty"><b>Catalogue is being loaded.</b> Product pages go live as soon as the '
                'factory catalogue and fitment data are confirmed - every listing carries the exact year '
                'range, body type and drive side it fits. Tell us your vehicle and we will quote from '
                'existing tooling right away.</div>')
        best_more = ""

    # --- vehicle index (hairline rows, not a card per vehicle) -------------
    if VEHICLES:
        vs = sorted(VEHICLES, key=lambda x: (x["make"], x["model"]))[:8]
        rows = []
        for v in vs:
            n = len(products_for_vehicle(v))
            yrs = v["years"] or "year range on request"
            tag = f'{n} mat{"s" if n != 1 else ""}'
            rows.append(f'<a class="mk" href="{vurl(v)}"><b>{v["make"]}</b>'
                        f'<span>{v["model"]} &middot; {yrs} &middot; {tag}</span></a>')
        veh_sec = (f'<section id="vehicles"><div class="wrap">\n'
                   f'<div class="sec-head"><div><span class="tag">Fitment Index</span>'
                   f'<h2>Vehicle Coverage</h2></div>'
                   f'<a href="/shop-by-vehicle/">All vehicles &rarr;</a></div>\n'
                   f'<div class="mk-grid">{"".join(rows)}</div></div></section>')
    else:
        veh_sec = ('<section id="vehicles"><div class="wrap">\n'
                   '<div class="sec-head"><div><span class="tag">Fitment Index</span>'
                   '<h2>Vehicle Coverage</h2></div>'
                   '<a href="/shop-by-vehicle/">Vehicle index &rarr;</a></div>\n'
                   '<div class="empty"><b>The mould coverage list is being compiled.</b> Send us the make, '
                   'model and year you need and our engineer checks the tooling list the same day - if we '
                   'already have the mould we quote FOB price and sample lead time immediately.</div>\n'
                   '</div></section>')

    body = f"""<body class="home">
{nav()}
<header class="hp-hero"><div class="wrap hp-in">
<div class="hp-copy">
<p class="eyebrow">TPE floor liners &middot; OEM / ODM &middot; Factory direct</p>
<h1>3D TPE Car Floor Liners - <span>Factory Direct</span>, Custom Fit</h1>
<p class="lede">We mould TPE floor liners, all-weather mats and cargo liners for specific vehicles - not universal rubber sheets. Tell us the year, make and model and we quote from existing tooling.</p>
<div class="hp-cta"><a href="#finder" class="btn btn-p">Find Mats for My Car</a>
<a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-o">Get Wholesale Quote</a>
<a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp</a></div>
</div>
{hero_shot}
</div></header>
<div class="strip"><div class="wrap strip-in">{facts_html}</div></div>
<section id="finder" class="finder-band"><div class="wrap">
<div class="fb-head"><div><h2>Find mats for your car</h2>
<p>Pick year, make and model - we show every TPE mat we can mould for that vehicle.</p></div>
<a href="/shop-by-vehicle/">Browse all vehicles &rarr;</a></div>
{finder_block()}
</div></section>
<section id="cats"><div class="wrap">
<div class="sec-head"><h2>Product Categories</h2><a href="/shop-by-vehicle/">Shop by vehicle &rarr;</a></div>
<div class="cat-grid">{cat_cards}</div></div></section>
<section id="bestsellers"><div class="wrap">
<div class="sec-head"><div><span class="tag">Catalogue</span><h2>Featured TPE Liners</h2></div></div>
{best}{best_more}</div></section>
{veh_sec}
<section id="why-tpe" style="background:var(--bg2)"><div class="wrap">
<div class="sec-head"><div><span class="tag">Material</span><h2>Why TPE - Not PVC or Rubber</h2></div></div>
{tpe_table()}</div></section>
<section id="oem"><div class="wrap">
<div class="sec-head"><div><span class="tag">OEM / ODM</span><h2>From Vehicle Scan to Container</h2></div></div>
<div class="feats">
<div class="feat"><h4>1. Fitment Check</h4><p>Send make, model, year, body type and drive side. We confirm existing tooling or quote a new mould.</p></div>
<div class="feat"><h4>2. Sample</h4><p>First-article sample in your colour and thickness so you can test the fit before committing.</p></div>
<div class="feat"><h4>3. Mould &amp; Mass Production</h4><p>Tooling, compound, brand marking and packaging set to your market requirements.</p></div>
<div class="feat"><h4>4. Packing &amp; Shipping</h4><p>Export cartons, container loading plan and full document set for your customs broker.</p></div>
</div>
<p style="color:var(--t2);margin-top:22px;font-size:.92rem">Send us your specification or a photo of the vehicle floor - our engineer replies with tooling status, FOB price and sample lead time. <a href="https://wa.me/{WA}" style="color:var(--accent)" target="_blank" rel="noopener">Start on WhatsApp</a>.</p>
</div></section>
<section id="contact" class="cta"><div class="wrap">
<h2>Sourcing TPE Car Mats?</h2>
<p>Factory-direct FOB pricing, low MOQ, samples before bulk. Send your vehicle list and target market.</p>
<a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-p">Get Wholesale Quote</a>
<a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp +{WA}</a>
</div></section>
<script>{finder_js()}</script>
{footer()}"""

    title = f"TPE Car Floor Liners Factory - 3D Custom Fit Liners, Mats & Cargo Liners | {BRAND}"
    desc = ("Factory-direct 3D TPE car floor liners, all-weather mats and cargo liners moulded for specific "
            "vehicles. Odourless TPE, OEM/ODM, low MOQ, worldwide shipping.")
    return shell(title, desc, URL, og_image("/images/og-default.jpg"), body,
                 ld_script(ld_org()), extra_css=HOME_CSS)


# ---------------------------------------------------------------------------
# category / product / vehicle / blog pages
# ---------------------------------------------------------------------------

def category_stats(cid):
    """Numbers printed on a category page are counted from the listings shown on
    that same page, so a catalogue change can never leave a stale figure in the
    copy. Placeholders available to tools/category_copy.json: {{LISTINGS}},
    {{MODELS}}, {{PRICE_LOW}}, {{PRICE_HIGH}}, {{MOQ10}}, {{MOQ1}}, plus the
    per-unit split {{N_SET}}, {{PRICE_SET_LOW}}, {{PRICE_SET_HIGH}}, {{N_PIECE}},
    {{PRICE_PIECE_LOW}}, {{PRICE_PIECE_HIGH}}.

    2026-12-09: the catalogue quotes 686 of 882 listings per set and 195 per
    piece, and every category mixes the two. A single min/max across the category
    therefore prints a range whose floor and ceiling are in different units -
    floor liners read "$8 - $49.80" where the ceiling is a per-piece figure and
    the median listing is per-set (max $35). The per-unit figures are what the
    copy now uses; PRICE_LOW/PRICE_HIGH stay for compatibility only.
    """
    items = [p for p in PRODUCTS if p["cat"] == cid]
    models, low, high = set(), [], []
    units = {}
    for p in items:
        f = p.get("fitment") or {}
        if f.get("make") and f.get("model"):
            models.add((f["make"], f["model"]))
        m = PRICE_RE.match(p.get("price") or "")
        if m:
            lo = float(m.group(1))
            hi = float(m.group(2) or m.group(1))
            low.append(lo)
            high.append(hi)
            d = units.setdefault((m.group(3) or "").lower(), {"low": [], "high": [], "n": 0})
            d["low"].append(lo)
            d["high"].append(hi)
            d["n"] += 1

    def money(x):
        return f"${x:.2f}" if x != int(x) else f"${int(x)}"

    moq = [p.get("moq", "") for p in items]
    out = {
        "LISTINGS": str(len(items)),
        "MODELS": str(len(models)),
        "PRICE_LOW": money(min(low)) if low else "",
        "PRICE_HIGH": money(max(high)) if high else "",
        "MOQ10": str(sum(1 for x in moq if x.strip().lower().startswith("moq 10 set"))),
        "MOQ1": str(sum(1 for x in moq if x.strip().lower().startswith("moq 1 set"))),
        "N_SET": "0", "PRICE_SET_LOW": "", "PRICE_SET_HIGH": "",
        "N_PIECE": "0", "PRICE_PIECE_LOW": "", "PRICE_PIECE_HIGH": "",
    }
    for unit, key in (("set", "SET"), ("piece", "PIECE")):
        d = units.get(unit)
        if not d:
            continue
        out["N_" + key] = str(d["n"])
        out["PRICE_" + key + "_LOW"] = money(min(d["low"]))
        out["PRICE_" + key + "_HIGH"] = money(max(d["high"]))
    return out


def category_html(cid):
    c = next(x for x in CATEGORIES if x["id"] == cid)
    items = [p for p in PRODUCTS if p["cat"] == cid]
    canonical = f'{URL}{cid}/'
    title = f'{c["name"]} - TPE Car Mats, Factory Direct | {BRAND}'
    desc = (f'{c["blurb"]} FOB pricing, OEM/ODM welcome, low MOQ.')[:158]
    if items:
        cards = "".join(product_card(p) for p in items)
        head_html = f'<div class="sec-head"><div><span class="tag">{c["name"]}</span><h1>{c["name"]}</h1><p style="color:var(--t3);margin-top:8px">{len(items)} products in this category.</p></div></div>'
        grid = f'<div class="grid">{cards}</div>'
    else:
        head_html = f'<div class="sec-head"><div><span class="tag">{c["name"]}</span><h1>{c["name"]}</h1></div></div>'
        grid = ('<div class="empty"><b>Listings for this category are being finalised.</b> Each product page '
                'states the exact make, model, year range and drive side it fits. Ask us for the vehicle you '
                'need and we reply with tooling status and FOB price.</div>')
    ld = ld_script(ld_collection(c["name"], desc, canonical)) + \
         ld_script(ld_crumbs([("Home", "/"), (c["name"], f"/{cid}/")]))
    # The guide copy carries {{...}} slots; fill them from this category's own
    # listings so every published figure is countable from the page it sits on.
    guide_html = CATEGORY_COPY.get(cid) or ""
    if guide_html:
        for slot, val in category_stats(cid).items():
            guide_html = guide_html.replace("{{" + slot + "}}", val)
    body = f"""<body>
{nav(cid)}
{breadcrumb([("Home", "/"), (c["name"], f"/{cid}/")])}
<section><div class="wrap">
{head_html}
{('<div class="guide">' + guide_html + '</div>') if guide_html else ''}
{grid}
</div></section>
<section id="contact" class="cta"><div class="wrap">
<h2>Need Bulk Pricing for {c["name"]}?</h2>
<p>Send your vehicle list and target market - we quote from existing tooling and suggest the SKUs that move in your country.</p>
<a href="javascript:void(0)" onclick="openQuote(this)" data-product="{c["name"]}" class="btn btn-p">Get Wholesale Quote</a>
<a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp +{WA}</a>
</div></section>
{footer()}"""
    og = og_image(items[0]["img"]) if items else ""
    return shell(title, desc, canonical, og, body, ld)


def product_page(p):
    canonical = f'{URL}products/{p["slug"]}/'
    title = f'{p["name"]} | Factory Direct | {BRAND}'
    desc = p["desc"][:155]
    cat = category_name(p["cat"])
    f = p.get("fitment") or {}

    fit_rows = []
    if f:
        for label, key in (("Make", "make"), ("Model", "model"), ("Years", "years"),
                           ("Body", "body"), ("Drive side", "hand")):
            if f.get(key):
                fit_rows.append(f'<div><span>{label}</span><b>{f[key]}</b></div>')
        if f.get("positions"):
            fit_rows.append(f'<div><span>Positions</span><b>{", ".join(f["positions"])}</b></div>')
    fit_html = ""
    if fit_rows:
        vs = vehicles_for_product(p)
        more = ""
        if vs:
            more = f'<p style="font-size:.84rem;margin-top:10px"><a href="{vurl(vs[0])}" style="color:var(--accent)">See all mats for {vs[0]["make"]} {vs[0]["model"]} &rarr;</a></p>'
        fit_html = f'<div class="block"><h4>Vehicle Fitment</h4><div class="fit">{"".join(fit_rows)}</div>{more}</div>'

    specs = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in p["specs"])
    pts = "".join(f"<li>{x}</li>" for x in p["points"])

    # Related products.
    # The previous version started from same-category neighbours, so the "Fits
    # the Same Vehicle" heading was false on almost every page - it presented
    # three unrelated cars as sharing a fitment. Fitment is a claim, not a
    # decoration, so order the pool by real fitment and only make the claim when
    # every card shown actually matches.
    f_make = (f.get("make") or "").strip().lower()
    f_model = (f.get("model") or "").strip().lower()

    def _fkey(o):
        of = o.get("fitment") or {}
        return ((of.get("make") or "").strip().lower(),
                (of.get("model") or "").strip().lower())

    same_model, same_make, same_cat = [], [], []
    for other in PRODUCTS:
        if other["slug"] == p["slug"]:
            continue
        omk, om = _fkey(other)
        if f_model and om and om == f_model and omk == f_make:
            same_model.append(other)
        elif f_make and omk == f_make:
            same_make.append(other)
        elif other["cat"] == p["cat"]:
            same_cat.append(other)
    related = (same_model + same_make + same_cat)[:3]

    if f_model and len(same_model) >= len(related):
        rel_tag, rel_head = "Fitment", "Fits the Same Vehicle"
    else:
        rel_tag, rel_head = "Related", "More From Our Range"
    rel_html = (f'<section class="related"><div class="wrap"><div class="sec-head"><div>'
                f'<span class="tag">{rel_tag}</span><h2>{rel_head}</h2></div></div>'
                f'<div class="grid">{"".join(product_card(x) for x in related)}</div></div></section>'
                if related else "")

    trail = [("Home", "/"), (cat, f'/{p["cat"]}/')]
    if f.get("make") and f.get("model"):
        trail.append((f'{f["make"]} {f["model"]}', ""))
    trail.append((p["name"], ""))
    ld = ld_script(ld_product(p, canonical)) + ld_script(ld_crumbs(trail[:2] + [(p["name"], "")])) + \
         ld_script(ld_faq(product_faq(p)))
    body = f"""<body>
{nav(p["cat"])}
{breadcrumb(trail)}
<div class="wrap pd">
<div class="pd-img">{picture(p["img"], p["name"], 800, 600, card=False, loading="eager")}</div>
<div class="pd-info">
<h1>{p["name"]}</h1>
<div class="pd-price">{p["price"]}</div>
{unit_note(p["price"])}
<div class="pd-moq">{p["moq"]} &middot; FOB China &middot; Worldwide shipping</div>
<p class="pd-desc">{p["desc"]}</p>
<div class="cta-row">
<a href="javascript:void(0)" onclick="openQuote(this)" data-product="{p["name"]}" class="btn btn-p">Get Wholesale Quote</a>
<a href="https://wa.me/{WA}?text={p["slug"].replace("-", "%20")}%20inquiry" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp Inquiry</a>
</div>
{fit_html}
<div class="block"><h4>Material: TPE (Thermoplastic Elastomer)</h4>
<ul><li>Odourless - no plasticiser, no chemical smell in a hot cabin</li>
<li>Flexible in cold weather, does not go brittle</li>
<li>Halogen-free and 100 percent recyclable</li>
<li>Laser-measured 3D form with raised edges to hold water, mud and snow</li></ul></div>
<table class="specs">{specs}</table>
<div class="pts"><h4>Why Buyers Choose This Product</h4><ul>{pts}</ul></div>
</div>
</div>
{faq_block(product_faq(p))}
{rel_html}
{footer()}"""
    return shell(title, desc, canonical, og_image(p["img"]), body, ld)


# ---------------------------------------------------------------------------
# GEO additions for individual vehicle pages (2026-11-24)
# ---------------------------------------------------------------------------
# Only the pages listed here get them, so the other vehicle pages keep their
# current markup. `definition` is written to be quotable on its own; the
# sentence that follows it is built in geo_lead() from the same `prods` list
# that renders the grid below, so the listing count, category, price and MOQ on
# the page can never disagree with the page's own data.
VEHICLE_GEO = {
    "ford-f150-raptor": {
        "definition": (
            "Ford F150 Raptor floor liners on this page are 3D TPE trays moulded to the "
            "pickup footwell, with raised edges and a moulding that follows the contour so "
            "the liner sits low instead of bunching under the pedals."),
        "qa": ("Does this page state a model year for the F150 Raptor?",
               "No. The catalogue gives no year range for it. Fitment changes between "
               "generations, so send the exact model year and body type and the mould is "
               "checked against that year before the order is confirmed."),
    },
    "ford-fiesta": {
        "definition": (
            "Ford Fiesta floor liners on this page are 3D TPE trays built from a "
            "laser-measured three-dimensional pattern, with raised side walls and a deep "
            "channel that holds slush and grit away from the carpet."),
        "qa": ("What positions are available for the Ford Fiesta?",
               "The catalogue does not state which positions the set covers, so confirm "
               "the piece count for this listing before ordering."),
    },
    "ford-fiesta-prius-rav4-prado": {
        "definition": (
            "This page is a multi-model listing: its model name names four vehicles - "
            "Fiesta, Prius, RAV4 and Prado - so fitment is confirmed per vehicle rather "
            "than taken from the page title."),
         "qa": ("Which vehicles does this listing cover?",
                "The listing names the Fiesta, Prius, RAV4 and Prado. Because one set is "
                "sold under four vehicle names, fitment for your own vehicle has to be "
                "confirmed before the order is placed."),
     },
    # 2026-11-26 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (day ordinal * 3) % 301). Facts below come only from the catalogue
    # entry and the listing text on the page itself.
    "ford-ranger-f150": {
        "definition": (
            "Ford Ranger F150 floor liners on this page are 3D TPE trays moulded to the "
            "pickup footwell and sold as a single set from a one-set minimum, which is the "
            "quantity a distributor needs to check the tooling before committing to volume."),
        "qa": ("Is this page for the Ford Ranger or the Ford F-150?",
               "The catalogue carries Ranger F150 as one combined model name, and the "
               "fitment index also lists a Ford Ranger page and a Ford F-150 page "
               "separately. Because this one set is sold under a combined name, send the "
               "exact model and year so the mould is checked before the order is placed."),
    },
    "ford-territory-destroyer": {
        "definition": (
            "Ford Territory Destroyer floor mats on this page are custom-fit all-weather "
            "TPE mats moulded to the vehicle footwell, in a compound that stays flexible in "
            "cold weather instead of cracking, so the mat lifts out without splitting in a "
            "freezing cabin."),
        "qa": ("Does this page state a model year for the Ford Territory Destroyer?",
               "No. The catalogue gives no year range for this entry. A separate page "
               "covers the 2019-2023 band of the same model; for any other year send the "
               "model year and body type and the mould is checked before the order is "
               "confirmed."),
    },
    "ford-territory-destroyer-2019-2023": {
        "definition": (
            "The Ford Territory Destroyer 2019-2023 floor liner on this page is a "
            "single-layer five-dimensional TPE tray moulded to the footwell of that year band, "
            "with raised moulded walls and a waterproof non-slip surface, supplied in "
            "three- or five-piece sets."),
        "qa": ("Is this listing a three-piece or a five-piece set?",
               "The listing says sets are supplied in three or five pieces, and it does not "
               "tie either count to a named position, so state the piece count you need "
               "when you order and it is confirmed against the mould for your year."),
    },
    # 2026-11-28 GEO batch (same round-robin: single-listing vehicle pages, slug
    # order, start = (day ordinal * 3) % 301 -> 90, three Geely pages). Facts come
    # only from the catalogue row and the listing text rendered on the page.
    "geely-ex": {
        "definition": (
            "Geely EX floor liners on this page are 3D TPE trays moulded per vehicle "
            "from a laser-measured three-dimensional pattern, with raised side walls and "
            "a deep channel that holds slush, grit and spilled drinks away from the "
            "carpet."),
        "qa": ("Is the Geely EX liner sold as a set or by the piece?",
               "As a set. The single listing for this model reads $12-20/set with a "
               "one-set minimum, and the set is made up per vehicle. Send your model year "
               "and the mould is checked before the order is confirmed."),
    },
    "geely-ex2-ex5": {
        "definition": (
            "Geely EX2 EX5 floor liners on this page are 3D TPE trays with an anti-slip "
            "backing, raised side walls and a deep channel, in a compound with no "
            "plasticiser, so the mat does not smell in a hot cabin and stays flexible in "
            "cold weather instead of going brittle."),
        "qa": ("Is the Geely EX2 EX5 liner priced per set or per piece?",
               "Per piece. The listing reads $12-20/piece with a 10-piece minimum, so "
               "quantity is ordered in pieces rather than as a numbered set. Tell us the "
               "piece count your vehicle needs and it is confirmed against the mould "
               "before the order is placed."),
    },
    "geely-ex2-xingyuan-ev": {
        "definition": (
            "The Geely EX2 Xingyuan EV floor liner on this page is a TPE tray moulded on "
            "tool W-273 to the footwell of the electric model rather than cut from a "
            "trimmed outline, with raised sides and a deep channel that hold water, dust "
            "and grit inside the liner."),
        "qa": ("Is the Xingyuan EV liner a three-piece or a five-piece set?",
               "The listing gives the set as three or five pieces and does not tie "
               "either count to a named position, so state the piece count you need and "
               "it is confirmed against the W-273 mould for your year."),
    },
    # 2026-11-30 GEO batch (same round-robin: single-listing vehicle pages, slug
    # order, start = (333 * 3) % 301 -> 96, three Geely pages). Every fact below is
    # read off that page's own catalogue row and the listing text it renders.
    "geely-ex5-starray-cityray-coolray": {
        "definition": (
            "Geely EX5 STARRAY CITYRAY COOLRAY floor liners on this page are 3D TPE "
            "trays with high side walls and full-coverage moulding, and the model name "
            "carries four separate Geely vehicles - the EX5, Starray, Cityray and "
            "Coolray - so fitment is confirmed per vehicle rather than read off the page "
            "title."),
        "qa": ("Which Geely models does this page cover?",
               "Four: the EX5, STARRAY, CITYRAY and COOLRAY. The catalogue stores them "
               "as one model name and the order is placed against it, so tell us which "
               "of the four you need and the model year, and the mould is checked "
               "against that vehicle before the order is confirmed."),
    },
    "geely-g6": {
        "definition": (
            "Geely g6 mats on this page are all-weather TPE mats with a raised perimeter "
            "rather than a deep-channel liner, moulded for the left-hand-drive footwell, "
            "and mud and spills rinse off them instead of soaking in."),
        "qa": ("Is this a flat mat or a deep-dish liner for the Geely g6?",
               "A flat mat. The single listing for this model is an all-weather mat with "
               "a raised perimeter, listed for left-hand drive, and no floor liner or "
               "cargo liner is listed for the g6 on this page. Send the model year and "
               "the mould is checked before the order is confirmed."),
    },
    "geely-galaxy-l6-edge": {
        "definition": (
            "The Geely Galaxy L6 Edge cargo liner on this page is a TPE tray covering "
            "the cargo area, with a raised lip that holds water, mud and grit inside the "
            "liner instead of letting it run into the trim; the listing text also writes "
            "the name as Galaxy L6 Edge Wrap."),
        "qa": ("Does this page cover the footwells or the cargo area?",
               "The cargo area. The single listing for this model is a trunk mat / cargo "
               "liner with a raised lip, and no footwell liner is listed for the Galaxy "
               "L6 Edge on this page."),
    },
    # 2026-12-02 GEO batch (same round-robin: single-listing vehicle pages, slug
    # order, start = (335 * 3) % 301 -> 102, three Geely pages). Facts below are
    # read off each page's catalogue row and the listing text that row renders.
    "geely-xingrui-oriental": {
        "definition": (
            "The Geely Xingrui Oriental floor liner on this page is a custom-fit 3D TPE "
            "set, made up per vehicle and moulded for left-hand drive, with raised side "
            "walls and a deep channel that holds slush, grit and spilled drinks away from "
            "the carpet."),
        "qa": ("Is the Xingrui Oriental liner made for left-hand drive only?",
               "Yes. The page lists the drive side as LHD and the listing describes the "
               "sets as moulded for LHD vehicles; no right-hand-drive version is listed "
               "for this model. The catalogue also gives no model year for the Xingrui "
               "Oriental, so send your year and the mould is checked before the order is "
               "confirmed."),
    },
    "geely-xingye": {
        "definition": (
            "The Geely Xingye floor liner on this page is a custom-fit 3D TPE set built "
            "from a laser-measured three-dimensional form, and the 2021 model year it is "
            "tooled for comes from the listing's own title rather than from a separately "
            "stated fitment range."),
        "qa": ("Which model year does this Geely Xingye page cover?",
               "2021. That is the year named in the listing's own title, and the page's "
               "Years field shows the same 2021; this is the only Xingye entry in the "
               "catalogue. Fitment changes between model years, so if yours is a "
               "different one, send it and the mould is checked before the order is "
               "confirmed."),
    },
     "geely-xingyuan": {
         "definition": (
             "The Geely Xingyuan floor liner on this page is a custom-fit 3D TPE set whose "
             "piece count the listing does not fix - it states that set composition is "
             "confirmed on the quotation - and the same listing says both left- and "
             "right-hand drive versions can be tooled."),
         "qa": ("How many pieces are in one Geely Xingyuan set?",
                "The listing does not state a piece count: it says set composition is "
                "confirmed on the quotation, and this page lists no positions for the "
                "model. Tell us which positions you need and the piece count is confirmed "
                "in the quote."),
     },
     # 2026-12-04 GEO batch (same round-robin: single-listing vehicle pages, slug
     # order, start = (337 * 3) % 301 -> 108). Facts below are read off each page's
     # own catalogue row and the listing text that row renders on the page itself.
     "haval-h6": {
         "definition": (
             "Haval H6 all-weather mats on this page are custom-fit TPE mats moulded to "
             "the 2021-2024 H6 footwell in 5 mm material, halogen-free and recyclable, in "
             "a compound with no plasticiser, so there is no chemical smell in a hot cabin "
             "and mud and spills rinse straight off."),
         "qa": ("Is the Haval H6 mat priced per piece or as a set?",
                "Per piece. The listing is priced at $17/piece with a 10-piece minimum and "
                "separately says sets are made up per vehicle, so state the piece count "
                "your car needs and it is confirmed against the mould before the order is "
                "placed."),
     },
     "haval-h6-2021-2024": {
         "definition": (
             "The Haval H6 2021-2024 floor liner on this page is a three-piece 3D TPE set "
             "moulded to the footwell of that year range in 5 mm material, odourless and "
             "halogen-free, and it stays flexible in cold weather instead of cracking."),
         "qa": ("Which positions does the three-piece Haval H6 2021-2024 set cover?",
                "The listing states a three-piece set for 2021-2024 but does not name which "
                "positions those three pieces cover, and this page carries no positions "
                "field for the model. Tell us which footwells you need covered and the "
                "piece count is confirmed against the mould before ordering."),
     },
     "honda-accord-11th": {
         "definition": (
             "Honda Accord 11th floor liners on this page are custom-fit 3D TPE trays made "
             "up per vehicle for model year 2023, odourless and halogen-free, and they "
             "rinse clean rather than needing to be scrubbed."),
         "qa": ("Does this page state a model year for the Honda Accord 11th?",
                "Yes - 2023. That is the only year the catalogue gives for this entry and "
                "the listing's own title names the same year. Fitment changes between model "
                "years, so if your Accord is a different one, send the year and the mould "
                "is checked before the order is confirmed."),
     },
    # 2026-12-06 GEO batch (same round-robin: single-listing vehicle pages, slug
    # order, start = (339 * 3) % 296 -> 129). All three pages are cargo-liner
    # listings whose model names end in a descriptor lifted from the supplier
    # title, so each definition says what that word refers to instead of
    # presenting it as a factory trim.
    "hyundai-elantra-liquid": {
        "definition": (
            "This page carries one cargo-area liner listing for the Hyundai Elantra, and "
            "the word 'Liquid' in its model name is not a Hyundai trim: it is the "
            "descriptor from the supplier's own listing title (Dust Proof Liquid Block), "
            "which says what the mat is made to block rather than naming a variant of the "
            "car."),
        "qa": ("Is 'Elantra Liquid' a Hyundai trim level?",
               "No. It is the model name this catalogue entry carries, taken from a "
               "listing that pairs the Elantra with a Dust Proof Liquid Block "
               "description. The page states no year range, no body type and no "
               "positions, so send the model year and body style and the mould is "
               "checked against them before the order is confirmed."),
    },
    "hyundai-elantra-rain": {
        "definition": (
            "This page carries one cargo-area liner listing for the Hyundai Elantra, and "
            "'Rain' in its model name comes from the supplier's listing title (Rain Mud "
            "Resistant Anti Spill Pad), so it describes what the liner is made to keep off "
            "the load floor rather than naming a separate Elantra model."),
        "qa": ("What does 'Rain' in this listing name refer to?",
               "The supplier's description of the mat, not a vehicle variant: its title "
               "calls the product a rain, mud resistant and anti-spill pad. The liner "
               "itself is a TPE cargo-area cover with a raised lip, and no model year is "
               "stated for it, so the year and body style are confirmed against the "
               "mould before an order is placed."),
    },
    "hyundai-elantra-sedan-3-5mm": {
        "definition": (
            "This page carries one cargo-area liner for the Hyundai Elantra sedan, and the "
            "'Sedan 3.5mm' in its model name records two facts about the product - the "
            "body style it is cut for and the material thickness - rather than naming an "
            "Elantra trim; no model year is stated for it."),
        "qa": ("What does the 3.5 mm in this listing's name refer to?",
               "Material thickness. The listing is cut at 3.5 mm, and the spec table on "
               "this page lists that thickness next to the body type it is moulded for, "
               "a sedan. It is the only listing here, with a one-set minimum, and the "
               "page states no model year, so the year is confirmed against the mould "
               "before ordering."),
    },
    # 2026-12-08 GEO batch (same round-robin: single-listing vehicle pages, slug
    # order, start = (341 * 3) % 296 -> 165). Every claim below is read off the
    # catalogue entry and the listing text that renders on the page itself.
    "hyundai-tucson-sonata-tucson-venue": {
        "definition": (
            "This page is a multi-model entry: the model name it carries lists three "
            "Hyundai vehicles - Tucson, Sonata and Venue, with Tucson named twice - and a "
            "single floor-liner listing sits under all of them, so fitment is confirmed "
            "per vehicle instead of being taken from the page title."),
        "qa": ("Which Hyundai models does this page cover?",
               "Tucson, Sonata and Venue; Tucson appears twice in the model name, so the "
               "combined string covers three vehicles rather than four. One set is listed "
               "under that name, and its listing text says the set composition is "
               "confirmed on the quotation. No model year, body type or drive side is "
               "recorded for the entry, so send those for the vehicle you actually drive "
               "and the mould is checked before the order is confirmed."),
    },
    "hyundai-tuscon": {
        "definition": (
            "This page is the Hyundai entry the catalogue spells 'Tuscon'; that spelling "
            "is kept exactly as stored rather than corrected, and the entry carries one "
            "4-piece TPE floor-liner set with no model year or body type recorded "
            "against it."),
        "qa": ("Why is this model spelled 'Tuscon' on the page?",
               "Because that is how the model name is stored in the catalogue, and the "
               "page repeats it; the name also drives the vehicle URL, so it is not "
               "edited here. The listing describes the product as a 4-piece set and "
               "states no model year, body type or drive side, so send the model name as "
               "it appears on your vehicle along with the year, and the mould is checked "
               "before an order is confirmed."),
    },
    "hyundai-veloster": {
        "definition": (
            "This page covers the Hyundai Veloster with one moulded 3D TPE floor-liner "
            "listing: the set is made up per vehicle, and no model year, body type or "
            "position count is recorded against it in the catalogue."),
        "qa": ("Does this page state a model year for the Veloster?",
               "No. The catalogue records no year range, body type or drive side for this "
               "entry, and its single listing is priced at $25-28/set from one set. Send "
               "the model year and body style of your car and the mould is checked "
               "against them before the order is confirmed."),
    },
    # 2026-12-09 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (342 * 3) % 296 -> 138). Every claim is read off the catalogue entry
    # and the listing text that renders on the page itself.
    "im-ls72025": {
        "definition": (
            "The IM LS72025 is a vehicle entry in this catalogue that carries one TPE "
            "floor-liner listing; no model year, body type or drive side is recorded "
            "against it, so the set size is quoted per model rather than fixed by the "
            "page."),
        "qa": ("Is this liner listed per set or per piece?",
               "Per set. The listing is priced at $13-22/set with a minimum order of 10 "
               "sets, and it states that set size is quoted per model - so how many "
               "pieces the set contains is confirmed on the quotation rather than "
               "stated on the page."),
    },
    "isuzu-dmax": {
        "definition": (
            "The Isuzu DMax is a vehicle entry in this catalogue with a single moulded "
            "3D TPE floor-liner listing and no recorded model year, body type or drive "
            "side, so fitment is checked against the mould instead of a year range "
            "printed on the page."),
        "qa": ("Can a single set be ordered as a trial?",
               "Yes. The minimum order on this listing is 1 set, so a trial can be "
               "placed at that quantity; a first-article sample can also be arranged "
               "before mass production, and the set composition is confirmed on the "
               "quotation."),
    },
    "jac-js4": {
        "definition": (
            "The JAC JS4 is a vehicle entry in this catalogue whose single TPE "
            "floor-liner listing is priced by the piece rather than by the set, with no "
            "model year, body type or drive side recorded against it."),
        "qa": ("Is this listed per piece or per set?",
               "Per piece. The listing is priced at $8-20/piece with a minimum of 10 "
               "pieces, and it states that set composition is confirmed on the "
               "quotation - so the number of pieces a full set contains is settled per "
               "order, not on the page."),
    },
    # 2026-12-10 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (343 * 3) % 296 -> 141). Facts below are read off the catalogue entry
    # and the one listing that renders on each page; nothing is inferred.
    "jac-js8": {
        "definition": (
            "The JAC JS8 entry in this catalogue is a cargo liner rather than a footwell "
            "mat: its one listing is a TPE boot liner shaped to the truck load floor, and "
            "the entry records a Truck body with no model year or drive side."),
        "qa": ("Is the JAC JS8 liner a footwell mat or a cargo liner?",
               "A cargo liner. Its one listing sits in the Trunk Mats & Cargo Liners "
               "category and is shaped for the truck load floor, priced at $18-20/set with "
               "a minimum order of 1 set - the page carries no footwell mat for this "
               "model."),
    },
    "jac-refine": {
        "definition": (
            "The JAC Refine page carries one 3D TPE floor-liner listing, built from a laser-measured three-dimensional pattern with raised "
            "side walls and a deep channel, and recorded as an MPV body with no model year "
            "or drive side."),
        "qa": ("Is the JAC Refine liner moulded or a flat mat?",
               "Moulded. The single listing on this page is built from a laser-measured "
               "three-dimensional form with raised side walls and a deep channel that holds "
               "slush, grit and spilled drinks away from the carpet, and is priced at "
               "$14-18/set with a minimum of 10 sets."),
    },
    "jac-refine-m3-m4-m5": {
        "definition": (
            "This page is a multi-model listing: one 3D TPE floor-liner set is sold under "
            "three Refine names - M3, M4 and M5 - with anti-slip backing and no model year recorded, so fitment is confirmed per "
            "variant rather than taken from the page title."),
        "qa": ("Does one set cover the Refine M3, M4 and M5 alike?",
               "The page sells one set under three model names - M3, M4 and M5 - and "
               "records the body as MPV with no model year, so the variant is confirmed "
               "before the order is placed. The listing is priced at $14-18/set with a "
               "minimum of 10 sets."),
    },
    # 2026-12-12 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (345 * 3) % 296 -> 147). Facts below are read off the catalogue entry
    # and the one listing that renders on each page; nothing is inferred.
    "jac-ytterby": {
        "definition": (
            "The JAC YTTERBY page is a floor-liner page: its one listing is a moulded "
            "3D TPE set for the YTTERBY footwells, laser-measured with raised side walls, "
            "and the catalogue records no model year, body type or drive side for the "
            "model."),
        "qa": ("Is the JAC YTTERBY liner priced per set or per piece?",
               "Per set. The one listing on this page is quoted at $15-20/set with a "
               "minimum of 10 sets, and it states that set size is quoted per model - so "
               "how many pieces make up a set is settled on the quotation rather than on "
               "the page."),
    },
    "jeep-cherokee-liberty": {
        "definition": (
            "The Jeep Cherokee Liberty page carries one 3.5 mm 3D TPE floor-liner "
            "listing with no generation code and no drive side recorded, and its tooling "
            "reference is recorded simply as Cherokee Liberty - one of three Cherokee "
            "Liberty pages on this site, each carrying a single listing."),
        "qa": ("Does this Cherokee Liberty page state a generation code or a drive side?",
               "No. The model is recorded as Cherokee Liberty with no year range, body "
               "type or drive side, and the listing states that both left- and right-hand "
               "drive versions can be tooled, so the driver's side is confirmed when the "
               "order is placed. It is priced at $18-22/set with a minimum of 1 set, "
               "against $18-23/set on the KJ KK page."),
    },
    "jeep-cherokee-liberty-kj-kk": {
        "definition": (
            "The Jeep Cherokee Liberty KJ KK page carries a separate floor-liner listing "
            "from the plain Cherokee Liberty page: it names the KJ and KK generation "
            "codes, records left-hand drive, and shares the same recorded tooling "
            "reference, Cherokee Liberty."),
        "qa": ("Is this the same liner as the other Jeep Cherokee Liberty pages?",
               "No. This is a separate listing: it names the KJ and KK codes and records "
               "LHD at $18-23/set with a minimum of 1 set, while the plain Cherokee "
               "Liberty page states no generation code or drive side at $18-22/set. A "
               "third page covers a Cherokee Liberty KK 2008-2012 cargo liner in the "
               "Trunk Mats & Cargo Liners category."),
    },
    # 2026-12-14 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (347 * 3) % 296 -> 153). Facts below are read off the catalogue entry
    # and the one listing that renders on each page; nothing is inferred.
    "jetour-traveller": {
        "definition": (
            "The Jetour Traveller page carries exactly one listing, and that listing is a "
            "cargo liner rather than a floor-liner set: a moulded TPE liner for the cargo "
            "area with a raised lip, recorded under the tooling reference Jetour "
            "Traveller, while the catalogue records no model year, body type or drive "
            "side for the model."),
        "qa": ("Does this Jetour Traveller page cover floor liners or a cargo liner?",
               "A cargo liner. The page's single listing sits in the Trunk Mats & Cargo "
               "Liners category and states cargo-area coverage with a raised lip, at "
               "$16-18/set with a minimum of 1 set. This model has no floor-liner listing "
               "in the catalogue, so floor coverage for a Traveller is quoted separately "
               "and the exact year is confirmed against the mould before the order."),
    },
    "jetour-traveller-t2": {
        "definition": (
            "The Jetour Traveller T2 page carries one cargo-liner listing - a "
            "laser-measured 3D TPE liner with a raised lip, sold under the tooling "
            "reference W Jetour - and the catalogue records no model year, body type or "
            "drive side for the model."),
        "qa": ("Is the Traveller T2 the same vehicle page as the T2 Traveller?",
               "No. They are two separate catalogue entries with one listing each. This "
               "page is recorded as Traveller T2, its listing carries the tooling "
               "reference W Jetour at $16-18/set with a minimum of 10 sets, and it states "
               "that both left- and right-hand drive versions can be tooled. The T2 "
               "Traveller entry records body type Suv and a tooling reference that reads "
               "TPE Car Mats, at $16-18/set with a minimum of 1 set. Send the exact model "
               "and year and the mould is checked before the order is confirmed."),
    },
    "jetour-x90": {
        "definition": (
            "The Jetour X90 page carries one floor-liner listing: a 3D TPE set with full "
            "coverage and high side walls, quoted per piece rather than per set, on a "
            "tooling reference recorded as Jetour X90 PLUS while the model itself is "
            "recorded as X90 with no year range."),
        "qa": ("Is the Jetour X90 liner priced per piece or per set?",
               "Per piece. The one listing on this page is quoted at $12-20/piece with a "
               "minimum of 10 pieces, unlike the two Jetour Traveller pages, which are "
               "quoted per set. That listing also states that both left- and right-hand "
               "drive versions can be tooled, while the catalogue records no drive side "
               "for this entry, so the driver's side is confirmed when the order is "
               "placed."),
    },

    # 2026-12-18 GEO batch: ordinal 351, single-listing pages sorted by slug,
    # start = (351 * 3) % 296 = 165. Facts are read from each page's listing.
    "kia-sonet": {
        "definition": (
            "The Kia Sonet page carries one 3D TPE floor-liner listing in the 3D TPE "
            "Floor Liners category: it is quoted at $13-20/set with a one-set minimum, "
            "and the listing says both left- and right-hand drive versions can be tooled."),
        "qa": ("Does the Kia Sonet page state a model year?",
               "No. The catalogue says to confirm the model year, and the page records no "
               "year range, body type or drive side for the Kia Sonet. Its single listing "
               "is $13-20/set with a minimum order of 1 set, so send the exact year and "
               "drive side for mould confirmation before ordering."),
    },
    "kia-soul": {
        "definition": (
            "The Kia Soul page carries one 3D TPE floor-liner listing in the 3D TPE Floor "
            "Liners category: it is a 4-piece set priced at $22-30/set with a one-set "
            "minimum, and the page records LHD in its fitment fields."),
        "qa": ("How many pieces are in the Kia Soul set?",
               "Four pieces. The listing states a 4-piece set and the page records LHD in "
               "the Drive side field. It does not state a model year, so confirm the year "
               "before the mould is approved."),
    },
    "kia-sportage-2017-2022": {
        "definition": (
            "The Kia Sportage 2017-2022 page carries one TPE cargo liner listing in the "
            "Trunk Mats & Cargo Liners category: it is quoted at $21-23/set with a "
            "one-set minimum and its coverage row reads cargo-area coverage, raised lip."),
        "qa": ("Does this page cover the footwells or the cargo area?",
               "The cargo area. The single listing is a trunk mat / cargo liner with the "
               "coverage row 'Cargo-area coverage, raised lip'; no footwell liner is listed "
               "on this page. The catalogue records 2017-2022 for the entry, matching the "
               "page's year field."),
    },
    # 2026-12-24 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (357 * 3) % 296 = 183). Facts below come from each page's one
    # catalogue listing and the fields rendered on that page.
    "mazda-cx3-cx5-cx30": {
        "definition": (
            "The Mazda CX3 / CX5 / CX30 page carries one TPE cargo-liner listing: a "
            "laser-measured, moulded tray with raised edges for the cargo area, quoted at "
            "$15-25/set with a one-set minimum."),
        "qa": ("Which Mazda models does this cargo liner listing name?",
               "Mazda CX3, CX5 and CX30. The catalogue stores those three model names under "
               "one cargo-liner listing, and its fitment field says to confirm the model year "
               "when ordering; no year range is recorded on this page."),
    },
    "mercedes-benz-c-class-lwb-2014-2021": {
        "definition": (
            "The Mercedes-Benz C Class LWB 2014-2021 page carries one TPE floor-liner "
            "listing for the 2014-2021 year range, moulded for the vehicle and quoted at "
            "$12-20/piece with a 10-piece minimum."),
        "qa": ("Is the Mercedes-Benz C Class LWB listing priced per piece or per set?",
               "Per piece. The single listing reads $12-20/piece with a minimum order of 10 "
               "pieces, and its fitment field records the Mercedes-Benz C Class LWB 2014-2021 "
               "year range. The tooling / model number field reads Mercedes-Benz GLA 2021+-S18."),
    },
    "mercedes-benz-c260l": {
        "definition": (
            "The Mercedes-Benz C260L page carries one custom-fit TPE floor-liner listing "
            "for a sedan with LHD recorded in the fitment fields, quoted at $16-20/set "
            "with a one-set minimum."),
        "qa": ("Does the Mercedes-Benz C260L page state a drive side and body type?",
               "Yes. The page records LHD as the drive side and Sedan as the body type. It "
               "does not record a model year for this entry, so confirm the year when ordering "
               "and the mould is checked against it."),
    },
    # 2026-12-26 GEO batch (round-robin: single-listing vehicle pages, slug order,
    # start = (359 * 3) % 296 = 189). Facts below come from each page's one
    # catalogue listing and the fields rendered on that page.
    "mercedes-benz-e-class-w214-2024-2026": {
        "definition": (
            "The Mercedes-Benz E Class W214 2024-2026 page carries one TPE cargo-liner "
            "listing in the Trunk Mats & Cargo Liners category, quoted at $14-18/piece "
            "with a 10-piece minimum and a 2024-2026 fitment field."),
        "qa": ("What coverage does the Mercedes-Benz E Class W214 2024-2026 listing state?",
               "Cargo-area coverage with a raised lip. The page records LHD and the "
               "2024-2026 fitment range; it does not list footwell coverage for this "
               "single cargo-liner listing."),
    },
    "mercedes-benz-e-w214-standard-wheelbase": {
        "definition": (
            "The Mercedes-Benz E W214 Standard Wheelbase page carries one TPE cargo-liner "
            "listing in the Trunk Mats & Cargo Liners category, quoted at $14-20/set "
            "with a 10-set minimum; the page asks buyers to confirm the model year."),
        "qa": ("Does the Mercedes-Benz E W214 Standard Wheelbase page state a model year?",
               "No. The page records no year range and its fitment row says to confirm the "
               "model year with the factory. The single listing records LHD and cargo-area "
               "coverage with a raised lip."),
    },
    "mercedes-benz-e300-fit": {
        "definition": (
            "The Mercedes-Benz E300 Fit page carries one TPE floor-liner listing in the "
            "3D TPE Floor Liners category, supplied as a 3-piece set at $20-25/set with "
            "a 10-set minimum; the page asks buyers to confirm the model year."),
        "qa": ("How many pieces does the Mercedes-Benz E300 Fit listing state?",
               "Three pieces. The listing is shown as a 3-piece set, with 3D full coverage "
               "and high side walls in the specifications; the page does not record a model "
               "year, so confirm the year before mould approval."),
    },
    # 2026-12-28 GEO batch (round-robin: single-listing vehicle pages, slug
    # order, start = (361 * 3) % 296 = 195). Facts below come from each
    # page's one catalogue listing and the fields rendered on that page.
    "e300l-2024-2026": {
        "definition": (
            "The Mercedes-Benz E300L 2024-2026 page carries one TPE floor-liner "
            "listing in the 3D TPE Floor Liners category, supplied for a sedan at "
            "$20-23/set with a one-set minimum and a 2024-2026 fitment field."),
        "qa": ("What vehicle details does the Mercedes-Benz E300L 2024-2026 listing state?",
               "The listing states Mercedes-Benz E300L 2024-2026, Sedan, and a "
               "2024-2026 fitment range. It is priced at $20-23/set with a minimum "
               "order of 1 set."),
    },
    "e300l-sport": {
        "definition": (
            "The Mercedes-Benz E300L Sport 2024 page carries one TPE floor-liner "
            "listing in the 3D TPE Floor Liners category, quoted at $12-20/piece "
            "with a 10-piece minimum and a 2024 fitment field."),
        "qa": ("Is the Mercedes-Benz E300L Sport listing priced per piece or per set?",
               "Per piece. The single listing reads $12-20/piece with a minimum order "
               "of 10 pieces, and its fitment field records Mercedes-Benz E300L Sport "
               "2024."),
    },
    "glc": {
        "definition": (
            "The Mercedes-Benz GLC page carries one TPE floor-liner listing in the "
            "3D TPE Floor Liners category, quoted at $12-20/piece with a 10-piece "
            "minimum; the page asks buyers to confirm the model year."),
        "qa": ("Does the Mercedes-Benz GLC page state a model year?",
               "No. The catalogue gives no year range for this entry. The single "
               "listing reads $12-20/piece with a minimum order of 10 pieces, and "
               "the fitment row says to confirm the model year with the factory."),
    },
    # 2026-12-30 GEO batch (round-robin: single-listing vehicle pages, slug
    # order, start = (363 * 3) % 296 = 201). Facts below come from each
    # page's one catalogue listing and the fields rendered on that page.
    "mg-hs-lightweight": {
        "definition": (
            "MG HS Lightweight cargo liners are custom-fit TPE trunk mats moulded "
            "to fit the MG HS Lightweight, with cargo-area coverage and a raised "
            "lip, in a TPE compound that stays flexible in the cold."),
        "qa": ("Is the MG HS Lightweight listing a floor mat set or a cargo liner?",
               "A cargo liner. The single listing is a TPE Cargo Liner for the MG HS "
               "Lightweight, its coverage row reads Cargo-area coverage, raised lip, "
               "and it is quoted at $8-20/set with a minimum order of 10 sets. The "
               "page carries no footwell floor-liner listing for this model."),
    },
    "mg-hs-liquid": {
        "definition": (
            "MG HS Liquid cargo liners are custom-fit moulded TPE trunk mats for "
            "the MG HS Liquid, with cargo-area coverage and a raised lip, in an "
            "odourless, halogen-free TPE compound."),
        "qa": ("Why does the MG HS Liquid listing read \"MG HS Dust Proof Liquid\"?",
               "The catalogue records the model as MG HS Liquid, which is the name "
               "on the page and in the fitment row. The listing's own description "
               "and first bullet call the vehicle MG HS Dust Proof Liquid, so send "
               "the exact model and year and the mould is checked against that "
               "before the order is confirmed."),
    },
    "mg-hs-rain": {
        "definition": (
            "MG HS Rain cargo liners are custom-fit TPE trunk mats for the MG HS "
            "Rain, with cargo-area coverage and a raised lip, in a TPE compound "
            "that keeps its shape in freezing temperatures."),
        "qa": ("Does the MG HS Rain page state a model year?",
               "No. The catalogue gives no year range for this entry and the "
               "fitment row reads MG HS Rain - confirm year with us. The single "
               "listing is a TPE cargo liner quoted at $8-20/set with a minimum "
               "order of 10 sets; send the model year and body type and the mould "
               "is checked before the order is confirmed."),
    },

  }


def vehicle_geo(v):
    """Resolve GEO copy for both legacy make-prefixed and model-only slugs."""
    slug = v.get("slug", "")
    make = re.sub(r"[^a-z0-9]+", "-", v.get("make", "").lower()).strip("-")
    keys = [slug]
    prefix = make + "-"
    if slug.startswith(prefix):
        keys.append(slug[len(prefix):])
    else:
        keys.append(prefix + slug)
    for key in keys:
        if key in VEHICLE_GEO:
            return VEHICLE_GEO[key]
    return None


def geo_lead(v, prods):
    """Definition sentence + counted numbers, or "" for pages not in VEHICLE_GEO."""
    g = vehicle_geo(v)
    if not g:
        return ""
    if not prods:
        return g["definition"]
    cats = sorted({category_name(p["cat"]) for p in prods})
    where = f'the {cats[0]} category' if len(cats) == 1 else "the categories shown below"
    if len(prods) == 1:
        p = prods[0]
        tail = (f'It is the only listing for this model, in {where}, at {p["price"]} '
                f'with a minimum order of {p["moq"].replace("MOQ ", "")}.')
    else:
        tail = f'The page carries {len(prods)} listings in {where}.'
    return f'{g["definition"]} {tail}'


def vehicle_page(v):
    canonical = URL.rstrip("/") + vurl(v)
    prods = products_for_vehicle(v)
    geo = vehicle_geo(v)
    faq_items = vehicle_faq(v)
    geo_html = ""
    if geo:
        gq, ga = geo["qa"]
        faq_items = faq_items + [(gq, ga)]
        geo_html = (f'<section style="background:var(--bg2)"><div class="wrap">'
                    f'<h2>{gq}</h2>'
                    f'<p style="color:var(--t2);margin-top:10px">{ga}</p></div></section>\n')
    title = f'3D TPE Floor Liners for {vfull(v)} - Factory Direct | {BRAND}'
    desc = (f'Custom-fit 3D TPE floor liners, mats and cargo liners for {vfull(v)}. '
            f'Odourless TPE, OEM branding, FOB pricing, low MOQ.')[:158]
    trail = [("Home", "/"), ("Shop by Vehicle", "/shop-by-vehicle/"),
             (v["make"], "/shop-by-vehicle/"), (vname(v), vurl(v))]
    meta = [("Make", v["make"]), ("Model", v["model"]),
            ("Years", v["years"] or "tell us your year - we confirm the mould")]
    if v.get("body"):
        meta.append(("Body", v["body"]))
    if v.get("hand"):
        meta.append(("Drive side", v["hand"]))
    if v.get("positions"):
        meta.append(("Positions available", ", ".join(v["positions"])))
    meta_html = "".join(f'<div><span>{k}</span><b>{val}</b></div>' for k, val in meta)

    if prods:
        grid = f'<div class="grid">{"".join(product_card(p) for p in prods)}</div>'
    else:
        grid = ('<div class="empty"><b>Send us your model and year.</b> '
                'We confirm whether the tooling exists for that exact combination, then quote FOB price, '
                'MOQ and sample lead time directly.</div>')

    sibs = [x for x in VEHICLES if x["make"] == v["make"] and x["slug"] != v["slug"]]
    sib_html = ""
    if sibs:
        sib_html = (f'<section style="background:var(--bg2)"><div class="wrap">'
                    f'<div class="sec-head"><div><span class="tag">Same Brand</span><h2>Other {v["make"]} Models</h2></div>'
                    f'<a href="/shop-by-vehicle/">All vehicles &rarr;</a></div>'
                    f'<div class="vgrid">{"".join(vehicle_card(x) for x in sorted(sibs, key=lambda z: z["model"]))}</div>'
                    f'</div></section>')
    note = f'<p style="color:var(--t2);font-size:.9rem;margin-top:14px">{v["note"]}</p>' if v.get("note") else ""
    # Honesty guard: a year range that came from the model's own generation is
    # a reference, not a mould list, so the page says so instead of presenting
    # it as a fitment guarantee.
    ysrc = ""
    if v.get("years_source") == "model_generation":
        ysrc = ('<p style="color:var(--t3);font-size:.8rem;margin-top:10px">Year range shown is the '
                'model generation, for reference only. Fitment changes between generations - send us '
                'your exact year and we confirm against our tooling before you order.</p>')
    vimg = og_image(v.get("img") or "")
    hero = ""
    if vimg:
        hero = (f'<div class="vhero"><img src="{vimg}" alt="{vname(v)} TPE floor liners" '
                f'width="1200" height="600" loading="lazy" decoding="async"></div>')

    ld = ld_script(ld_collection(f'{v["make"]} {v["model"]} TPE floor liners', desc, canonical)) + \
         ld_script(ld_crumbs([("Home", "/"), ("Shop by Vehicle", "/shop-by-vehicle/"),
                              (v["make"], "/shop-by-vehicle/"), (vname(v), vurl(v))])) + \
         ld_script(ld_faq(faq_items))
    lead_p = geo_lead(v, prods) or (
        f'Custom-moulded to the {vname(v)} floor pan - not a universal trim-to-fit mat.')
    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Shop by Vehicle", "/shop-by-vehicle/"), (v["make"], "/shop-by-vehicle/"), (vname(v), "")])}
<section><div class="wrap">
<div class="sec-head"><div><span class="tag">Vehicle Fitment</span>
<h1>3D TPE Floor Liners for {vfull(v)}</h1>
<p style="color:var(--t3);margin-top:8px">{lead_p}</p></div>
<a href="javascript:void(0)" data-em="yale|zzcbtech.com">Get quote &rarr;</a></div>
{hero}
<div class="fit">{meta_html}</div>
{ysrc}
{note}
</div></section>
{geo_html}<section><div class="wrap">
<div class="sec-head"><div><span class="tag">Available Products</span><h2>{vname(v)} Mats &amp; Liners</h2></div></div>
{grid}
<p style="color:var(--t2);font-size:.9rem;margin-top:20px">Not the right year? Fitment changes between generations - <a href="/shop-by-vehicle/" style="color:var(--accent)">pick another year</a> or <a href="javascript:void(0)" data-em="yale|zzcbtech.com" style="color:var(--accent)">tell us your year</a>.</p>
</div></section>
{faq_block(faq_items)}
{sib_html}
<section id="contact" class="cta"><div class="wrap">
<h2>{vname(v)} Floor Liners - Wholesale</h2>
<p>Samples before bulk, OEM branding, container consolidation. Send your quantity and market.</p>
<a href="javascript:void(0)" onclick="openQuote(this)" data-product="{vname(v)}" class="btn btn-p">Get Wholesale Quote</a>
<a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp +{WA}</a>
</div></section>
{footer()}"""
    og = vimg or (og_image(prods[0]["img"]) if prods else "")
    return shell(title, desc, canonical, og, body, ld)


def vehicle_index():
    canonical = URL + "shop-by-vehicle/"
    title = f'Shop TPE Floor Liners by Vehicle - Full Fitment Index | {BRAND}'
    desc = "Browse custom-fit TPE floor liners by make and model. Every listing states the exact year range, body type and drive side it fits."
    makes = {}
    for v in VEHICLES:
        makes.setdefault(v["make"], []).append(v)
    if makes:
        blocks = ""
        for make in sorted(makes):
            items = sorted(makes[make], key=lambda x: x["model"])
            blocks += (f'<div style="margin-bottom:34px"><div class="sec-head" style="margin-bottom:14px">'
                       f'<div><span class="tag">{make}</span><h2>{make} TPE Floor Liners</h2></div>'
                       f'<span style="color:var(--t3);font-size:.85rem">{len(items)} models</span></div>'
                       f'<div class="vgrid">{"".join(vehicle_card(x) for x in items)}</div></div>')
    else:
        blocks = ('<div class="empty"><b>The fitment index is being compiled from our mould list.</b> '
                  'We mould for a defined list of vehicles and publish each one with its exact year range and '
                  'drive side. Send us the make, model and year you need - we check the tooling list the same day.</div>')
    ld = ld_script(ld_collection("Shop by Vehicle", desc, canonical)) + \
         ld_script(ld_crumbs([("Home", "/"), ("Shop by Vehicle", "/shop-by-vehicle/")]))
    n_models = len(VEHICLES)
    n_makes = len(makes)
    n_years = sum(1 for v in VEHICLES if v.get("years"))
    coverage = (
        f'<div class="guide"><h2>How many vehicle models does this index cover?</h2>'
        f'<p>The index lists {n_models} models across {n_makes} makes. Coverage is counted '
        f'by model, not by every model year: {n_years} of the {n_models} entries carry an '
        f'explicit year range, and where that range is the model generation rather than a '
        f'measured mould list the vehicle page marks it as reference only. Fitment changes '
        f'between generations, so we check your exact year against the tooling before quoting.</p></div>'
        if VEHICLES else "")
    body = f"""<body>
 {nav()}
 {breadcrumb([("Home", "/"), ("Shop by Vehicle", "")])}
 <section><div class="wrap">
 <div class="sec-head"><div><span class="tag">Fitment Index</span><h1>Shop by Vehicle</h1>
 <p style="color:var(--t3);margin-top:8px">Every vehicle below has confirmed tooling. Pick your model to see the liners, mats and cargo liners available for it.</p></div></div>
 {coverage}
 {blocks}
</div></section>
<section id="contact" class="cta"><div class="wrap">
<h2>Don't See Your Car?</h2>
<p>Send the make, model and year. We check the tooling list and reply with FOB pricing, MOQ and sample lead time - or tell you straight away if it is not something we can make.</p>
<a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-p">Request Your Vehicle</a>
<a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp +{WA}</a>
</div></section>
{footer()}"""
    return shell(title, desc, canonical, "", body, ld)


def blog_index():
    canonical = URL + "blog/"
    title = f'TPE Car Mat Guides &amp; Buying Advice | {BRAND}'
    desc = "Guides for importers and distributors: TPE versus PVC and rubber, how to spec floor liners, and what to check in a custom mat OEM project."
    cards = "".join(
        f'<a href="/blog/{a["slug"]}/" class="feat"><h4>{a["title"]}</h4><p>{a["desc"]}</p>'
        f'<span style="color:var(--accent);font-size:.85rem;display:block;margin-top:10px">Read &rarr;</span></a>'
        for a in ARTICLES)
    ld = ld_script(ld_collection("Blog", desc, canonical))
    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Blog", "")])}
<section><div class="wrap">
<div class="sec-head"><div><span class="tag">Guides</span><h1>TPE Car Mat Guides</h1></div></div>
<div class="feats">{cards}</div>
</div></section>
{footer()}"""
    return shell(title, desc, canonical, "", body, ld)


def article_page(a):
    canonical = f'{URL}blog/{a["slug"]}/'
    title = f'{a["title"]} | {BRAND}'
    desc = a["desc"]
    ld = ld_script(json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": a["title"], "description": a["desc"], "datePublished": a.get("date", ""),
        "author": {"@type": "Organization", "name": BRAND},
        "publisher": {"@type": "Organization", "name": BRAND}, "mainEntityOfPage": canonical
    }, ensure_ascii=False)) + ld_script(ld_crumbs([("Home", "/"), ("Blog", "/blog/"), (a["title"], canonical)]))
    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Blog", "/blog/"), (a["title"], "")])}
<article class="wrap post" style="padding-bottom:50px">
<span class="tag">{a.get("kind", "Guide")}</span>
<h1>{a["title"]}</h1>
<p style="color:var(--t3);font-size:.85rem;margin-bottom:22px">{a.get("date", "")}</p>
{a["body"]}
</article>
<section id="contact" class="cta"><div class="wrap">
<h2>Need a Quote for TPE Mats?</h2>
<p>Send your vehicle list, quantity and target market.</p>
<a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-p">Get Wholesale Quote</a>
</div></section>
{footer()}"""
    return shell(title, desc, canonical, a.get("img", ""), body, ld)


def site_map():
    """Crawlable HTML index of everything - helps discovery and spreads
    internal link equity to the deep vehicle and product pages."""
    canonical = URL + "site-map/"
    title = f'Site Map - All TPE Floor Liners, Vehicle Pages and Guides | {BRAND}'
    desc = (f'Every page on {DOMAIN}: TPE floor liner categories, the full '
            f'vehicle fitment index and our importer guides.')[:158]
    cats = "".join(f'<a href="/{c["id"]}/">{c["name"]}</a>' for c in CATEGORIES)

    by_make = {}
    for v in VEHICLES:
        by_make.setdefault(v["make"], []).append(v)
    veh_html = "".join(
        f'<div class="sm-col"><h3>{make} ({len(vs)})</h3>' +
        "".join(f'<a href="{vurl(x)}">{vname(x)}</a>' for x in sorted(vs, key=lambda z: z["model"])) +
        "</div>" for make, vs in sorted(by_make.items()))

    by_cat = {}
    for p in PRODUCTS:
        by_cat.setdefault(p["cat"], []).append(p)
    prod_html = ""
    for c in CATEGORIES:
        items = by_cat.get(c["id"], [])
        if not items:
            continue
        prod_html += (f'<div class="sm-col"><h3>{c["name"]} ({len(items)})</h3>' +
                      "".join(f'<a href="/products/{p["slug"]}/">{p["name"]}</a>'
                              for p in sorted(items, key=lambda z: z["name"])) + "</div>")

    blog_html = ""
    if ARTICLES:
        blog_html = ('<div class="sm-col"><h3>Guides</h3>' +
                     "".join(f'<a href="/blog/{a["slug"]}/">{a["title"]}</a>' for a in ARTICLES) + "</div>")

    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Site Map", "")])}
<section><div class="wrap">
<div class="sec-head"><div><span class="tag">Index</span><h1>Site Map</h1>
<p style="color:var(--t3);margin-top:8px">{len(CATEGORIES)} categories &middot; {len(VEHICLES)} vehicle pages &middot; {len(PRODUCTS)} products{(' &middot; ' + str(len(ARTICLES)) + ' guides') if ARTICLES else ''}</p></div></div>
<div class="sm-col"><h3>Categories</h3>{cats}</div>
{veh_html}
{prod_html}
{blog_html}
<div class="sm-col"><h3>Site</h3><a href="/">Home</a><a href="/blog/">Blog</a><a href="/#finder">Fitment finder</a></div>
</div></section>
{footer()}"""
    ld = ld_script(ld_crumbs([("Home", "/"), ("Site Map", canonical)]))
    return shell(title, desc, canonical, "", body, ld)


def not_found():
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<title>404 - Page Not Found | {BRAND}</title>
<meta name="description" content="This page could not be found. Browse TPE floor liners by vehicle from the factory, or send us your make, model and year for a quotation.">
<meta name="robots" content="noindex"><link rel="canonical" href="{URL}404.html">
<style>body{{background:#FFFFFF;color:#4C5157;font-family:Inter,system-ui,sans-serif;text-align:center;padding:96px 20px}}
a{{color:#8A6636}}h1{{font-family:Inter;font-weight:500;font-size:3rem;color:#16181A;letter-spacing:normal}}</style></head><body>
<h1>404</h1><p>Page not found.</p>
<p><a href="/">Back to {BRAND}</a> &middot; <a href="/shop-by-vehicle/">Shop by vehicle</a></p></body></html>"""


# ---------------------------------------------------------------------------
# vehicles.json + build
# ---------------------------------------------------------------------------

def vehicles_payload():
    """Compact payload for the home-page finder (one request, no backend)."""
    out = []
    for v in VEHICLES:
        prods = []
        for p in products_for_vehicle(v):
            d = p["desc"][:100] + ("..." if len(p["desc"]) > 100 else "")
            base = p["img"][:-4] if p["img"].lower().endswith(".jpg") else p["img"]
            card_webp = base + "-card.webp"
            prods.append({
                "slug": p["slug"], "name": p["name"], "price": p["price"], "moq": p["moq"],
                "img": p["img"], "badge": p.get("badge", ""), "desc": d,
                "imgc": base + "-card.jpg" if base != p["img"] else p["img"],
                "imgw": card_webp if img_exists(card_webp) else "",
                "url": f'/products/{p["slug"]}/',
            })
        out.append({
            "slug": v["slug"], "make": v["make"], "model": v["model"], "years": v["years"],
            "body": v.get("body", ""), "hand": v.get("hand", ""),
            "url": vurl(v), "products": prods,
        })
    return out


def write_file(rel, text):
    path = os.path.join(BASE, rel.replace("/", os.sep))
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return rel


def sitemap_xml():
    today = datetime.now().strftime("%Y-%m-%d")
    rows = [(URL, "1.0", "daily"), (URL + "shop-by-vehicle/", "0.9", "weekly"),
            (URL + "get-quote/", "0.8", "weekly"),
            (URL + "site-map/", "0.4", "monthly"),
            (URL + "privacy/", "0.3", "yearly")]
    for c in CATEGORIES:
        rows.append((f'{URL}{c["id"]}/', "0.9", "daily"))
    for v in VEHICLES:                       # vehicle pages rank above product pages
        rows.append((URL.rstrip("/") + vurl(v), "0.9", "weekly"))
    for p in PRODUCTS:
        rows.append((f'{URL}products/{p["slug"]}/', "0.8", "weekly"))
    if ARTICLES:
        rows.append((URL + "blog/", "0.7", "weekly"))
    for a in ARTICLES:
        rows.append((f'{URL}blog/{a["slug"]}/', "0.7", "weekly"))
    body = "".join(
        f"<url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{pr}</priority>"
        f"<changefreq>{cf}</changefreq></url>" for u, pr, cf in rows)
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>\n")


def images_note():
    return (
        f"Images for {DOMAIN}\n"
        "====================\n\n"
        "Required naming (referenced by products_data.py):\n"
        "  images/<product-slug>.jpg          product main image, 816x816 recommended\n"
        "  images/vehicles/<make>-<model>.jpg vehicle page image, 1200x800 recommended\n\n"
        "Rules for this site:\n"
        "  * factory-owned or own-product photos only - never competitor or branded images\n"
        "  * no third-party brand marks, no OEM logos, no model codes from other companies\n"
        "  * no watermarks, no supplier company names\n"
        "  * one product = one image, JPG, under 200 KB, square or 4:3\n"
    )


def llms_txt():
    """llms.txt - a compact markdown map for LLM crawlers, served from the root.

    Every count is computed from the catalogue at build time, so the file cannot
    drift from the pages it describes. Nothing in here is hand-written prose
    about the company: it restates what the category, vehicle and guide pages
    already publish.
    """
    n_makes = len({v["make"] for v in VEHICLES})
    n_cards = sum(len(v["products"]) for v in VEHICLES)
    n_tool = sum(1 for p in PRODUCTS
                 if any(k == "Tooling / model no." for k, _ in p["specs"]))
    n_year = sum(1 for v in VEHICLES if v.get("years"))
    n_body = sum(1 for v in VEHICLES if v.get("body"))
    n_hand = sum(1 for v in VEHICLES if v.get("hand"))
    L = [f"# {BRAND}", "", f"> {SITE['tagline']}", "",
         (f"Custom-fit TPE car mats: 3D moulded floor liners, cargo liners and all-weather mats for "
          f"{len(VEHICLES)} vehicle models across {n_makes} makes, sold FOB China to importers, "
          f"distributors and accessory wholesalers. {len(PRODUCTS)} product pages state price, MOQ, "
          f"material and coverage, and {n_tool} of them also print the tooling reference the part is "
           f"moulded from. Every vehicle page names the make and model; {n_year} of the "
           f"{len(VEHICLES)} state a model year, {n_body} a body type and {n_hand} a drive side, and "
           f"the rest ask for your year so the mould can be confirmed before quoting."),
         "", "## Categories", ""]
    for c in CATEGORIES:
        n = sum(1 for p in PRODUCTS if p["cat"] == c["id"])
        L.append(f"- [{c['name']}]({URL}{c['id']}/): {n} listings. {c['blurb']}")
    L += ["", "## Fitment index", "",
          (f"- [Shop by vehicle]({URL}shop-by-vehicle/): {len(VEHICLES)} vehicle models across "
           f"{n_makes} makes, {n_cards} linked product cards. Each page gathers everything that fits "
           f"one model, plus the year band and drive side it was tooled for."),
          (f"- [Fitment finder]({URL}#finder): pick year, make and model to jump to the pages that fit it.")]
    if ARTICLES:
        L += ["", "## Guides", ""]
        for a in ARTICLES:
            L.append(f"- [{a['title']}]({URL}blog/{a['slug']}/): {a['desc']}")
    L += ["", "## Reference", "",
          f"- [Site map]({URL}site-map/): every category, product and vehicle page on one page.",
          f"- [Blog]({URL}blog/): all guides in one place.",
          "", "## Notes", "",
          "- Prices are quoted FOB China in USD, per piece or per set; MOQ is stated on every product page.",
          "- Vehicle pages are built from vehicle-specific moulds, not from a universal trim-to-fit pattern.",
          "- TPE is used without a plasticiser, so the mats are odourless, halogen-free and 100 percent recyclable.",
          "- Year bands are the band the part was tooled for; fitment changes between generations, so an exact year is confirmed against the tooling before quoting."]
    return "\n".join(L) + "\n"


def quote_page_html():
    title = f"Request a Wholesale Quote | {BRAND}"
    desc = ("Send your vehicle list, target quantity and market for factory-direct TPE mat pricing, tooling confirmation and sample lead time.")[:158]
    canonical = URL + "get-quote/"
    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Request a quote", "")])}
<section><div class="wrap" style="max-width:860px">
<div class="sec-head"><div><span class="tag">Wholesale enquiry</span><h1>Request a Wholesale Quote</h1>
<p style="color:var(--t2);max-width:680px">Send your vehicle list, target quantity and target market. We reply with tooling status, FOB pricing and sample lead time.</p></div></div>
<div class="feats" style="margin-top:24px">
<div class="feat"><h4>Vehicle fitment</h4><p>Tell us the make, model, year, body type and drive side.</p></div>
<div class="feat"><h4>Commercial details</h4><p>Add quantity, destination market, packaging or OEM branding requirements.</p></div>
<div class="feat"><h4>Samples before bulk</h4><p>We can confirm the mould and arrange a first-article sample before mass production.</p></div>
</div>
<p style="margin-top:28px"><a href="javascript:void(0)" onclick="openQuote(this)" class="btn btn-p">Open quote form</a> <a href="https://wa.me/{WA}" class="btn btn-wa" target="_blank" rel="noopener">WhatsApp +{WA}</a></p>
<p style="color:var(--t3);margin-top:18px">You can also email us directly or send your vehicle list on WhatsApp. No payment is taken on this website.</p>
</div></section>
{footer()}"""
    return shell(title, desc, canonical, og_image("/images/og-default.jpg"), body)


def privacy_html():
    """Privacy and cookie notice. Written against what this site actually loads:
    GA4, Microsoft Clarity, the Web3Forms-backed quote form and WhatsApp click-to-chat."""
    updated = datetime.now().strftime("%d %B %Y")
    canonical = URL + "privacy/"
    title = f"Privacy & Cookie Notice | {BRAND}"
    desc = ("How TPE Mats Factory collects, uses and stores enquiry data, and which "
            "analytics and cookie tools this site loads.")[:158]
    body = f"""<body>
{nav()}
{breadcrumb([("Home", "/"), ("Privacy", "")])}
<section><div class="wrap" style="max-width:860px">
<div class="sec-head"><div><span class="tag">Legal</span><h1>Privacy &amp; Cookie Notice</h1>
<p style="color:var(--t3);margin-top:8px">Last updated: {updated}</p></div></div>

<h2 style="font-size:1.2rem;margin:28px 0 10px">1. Who we are</h2>
<p style="color:var(--t2)">{BRAND} ({DOMAIN}) manufactures and exports TPE floor liners, all-weather mats and cargo liners for importers, distributors and private-label brands. For any question about this notice or about data we hold, write to <a href="mailto:{SITE['email']}" style="color:var(--accent)">{SITE['email']}</a>.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">2. What we collect</h2>
<p style="color:var(--t2)">(a) What you submit through the quote form: name, email, country, the vehicle or product you are asking about and your message. (b) What you send us over email or WhatsApp. (c) Technical data recorded automatically when a page loads: approximate location derived from IP address, device and browser type, referring source, pages viewed and on-page interaction such as clicks and scroll depth.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">3. Cookies and analytics</h2>
<p style="color:var(--t2)">This site runs no advertising, affiliate or retargeting cookies. It loads two analytics tools: Google Analytics 4, which reports aggregate traffic and acquisition, and Microsoft Clarity, which records anonymised session replay and heatmaps so fitment and layout problems can be found and fixed. Both set first-party cookies and are provided by their vendors under their own privacy terms. You can block or delete these cookies in your browser settings without losing access to any part of the site; Google also publishes an opt-out browser add-on for Analytics.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">4. Who processes data for us</h2>
<p style="color:var(--t2)">Quote form submissions are relayed by Web3Forms so the enquiry reaches our inbox, and WhatsApp messages are handled by Meta. Those providers process the data on our instructions in order to deliver and answer your enquiry. We do not sell, rent or trade contact data, and we do not pass enquiries to other factories or traders.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">5. How we use it</h2>
<p style="color:var(--t2)">To answer enquiries and issue quotations, to confirm vehicle fitment, to prepare and fulfil orders, to keep the commercial and shipping records an export business is required to keep, and to understand which pages help buyers so they can be improved. We do not use your data for automated decision-making or profiling.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">6. How long we keep it</h2>
<p style="color:var(--t2)">Enquiry records are kept while a commercial relationship is active and for as long as record-keeping obligations require. Analytics data is retained for the default retention period of each analytics tool. You can ask us to delete an enquiry record at any time and we will remove it, unless it belongs to a completed transaction we are required to document.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">7. Your rights</h2>
<p style="color:var(--t2)">Write to <a href="mailto:{SITE['email']}" style="color:var(--accent)">{SITE['email']}</a> to request a copy of the data we hold about you, to have it corrected, or to have it deleted. We reply within 30 days.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">8. Payments</h2>
<p style="color:var(--t2)">No payment is taken on this website. Orders are settled by bank transfer against a proforma invoice, so card details are never collected here.</p>

<h2 style="font-size:1.2rem;margin:28px 0 10px">9. Changes</h2>
<p style="color:var(--t2)">If what the site loads or how enquiries are handled changes, this notice is updated and the date at the top changes with it.</p>
</div></section>
{footer()}"""
    return shell(title, desc, canonical, "", body)


def main():
    made = []
    check_unique_vehicle_urls()
    # Always create the directories GitHub Pages serves from, even when the
    # catalogue is still empty, so the repo layout is complete from day one.
    for d in ("products", "images", "shop-by-vehicle", "blog"):
        os.makedirs(os.path.join(BASE, d), exist_ok=True)
    made.append(write_file("index.html", index_html()))
    for c in CATEGORIES:
        made.append(write_file(f'{c["id"]}/index.html', category_html(c["id"])))
    for p in PRODUCTS:
        made.append(write_file(f'products/{p["slug"]}/index.html', product_page(p)))
    for v in VEHICLES:
        made.append(write_file(vurl(v).strip("/") + "/index.html", vehicle_page(v)))
    made.append(write_file("shop-by-vehicle/index.html", vehicle_index()))
    made.append(write_file("site-map/index.html", site_map()))
    made.append(write_file("get-quote/index.html", quote_page_html()))
    if ARTICLES:
        made.append(write_file("blog/index.html", blog_index()))
        for a in ARTICLES:
            made.append(write_file(f'blog/{a["slug"]}/index.html', article_page(a)))

    write_file("vehicles.json", json.dumps(vehicles_payload(), ensure_ascii=False, indent=1))
    write_file("CNAME", DOMAIN + "\n")
    write_file(".nojekyll", "")          # skip Jekyll processing on GitHub Pages
    # IndexNow ownership proof: Bing/Yandex fetch this file to verify we are
    # allowed to push URLs. tools/indexnow_push.py does the submitting.
    write_file(f"{INDEXNOW_KEY}.txt", INDEXNOW_KEY + "\n")
    write_file("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n")
    write_file("sitemap.xml", sitemap_xml())
    write_file("llms.txt", llms_txt())
    made.append(write_file("privacy/index.html", privacy_html()))
    write_file("404.html", not_found())
    write_file("images/README.txt", images_note())

    print(f"HTML pages written : {len(made)}")
    print(f"  home             : 1")
    print(f"  category pages   : {len(CATEGORIES)}")
    print(f"  product pages    : {len(PRODUCTS)}")
    print(f"  vehicle pages    : {len(VEHICLES)}")
    print(f"  blog pages       : {len(ARTICLES) + (1 if ARTICLES else 0)}")
    print(f"vehicles.json      : {len(VEHICLES)} vehicles, "
          f"{sum(len(v['products']) for v in vehicles_payload())} linked product cards")
    sitemap_urls = sitemap_xml().count("<url>")
    print(f"sitemap.xml        : {sitemap_urls} URLs")
    missing = [k for k in ("email", "web3forms", "ga4", "clarity") if not SITE.get(k)]
    if missing:
        print("PLACEHOLDER config still empty (generator skipped them): " + ", ".join(missing))
    if not PRODUCTS:
        print("NOTE: PRODUCTS is empty - listings await the real factory catalogue.")
    if not VEHICLES:
        print("NOTE: VEHICLES is empty - the fitment index awaits the real mould list.")


if __name__ == "__main__":
    main()
