import html
import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DECKS_JSON = BASE_DIR / "decks.json"
GUIDES_JS = BASE_DIR / "deck_guides_data.js"

OUT_DESKTOP = BASE_DIR / "Guia_Maestra_Mazos_Duelist_Deckbook.pdf"
OUT_MOBILE = BASE_DIR / "Guia_Movil_iPhone_Duelist_Deckbook.pdf"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]

DECK_ORDER = ["lightsworn_edison_2010", "ice_barrier_water"]

ACCENTS = {
    "lightsworn_edison_2010": ("#b45309", "#f59e0b", "#fffbeb", "#fde68a", "Luz & Cementerio"),
    "ice_barrier_water": ("#0369a1", "#0ea5e9", "#f0f9ff", "#bae6fd", "Sincronía & Control AGUA"),
}

SECTIONS = [
    ("monsters", "Monstruos", "#f59e0b"),
    ("spells", "Mágicas", "#10b981"),
    ("traps", "Trampas", "#ec4899"),
    ("extra", "Extra Deck", "#8b5cf6"),
    ("side", "Side Deck", "#3b82f6"),
]


def esc(value):
    return html.escape(str(value or ""))


def find_browser():
    for path in CHROME_CANDIDATES:
        if os.path.exists(path):
            return path
    raise FileNotFoundError("No se encontró Google Chrome ni Microsoft Edge para generar los PDFs.")


def load_guides():
    text = GUIDES_JS.read_text(encoding="utf-8")
    match = re.search(r"var TCG_DECK_GUIDES = (\{.*\});", text, re.S)
    if not match:
        raise ValueError("No se pudo parsear TCG_DECK_GUIDES en deck_guides_data.js")
    return json.loads(match.group(1))


def format_stats_line(card):
    parts = []
    if card.get("linkval"):
        parts.append(f"LINK-{card['linkval']}")
    elif card.get("level"):
        label = "Rango" if "XYZ" in (card.get("type") or "").upper() else "Nv."
        parts.append(f"{label} {card['level']}")
    if card.get("attribute"):
        parts.append(card["attribute"])
    if card.get("race"):
        parts.append(card["race"])
    if card.get("atk") is not None:
        atk = "?" if card["atk"] == -1 else card["atk"]
        if card.get("def") is not None:
            df = "?" if card["def"] == -1 else card["def"]
            parts.append(f"{atk}/{df}")
        else:
            parts.append(f"ATK {atk}")
    return " · ".join(str(p) for p in parts)


def count_unique_lightsworn(deck):
    names = set()
    for c in deck["cards"]:
        if c["section"] == "monsters" and "Lightsworn" in c["name"]:
            names.add(c["name"])
    return len(names)


def format_lang_badge(lang):
    raw = str(lang or "").strip()
    if not raw:
        return ""
    low = raw.lower()
    if "franc" in low or "fren" in low or low == "fr":
        return '<span class="lang-badge lang-fr">FR</span>'
    if "espa" in low or low == "es":
        return '<span class="lang-badge lang-es">ES</span>'
    if "ingl" in low or "engl" in low or low == "en":
        return '<span class="lang-badge lang-en">EN</span>'
    return f'<span class="lang-badge">{esc(raw[:2].upper())}</span>'


def render_deck_html(deck, guide, mobile=False):
    deck_id = deck["id"]
    dark_col, main_col, bg_soft, border_col, theme_label = ACCENTS.get(
        deck_id, ("#334155", "#64748b", "#f8fafc", "#cbd5e1", deck.get("tag", ""))
    )
    stats = deck["stats"]
    cards = deck["cards"]
    card_tips = {k.lower(): v for k, v in guide.get("card_tips", {}).items()}

    kpi_items = [
        ("Main Deck", stats.get("main_total", 0)),
        ("Monstruos", stats.get("monsters", 0)),
        ("Mágicas / Trampas", f"{stats.get('spells', 0)} / {stats.get('traps', 0)}"),
        ("Extra / Side", f"{stats.get('extra_total', 0)} / {stats.get('side_total', 0)}"),
        ("Costo Est.", f"${stats.get('total_cost', 0):.2f}"),
    ]
    if deck_id == "lightsworn_edison_2010":
        kpi_items.insert(3, ("Nombres LS", count_unique_lightsworn(deck)))

    kpi_html = "".join(
        f'<div class="kpi"><div class="kpi-label">{esc(lbl)}</div><div class="kpi-val">{esc(val)}</div></div>'
        for lbl, val in kpi_items
    )

    phases_html = ""
    for ph in guide.get("phases", []):
        pts = "".join(f"<li>{esc(p)}</li>" for p in ph.get("points", []))
        phases_html += f"""
        <div class="phase-card">
          <div class="phase-title">{esc(ph.get('title'))}</div>
          <ul>{pts}</ul>
        </div>
        """

    combos_html = ""
    for cb in guide.get("combos", []):
        steps = "".join(f"<li>{esc(s)}</li>" for s in cb.get("steps", []))
        combos_html += f"""
        <div class="combo-card">
          <div class="combo-head">{esc(cb.get('name'))}</div>
          <div class="combo-req"><strong>Requiere:</strong> {esc(cb.get('req'))}</div>
          <ol>{steps}</ol>
          <div class="combo-res"><strong>Resultado:</strong> {esc(cb.get('result'))}</div>
        </div>
        """

    mistakes_html = ""
    for m in guide.get("mistakes", []):
        mistakes_html += f"""
        <div class="mistake-card">
          <div class="mistake-bad">✕ {esc(m.get('bad'))}</div>
          <div class="mistake-fix"><strong>Corrección:</strong> {esc(m.get('fix'))}</div>
        </div>
        """

    side_rows = ""
    for sg in guide.get("side_guide", []):
        ins = ", ".join(sg.get("in", []))
        outs = ", ".join(sg.get("out", []))
        side_rows += f"""
        <tr>
          <td><strong>{esc(sg.get('matchup'))}</strong></td>
          <td class="in-cell">+ {esc(ins)}</td>
          <td class="out-cell">− {esc(outs)}</td>
        </tr>
        """

    # Quick decklist summary
    list_blocks = ""
    for sec_key, sec_label, sec_color in SECTIONS:
        sec_cards = [c for c in cards if c["section"] == sec_key]
        if not sec_cards:
            continue
        sec_total = sum(c["count"] for c in sec_cards)
        items = "".join(
            f'<li><span class="qty">{c["count"]}×</span> {esc(c["name"])}</li>'
            for c in sec_cards
        )
        list_blocks += f"""
        <div class="list-box">
          <div class="list-title" style="border-left-color:{sec_color};">{esc(sec_label)} ({sec_total})</div>
          <ul>{items}</ul>
        </div>
        """

    # Full encyclopedia card by card
    ency_html = ""
    for sec_key, sec_label, sec_color in SECTIONS:
        sec_cards = [c for c in cards if c["section"] == sec_key]
        if not sec_cards:
            continue
        sec_total = sum(c["count"] for c in sec_cards)
        cards_html = ""
        for c in sec_cards:
            tip = card_tips.get(c["name"].lower(), {})
            role = tip.get("role") or c.get("humanReadableCardType") or c.get("type") or ""
            what = tip.get("what") or c.get("desc_es") or c.get("desc") or ""
            how = tip.get("tip") or c.get("note") or ""
            stats_line = format_stats_line(c)
            rarity = c.get("rarity") or ""
            card_lang = c.get("card_language") or ""
            name_es = c.get("name_es") or ""
            rarity_badge = f'<span class="rarity-badge">{esc(rarity)}</span>' if rarity else ""
            lang_badge = format_lang_badge(card_lang)
            badges_html = f'<div class="card-badges">{lang_badge}{rarity_badge}</div>' if (lang_badge or rarity_badge) else ""
            es_line = f'<div class="card-es">{esc(name_es)}</div>' if name_es and name_es != c["name"] else ""
            stats_html = f'<div class="card-stats">{esc(stats_line)}</div>' if stats_line else ""
            cards_html += f"""
            <article class="card-entry" style="border-top-color:{sec_color};">
              <div class="card-top">
                <div class="card-name"><span class="card-qty">{c["count"]}×</span> {esc(c["name"])}</div>
                {badges_html}
              </div>
              {es_line}
              <div class="card-role" style="color:{sec_color};">{esc(role)}</div>
              {stats_html}
              <div class="card-text"><strong>Qué hace:</strong> {esc(what)}</div>
              <div class="card-tip"><strong>Cómo usarla:</strong> {esc(how)}</div>
            </article>
            """
        ency_html += f"""
        <section class="ency-section">
          <h3 class="sec-head" style="background:{sec_color};">{esc(sec_label)} ({sec_total})</h3>
          <div class="card-grid">{cards_html}</div>
        </section>
        """

    golden = guide.get("golden_rule", {})

    return f"""
    <section class="deck-page" style="--accent-dark:{dark_col};--accent:{main_col};--accent-bg:{bg_soft};--accent-border:{border_col};">
      <div class="deck-banner">
        <div class="deck-kicker">{esc(deck.get('format'))} · {esc(theme_label)}</div>
        <h2 class="deck-title">{esc(deck.get('name'))}</h2>
        <div class="deck-tagline">{esc(guide.get('tagline') or deck.get('subtitle'))}</div>
        <div class="kpi-row">{kpi_html}</div>
      </div>

      <div class="golden-box">
        <div class="golden-title">★ {esc(golden.get('title'))}</div>
        <div class="golden-body">{esc(golden.get('body'))}</div>
      </div>

      <h3 class="block-title">1. Fases del Duelo</h3>
      <div class="phases-grid">{phases_html}</div>

      <h3 class="block-title">2. Combos Esenciales</h3>
      <div class="combos-wrap">{combos_html}</div>

      <h3 class="block-title">3. Errores a Evitar</h3>
      <div class="mistakes-grid">{mistakes_html}</div>

      <h3 class="block-title">4. Guía de Side Deck por Matchup</h3>
      <table class="side-table">
        <thead>
          <tr><th>Matchup</th><th>Entra (IN)</th><th>Sale (OUT)</th></tr>
        </thead>
        <tbody>{side_rows}</tbody>
      </table>

      <h3 class="block-title page-break-before">5. Lista Rápida del Mazo</h3>
      <div class="list-grid">{list_blocks}</div>

      <div class="ency-wrap">
        <h3 class="block-title page-break-before">6. Enciclopedia Carta por Carta y Cómo Utilizarlas</h3>
        {ency_html}
      </div>
    </section>
    """


def build_html(decks, guides, mobile=False):
    deck_map = {d["id"]: d for d in decks}
    ordered = [deck_map[i] for i in DECK_ORDER if i in deck_map]
    ordered += [d for d in decks if d["id"] not in DECK_ORDER]

    cover_cards = ""
    for d in ordered:
        dark_col, main_col, bg_soft, border_col, theme_label = ACCENTS.get(
            d["id"], ("#334155", "#64748b", "#f8fafc", "#cbd5e1", d.get("tag", ""))
        )
        st = d["stats"]
        cover_cards += f"""
        <div class="cover-deck" style="border-left:5px solid {main_col};background:{bg_soft};">
          <div class="cover-tag" style="color:{dark_col};">{esc(d.get('format'))}</div>
          <div class="cover-name">{esc(d.get('short_name') or d.get('name'))}</div>
          <div class="cover-meta">Main {st.get('main_total', 0)} · Extra {st.get('extra_total', 0)} · Side {st.get('side_total', 0)} · ${st.get('total_cost', 0):.2f}</div>
          <div class="cover-desc">{esc(guides.get(d['id'], {}).get('tagline') or d.get('subtitle'))}</div>
        </div>
        """

    decks_html = "".join(render_deck_html(d, guides.get(d["id"], {}), mobile=mobile) for d in ordered)

    if mobile:
        page_css = """
        @page {
          size: 105mm 210mm;
          margin: 8mm 6mm 10mm 6mm;
          @bottom-center {
            content: "Duelist Deckbook Móvil · Pág. " counter(page) " / " counter(pages);
            font-size: 6.5pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
        }
        """
        layout_css = """
        body { font-size: 8.2pt; line-height: 1.38; }
        .cover-title { font-size: 20pt; }
        .deck-title { font-size: 13.5pt; }
        .kpi-row { grid-template-columns: repeat(2, 1fr); gap: 4px; }
        .phases-grid, .mistakes-grid, .list-grid, .card-grid { grid-template-columns: 1fr; }
        .side-table th, .side-table td { font-size: 6.8pt; padding: 4px; }
        """
    else:
        page_css = """
        @page {
          size: A4;
          margin: 12mm 12mm 14mm 12mm;
          @bottom-left {
            content: "DUELIST DECKBOOK · Guía Maestra de Mazos Yu-Gi-Oh!";
            font-size: 7.5pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
          @bottom-right {
            content: "Página " counter(page) " de " counter(pages);
            font-size: 7.5pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
        }
        """
        layout_css = """
        body { font-size: 8.8pt; line-height: 1.4; }
        .cover-title { font-size: 28pt; }
        .deck-title { font-size: 17pt; }
        .kpi-row { grid-template-columns: repeat(auto-fit, minmax(90px, 1fr)); gap: 6px; }
        .phases-grid { grid-template-columns: repeat(3, 1fr); }
        .mistakes-grid { grid-template-columns: repeat(2, 1fr); }
        .list-grid { grid-template-columns: repeat(3, 1fr); }
        .card-grid { grid-template-columns: repeat(2, 1fr); }
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>Duelist Deckbook — Guía Maestra de Mazos</title>
<style>
  {page_css}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', Arial, Helvetica, sans-serif;
    color: #0f172a;
    margin: 0;
    padding: 0;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .cover {{
    min-height: 100%;
    padding: 20px 14px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: linear-gradient(160deg, #0f172a 0%, #1e293b 55%, #334155 100%);
    color: #f8fafc;
    border-radius: 10px;
    page-break-after: always;
  }}
  .cover-kicker {{
    font-size: 7.5pt;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #fbbf24;
    font-weight: 700;
    margin-bottom: 10px;
  }}
  .cover-title {{
    margin: 0 0 8px 0;
    line-height: 1.1;
    font-weight: 800;
  }}
  .cover-sub {{
    font-size: 9.5pt;
    color: #cbd5e1;
    margin: 0 0 18px 0;
  }}
  .cover-deck {{
    color: #0f172a;
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 10px;
  }}
  .cover-tag {{
    font-size: 7pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }}
  .cover-name {{
    font-size: 11.5pt;
    font-weight: 800;
    margin: 2px 0;
  }}
  .cover-meta {{
    font-size: 7.8pt;
    font-weight: 600;
    color: #334155;
    margin-bottom: 4px;
  }}
  .cover-desc {{
    font-size: 7.6pt;
    color: #475569;
  }}
  .deck-page {{
    page-break-before: always;
  }}
  .deck-banner {{
    background: var(--accent-bg);
    border: 1px solid var(--accent-border);
    border-top: 5px solid var(--accent);
    border-radius: 8px;
    padding: 10px 12px;
    margin-bottom: 10px;
  }}
  .deck-kicker {{
    font-size: 7pt;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--accent-dark);
  }}
  .deck-title {{
    margin: 2px 0 4px 0;
    color: #0f172a;
  }}
  .deck-tagline {{
    font-size: 8.2pt;
    color: #334155;
    margin-bottom: 8px;
  }}
  .kpi-row {{
    display: grid;
  }}
  .kpi {{
    background: #ffffff;
    border: 1px solid var(--accent-border);
    border-radius: 6px;
    padding: 5px 7px;
    text-align: center;
  }}
  .kpi-label {{
    font-size: 6.4pt;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748b;
    font-weight: 700;
  }}
  .kpi-val {{
    font-size: 10.5pt;
    font-weight: 800;
    color: var(--accent-dark);
  }}
  .golden-box {{
    background: #0f172a;
    color: #f8fafc;
    border-left: 5px solid var(--accent);
    border-radius: 6px;
    padding: 8px 10px;
    margin-bottom: 10px;
    break-inside: avoid;
  }}
  .golden-title {{
    font-size: 8.5pt;
    font-weight: 800;
    color: #fbbf24;
    margin-bottom: 3px;
  }}
  .golden-body {{
    font-size: 7.9pt;
    color: #e2e8f0;
  }}
  .block-title {{
    font-size: 10.5pt;
    font-weight: 800;
    color: var(--accent-dark);
    border-bottom: 2px solid var(--accent-border);
    padding-bottom: 2px;
    margin: 12px 0 7px 0;
    break-after: avoid;
  }}
  .phases-grid, .mistakes-grid, .list-grid, .card-grid {{
    display: grid;
    gap: 7px;
  }}
  .phase-card, .combo-card, .mistake-card, .list-box, .card-entry {{
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 7px 8px;
    background: #ffffff;
    break-inside: avoid;
  }}
  .phase-title {{
    font-weight: 800;
    font-size: 8pt;
    color: var(--accent-dark);
    margin-bottom: 4px;
  }}
  .phase-card ul, .list-box ul {{
    margin: 0;
    padding-left: 14px;
  }}
  .phase-card li, .combo-card li {{
    margin-bottom: 2px;
    font-size: 7.5pt;
  }}
  .combo-card {{
    margin-bottom: 6px;
    border-left: 4px solid var(--accent);
  }}
  .combo-head {{
    font-weight: 800;
    font-size: 8.5pt;
    color: #0f172a;
  }}
  .combo-req, .combo-res {{
    font-size: 7.5pt;
    color: #334155;
    margin: 2px 0;
  }}
  .combo-card ol {{
    margin: 3px 0 3px 0;
    padding-left: 16px;
  }}
  .mistake-bad {{
    font-weight: 700;
    color: #b91c1c;
    font-size: 7.6pt;
    margin-bottom: 2px;
  }}
  .mistake-fix {{
    font-size: 7.4pt;
    color: #334155;
  }}
  .side-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.5pt;
    margin-bottom: 8px;
  }}
  .side-table th {{
    background: var(--accent-dark);
    color: #ffffff;
    text-align: left;
    padding: 5px 6px;
    font-weight: 700;
  }}
  .side-table td {{
    border: 1px solid #cbd5e1;
    padding: 5px 6px;
    vertical-align: top;
  }}
  .side-table tr {{
    break-inside: avoid;
  }}
  .in-cell {{ color: #047857; font-weight: 600; }}
  .out-cell {{ color: #b91c1c; }}
  .list-title {{
    font-weight: 800;
    font-size: 8pt;
    padding-left: 6px;
    border-left: 4px solid #64748b;
    margin-bottom: 4px;
  }}
  .list-box ul {{
    list-style: none;
    padding-left: 0;
    font-size: 7.3pt;
  }}
  .list-box li {{
    margin-bottom: 1.5px;
  }}
  .qty {{
    display: inline-block;
    min-width: 18px;
    font-weight: 800;
    color: var(--accent-dark);
  }}
  .sec-head {{
    color: #ffffff;
    font-size: 8.8pt;
    padding: 4px 8px;
    border-radius: 5px;
    margin: 10px 0 6px 0;
    break-after: avoid;
  }}
  .card-entry {{
    border-top: 3px solid #64748b;
    font-size: 7.3pt;
  }}
  .card-top {{
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 4px;
  }}
  .card-name {{
    font-weight: 800;
    font-size: 8.1pt;
    color: #0f172a;
  }}
  .card-qty {{
    color: var(--accent-dark);
  }}
  .card-badges {{
    display: flex;
    align-items: center;
    gap: 3px;
    flex-shrink: 0;
  }}
  .rarity-badge {{
    font-size: 6.2pt;
    font-weight: 700;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 1px 4px;
    color: #334155;
    white-space: nowrap;
  }}
  .lang-badge {{
    font-size: 6pt;
    font-weight: 800;
    border-radius: 4px;
    padding: 1px 4px;
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    color: #334155;
    white-space: nowrap;
  }}
  .lang-fr {{ background: #e0e7ff; border-color: #818cf8; color: #3730a3; }}
  .lang-es {{ background: #fef3c7; border-color: #f59e0b; color: #92400e; }}
  .lang-en {{ background: #e0f2fe; border-color: #38bdf8; color: #075985; }}
  .card-es {{
    font-size: 6.9pt;
    color: #64748b;
    font-style: italic;
  }}
  .card-role {{
    font-size: 7pt;
    font-weight: 700;
    margin-top: 1px;
  }}
  .card-stats {{
    font-size: 6.9pt;
    color: #475569;
    margin: 2px 0;
    font-weight: 600;
  }}
  .card-text, .card-tip {{
    margin-top: 3px;
    color: #1e293b;
  }}
  .card-tip {{
    background: #f8fafc;
    border-left: 2.5px solid var(--accent);
    padding: 3px 5px;
    border-radius: 0 4px 4px 0;
  }}
  .page-break-before {{
    page-break-before: always;
  }}
  {layout_css}
</style>
</head>
<body>
  <section class="cover">
    <div class="cover-kicker">Duelist Deckbook Pro · Manual Maestro Actualizado (Dic 2026)</div>
    <h1 class="cover-title">Guía Maestra de Juego</h1>
    <p class="cover-sub">Lightsworn Twilight Edison (40+8+15) &amp; Ice Barrier / AGUA (40+15+15) — generado directamente desde <code>decks.json</code> y <code>deck_guides_data.js</code> con fases, combos, errores a evitar, guía de Side Deck y enciclopedia carta por carta (con idioma físico y rareza).</p>
    {cover_cards}
  </section>
  {decks_html}
</body>
</html>
"""


def render_pdf(browser, html_content, out_path):
    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tmp:
        tmp.write(html_content)
        tmp_path = tmp.name
    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={str(out_path)}",
            Path(tmp_path).as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if res.returncode != 0:
            raise RuntimeError(f"Error al generar {out_path.name}: {res.stderr}")
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


def main():
    browser = find_browser()
    decks = json.loads(DECKS_JSON.read_text(encoding="utf-8"))
    guides = load_guides()
    print(f"Usando navegador: {browser}")

    desktop_html = build_html(decks, guides, mobile=False)
    render_pdf(browser, desktop_html, OUT_DESKTOP)
    print(f"Generado: {OUT_DESKTOP.name} ({OUT_DESKTOP.stat().st_size:,} bytes)")

    mobile_html = build_html(decks, guides, mobile=True)
    render_pdf(browser, mobile_html, OUT_MOBILE)
    print(f"Generado: {OUT_MOBILE.name} ({OUT_MOBILE.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
