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
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]

DECK_ORDER = ["lightsworn_edison_2010", "lightsworn_emptyjaras_ewc26", "ice_barrier_water"]

ACCENTS = {
    "lightsworn_edison_2010": ("#b45309", "#f59e0b", "#fffbeb", "#fde68a", "Twilight V1 · Luz & Cementerio"),
    "lightsworn_emptyjaras_ewc26": ("#5b21b6", "#7c3aed", "#f5f3ff", "#ddd6fe", "Twilight V2 · EWC26 Adaptado (0 Faltantes)"),
    "ice_barrier_water": ("#0369a1", "#0ea5e9", "#f0f9ff", "#bae6fd", "Sincronía & Control AGUA"),
}

SECTIONS = [
    ("monsters", "Monstruos", "#d97706"),
    ("spells", "Mágicas", "#059669"),
    ("traps", "Trampas", "#db2777"),
    ("extra", "Extra Deck", "#7c3aed"),
    ("side", "Side Deck", "#2563eb"),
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

    m_cnt = stats.get("monsters", 0)
    s_cnt = stats.get("spells", 0)
    t_cnt = stats.get("traps", 0)
    main_tot = max(1, stats.get("main_total", m_cnt + s_cnt + t_cnt))
    m_pct = round(m_cnt * 100 / main_tot, 1)
    s_pct = round(s_cnt * 100 / main_tot, 1)
    t_pct = round(max(0.0, 100.0 - m_pct - s_pct), 1)

    kpi_items = [
        ("Main Deck", stats.get("main_total", 0)),
        ("Monstruos", m_cnt),
        ("Mágicas / Trampas", f"{s_cnt} / {t_cnt}"),
        ("Extra / Side", f"{stats.get('extra_total', 0)} / {stats.get('side_total', 0)}"),
        ("Valor Est.", f"${stats.get('total_cost', 0):.2f}"),
    ]
    if deck_id in ("lightsworn_edison_2010", "lightsworn_emptyjaras_ewc26"):
        kpi_items.insert(3, ("Nombres LS", count_unique_lightsworn(deck)))

    kpi_html = "".join(
        f'<div class="kpi"><div class="kpi-label">{esc(lbl)}</div><div class="kpi-val">{esc(val)}</div></div>'
        for lbl, val in kpi_items
    )

    badges_strip = "".join(
        f'<span class="deck-pill">{esc(b)}</span>' for b in guide.get("deck_badges", [])
    )
    badges_block = f'<div class="deck-pills">{badges_strip}</div>' if badges_strip else ""

    # Section 1: Opening Playbook (Going 1st / Going 2nd / Recovery)
    playbook_html = ""
    mode_class = {
        "going_first": "pb-first",
        "going_second": "pb-second",
        "recovery": "pb-rescue",
    }
    for pb in guide.get("opening_playbook", []):
        cls = mode_class.get(pb.get("mode"), "pb-first")
        steps_li = "".join(f"<li>{esc(st)}</li>" for st in pb.get("steps", []))
        playbook_html += f"""
        <div class="pb-card {cls}">
          <div class="pb-head">
            <span class="pb-badge">{esc(pb.get('badge'))}</span>
            <span class="pb-title">{esc(pb.get('title'))}</span>
          </div>
          <ul>{steps_li}</ul>
        </div>
        """

    # Section 2: Quick Reference Table (Synchros / Lock AGUA / 8 DARK)
    ref = guide.get("reference_section") or {}
    ref_block_html = ""
    if ref:
        callout_items = "".join(f"<li>{esc(it)}</li>" for it in ref.get("callout_items", []))
        headers = ref.get("headers", [])
        if mobile:
            ref_cards = ""
            for row in ref.get("rows", []):
                if not row:
                    continue
                head_txt = esc(row[0])
                detail_lines = "".join(
                    f'<div class="mob-ref-row"><strong>{esc(headers[i] if i < len(headers) else "")}:</strong> {esc(cell)}</div>'
                    for i, cell in enumerate(row[1:], 1)
                    if str(cell or "").strip()
                )
                ref_cards += f'<div class="mob-ref-card"><div class="mob-ref-head">{head_txt}</div>{detail_lines}</div>'
            ref_data_html = f'<div class="mob-ref-list">{ref_cards}</div>'
        else:
            ths = "".join(f"<th>{esc(h)}</th>" for h in headers)
            trs = ""
            for row in ref.get("rows", []):
                tds = "".join(
                    f"<td>{'<strong>' + esc(cell) + '</strong>' if idx == 0 else esc(cell)}</td>"
                    for idx, cell in enumerate(row)
                )
                trs += f"<tr>{tds}</tr>"
            ref_data_html = f'<table class="ref-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>'
        ref_block_html = f"""
        <h3 class="block-title">2. {esc(ref.get('title', 'Referencia Rápida en Mesa'))}</h3>
        <div class="ref-callout">
          <div class="ref-callout-title">{esc(ref.get('callout_title', 'Claves en Mesa'))}</div>
          <ul>{callout_items}</ul>
        </div>
        {ref_data_html}
        """

    # Section 3: Duel Phases
    phases_html = ""
    for idx, ph in enumerate(guide.get("phases", []), 1):
        pts = "".join(f"<li>{esc(p)}</li>" for p in ph.get("points", []))
        phases_html += f"""
        <div class="phase-card">
          <div class="phase-num">FASE {idx}</div>
          <div class="phase-title">{esc(ph.get('title'))}</div>
          <ul>{pts}</ul>
        </div>
        """

    # Section 4: Step-by-Step Combos
    combos_html = ""
    for cb in guide.get("combos", []):
        steps = "".join(
            f'<li><span class="step-dot">{i}</span><span>{esc(s)}</span></li>'
            for i, s in enumerate(cb.get("steps", []), 1)
        )
        combos_html += f"""
        <div class="combo-card">
          <div class="combo-head">{esc(cb.get('name'))}</div>
          <div class="combo-req"><span class="tag-req">REQUIERE</span> {esc(cb.get('req'))}</div>
          <ul class="combo-steps">{steps}</ul>
          <div class="combo-res"><span class="tag-res">TABLERO FINAL</span> {esc(cb.get('result'))}</div>
        </div>
        """

    # Section 5: Mistakes to Avoid
    mistakes_html = ""
    for m in guide.get("mistakes", []):
        mistakes_html += f"""
        <div class="mistake-card">
          <div class="mistake-bad">✕ {esc(m.get('bad'))}</div>
          <div class="mistake-fix"><strong>✓ Mejor jugada:</strong> {esc(m.get('fix'))}</div>
        </div>
        """

    # Section 6: Side Deck Guide
    if mobile:
        side_cards = ""
        for sg in guide.get("side_guide", []):
            ins = " · ".join(sg.get("in", []))
            outs = " · ".join(sg.get("out", []))
            side_cards += f"""
            <div class="mob-side-card">
              <div class="mob-side-matchup">{esc(sg.get('matchup'))}</div>
              <div class="mob-side-in"><span class="mob-side-tag tag-in">+ ENTRA</span> {esc(ins)}</div>
              <div class="mob-side-out"><span class="mob-side-tag tag-out">− SALE</span> {esc(outs)}</div>
            </div>
            """
        side_block_html = f'<div class="mob-side-list">{side_cards}</div>'
    else:
        side_rows = ""
        for sg in guide.get("side_guide", []):
            ins = " · ".join(sg.get("in", []))
            outs = " · ".join(sg.get("out", []))
            side_rows += f"""
            <tr>
              <td><strong>{esc(sg.get('matchup'))}</strong></td>
              <td class="in-cell">+ {esc(ins)}</td>
              <td class="out-cell">− {esc(outs)}</td>
            </tr>
            """
        side_block_html = f"""
        <table class="side-table">
          <thead>
            <tr><th>Matchup / Situación</th><th>Entra (+ IN)</th><th>Sale (− OUT)</th></tr>
          </thead>
          <tbody>{side_rows}</tbody>
        </table>
        """

    # Section 7: Quick Decklist Summary (with language tag for FR/ES/EN)
    list_blocks = ""
    for sec_key, sec_label, sec_color in SECTIONS:
        sec_cards = [c for c in cards if c["section"] == sec_key]
        if not sec_cards:
            continue
        sec_total = sum(c["count"] for c in sec_cards)
        items = ""
        for c in sec_cards:
            lb = format_lang_badge(c.get("card_language"))
            is_borr = (c.get("custom_location") or c.get("box_location") or "").lower() == "prestado" or c.get("owned") is False
            pb = ' <span class="lang-badge prestado-badge">PRESTADO</span>' if is_borr else ""
            items += f'<li><span class="qty">{c["count"]}×</span> <span class="l-name">{esc(c["name"])}</span> {lb}{pb}</li>'
        list_blocks += f"""
        <div class="list-box">
          <div class="list-title" style="border-left-color:{sec_color};">{esc(sec_label)} ({sec_total})</div>
          <ul>{items}</ul>
        </div>
        """

    # Section 8: Full Encyclopedia Card by Card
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
            is_borr = (c.get("custom_location") or c.get("box_location") or "").lower() == "prestado" or c.get("owned") is False
            borr_badge = '<span class="lang-badge prestado-badge">PRESTADO</span>' if is_borr else ""
            badges_html = f'<div class="card-badges">{borr_badge}{lang_badge}{rarity_badge}</div>' if (borr_badge or lang_badge or rarity_badge) else ""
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
        {badges_block}
        <div class="comp-bar" aria-label="Composición del Main Deck">
          <div style="width:{m_pct}%;background:#f59e0b;"></div>
          <div style="width:{s_pct}%;background:#10b981;"></div>
          <div style="width:{t_pct}%;background:#ec4899;"></div>
        </div>
        <div class="comp-legend">
          <span><i style="background:#f59e0b;"></i> Monstruos {m_cnt} ({m_pct}%)</span>
          <span><i style="background:#10b981;"></i> Mágicas {s_cnt} ({s_pct}%)</span>
          <span><i style="background:#ec4899;"></i> Trampas {t_cnt} ({t_pct}%)</span>
        </div>
        <div class="kpi-row">{kpi_html}</div>
      </div>

      <div class="golden-box">
        <div class="golden-title">★ {esc(golden.get('title'))}</div>
        <div class="golden-body">{esc(golden.get('body'))}</div>
      </div>

      <h3 class="block-title">1. Cómo Abrir la Partida: Turno 1 vs. Turno 2 &amp; Plan de Rescate</h3>
      <div class="playbook-grid">{playbook_html}</div>

      {ref_block_html}

      <h3 class="block-title">3. Plan de Juego por Fases</h3>
      <div class="phases-grid">{phases_html}</div>

      <h3 class="block-title">4. Combos Esenciales Paso a Paso</h3>
      <div class="combos-wrap">{combos_html}</div>

      <h3 class="block-title">5. Errores Críticos a Evitar</h3>
      <div class="mistakes-grid">{mistakes_html}</div>

      <h3 class="block-title">6. Matriz de Side Deck por Matchup</h3>
      {side_block_html}

      <h3 class="block-title page-break-before">7. Lista Rápida del Mazo (Checklist de Mesa)</h3>
      <div class="list-grid">{list_blocks}</div>

      <div class="ency-wrap">
        <h3 class="block-title page-break-before">8. Enciclopedia Carta por Carta y Cómo Utilizarlas</h3>
        {ency_html}
      </div>
    </section>
    """


def build_html(decks, guides, mobile=False):
    deck_map = {d["id"]: d for d in decks}
    ordered = [deck_map[i] for i in DECK_ORDER if i in deck_map]
    ordered += [d for d in decks if d["id"] not in DECK_ORDER]

    cover_cards = ""
    for idx, d in enumerate(ordered, 1):
        dark_col, main_col, bg_soft, border_col, theme_label = ACCENTS.get(
            d["id"], ("#334155", "#64748b", "#f8fafc", "#cbd5e1", d.get("tag", ""))
        )
        st = d["stats"]
        g = guides.get(d["id"], {})
        pills = "".join(f'<span class="cover-pill">{esc(b)}</span>' for b in g.get("deck_badges", [])[:4])
        cover_cards += f"""
        <div class="cover-deck" style="border-left:6px solid {main_col};background:{bg_soft};">
          <div class="cover-row">
            <span class="cover-num" style="background:{dark_col};">MAZO {idx}</span>
            <span class="cover-tag" style="color:{dark_col};">{esc(d.get('format'))} · {esc(theme_label)}</span>
          </div>
          <div class="cover-name">{esc(d.get('name'))}</div>
          <div class="cover-meta">Main {st.get('main_total', 0)} ({st.get('monsters',0)}M / {st.get('spells',0)}S / {st.get('traps',0)}T) · Extra {st.get('extra_total', 0)} · Side {st.get('side_total', 0)} · {st.get('owned_count', 0)} propias{(' + ' + str(d.get('stats', {}).get('borrowed_count') or sum(c['count'] for c in d.get('cards', []) if (c.get('custom_location') or c.get('box_location') or '').lower() == 'prestado')) + ' prestadas') if any((c.get('custom_location') or c.get('box_location') or '').lower() == 'prestado' for c in d.get('cards', [])) else ''} · Est. ${st.get('total_cost', 0):.2f}</div>
          <div class="cover-desc">{esc(g.get('tagline') or d.get('subtitle'))}</div>
          <div class="cover-pills">{pills}</div>
        </div>
        """

    decks_html = "".join(render_deck_html(d, guides.get(d["id"], {}), mobile=mobile) for d in ordered)

    if mobile:
        # Ancho 80mm (~1.30x en pantalla iPhone 16 de 393px CSS):
        # 9.6pt en el PDF se ve como ~16.6px nativos en iPhone 16, 100% legible sin hacer zoom.
        page_css = """
        @page {
          size: 80mm 166mm;
          margin: 5.5mm 4.5mm 8.5mm 4.5mm;
          @bottom-center {
            content: "Duelist Deckbook · iPhone 16 · Pág. " counter(page) " / " counter(pages);
            font-size: 7.4pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
        }
        """
        layout_css = """
        body { font-size: 9.8pt; line-height: 1.48; }
        .cover { min-height: auto; padding: 14px 12px; justify-content: flex-start; border-radius: 8px; }
        .cover-kicker { font-size: 7.8pt; letter-spacing: 0.14em; margin-bottom: 6px; }
        .cover-title { font-size: 19pt; line-height: 1.1; margin-bottom: 8px; }
        .cover-sub { font-size: 9.2pt; line-height: 1.46; margin-bottom: 12px; }
        .cover-deck { padding: 10px 11px; margin-bottom: 9px; break-inside: avoid; }
        .cover-num { font-size: 7.4pt; padding: 2px 6px; }
        .cover-tag { font-size: 7.8pt; }
        .cover-name { font-size: 11.8pt; margin: 3px 0; line-height: 1.2; }
        .cover-meta { font-size: 8.5pt; line-height: 1.38; margin-bottom: 4px; }
        .cover-desc { font-size: 8.8pt; line-height: 1.42; margin-bottom: 6px; }
        .cover-pill { font-size: 7.5pt; padding: 2px 6px; }
        .cover-guide-box { font-size: 8.8pt; line-height: 1.46; padding: 10px 11px; break-inside: avoid; }

        .deck-banner { padding: 11px 11px; margin-bottom: 10px; }
        .deck-kicker { font-size: 8pt; }
        .deck-title { font-size: 14.5pt; line-height: 1.18; margin: 3px 0 5px 0; }
        .deck-tagline { font-size: 9.4pt; line-height: 1.42; margin-bottom: 7px; }
        .deck-pill { font-size: 7.8pt; padding: 2px 7px; }
        .comp-bar { height: 7px; margin-bottom: 4px; }
        .comp-legend { font-size: 8pt; gap: 8px; margin-bottom: 8px; }
        .kpi-row { grid-template-columns: repeat(2, 1fr); gap: 6px; }
        .kpi { padding: 6px 6px; }
        .kpi-label { font-size: 7.4pt; }
        .kpi-val { font-size: 11.5pt; }

        .golden-box { padding: 10px 11px; margin-bottom: 11px; }
        .golden-title { font-size: 10pt; margin-bottom: 4px; }
        .golden-body { font-size: 9.4pt; line-height: 1.46; }

        .block-title { font-size: 11.4pt; line-height: 1.25; margin: 12px 0 7px 0; padding-bottom: 3px; }
        .playbook-grid, .phases-grid, .mistakes-grid, .list-grid, .card-grid { grid-template-columns: 1fr; gap: 8px; }
        .pb-card, .phase-card, .combo-card, .mistake-card, .list-box, .card-entry { padding: 9px 10px; border-radius: 7px; }
        .pb-badge { font-size: 7.5pt; padding: 2px 6px; }
        .pb-title, .phase-title, .combo-head, .ref-callout-title, .list-title { font-size: 10.4pt; line-height: 1.28; }
        .phase-num { font-size: 7.4pt; margin-bottom: 2px; }
        .pb-card ul, .phase-card ul, .ref-callout ul { padding-left: 16px; }
        .pb-card li, .phase-card li, .ref-callout li { font-size: 9.6pt; line-height: 1.46; margin-bottom: 4px; }
        .ref-callout { padding: 9px 10px; margin-bottom: 8px; }

        .combo-card { margin-bottom: 8px; }
        .combo-req, .combo-res { font-size: 9.3pt; line-height: 1.44; margin: 4px 0; }
        .tag-req, .tag-res { font-size: 7.4pt; padding: 1.5px 6px; }
        .combo-steps li { font-size: 9.5pt; line-height: 1.46; gap: 6px; margin-bottom: 4.5px; }
        .step-dot { width: 17px; height: 17px; min-width: 17px; font-size: 7.8pt; margin-top: 2px; }

        .mistake-bad { font-size: 9.8pt; line-height: 1.38; margin-bottom: 4px; }
        .mistake-fix { font-size: 9.5pt; line-height: 1.46; }

        /* Tarjetas apiladas de Referencia y Side Deck (sin tablas diminutas en móvil) */
        .mob-ref-list, .mob-side-list { display: flex; flex-direction: column; gap: 7px; margin-bottom: 10px; }
        .mob-ref-card, .mob-side-card {
          border: 1px solid #cbd5e1;
          border-left: 4px solid var(--accent);
          border-radius: 7px;
          padding: 8px 10px;
          background: #ffffff;
          break-inside: avoid;
        }
        .mob-ref-head, .mob-side-matchup {
          font-size: 10.2pt;
          font-weight: 900;
          color: #0f172a;
          margin-bottom: 4px;
          line-height: 1.28;
        }
        .mob-ref-row {
          font-size: 9.2pt;
          line-height: 1.44;
          color: #1e293b;
          margin-bottom: 2.5px;
        }
        .mob-ref-row strong { color: var(--accent-dark); }
        .mob-side-in, .mob-side-out {
          font-size: 9.3pt;
          line-height: 1.45;
          margin-bottom: 3.5px;
        }
        .mob-side-in { color: #047857; font-weight: 600; }
        .mob-side-out { color: #b91c1c; }
        .mob-side-tag {
          display: inline-block;
          font-size: 7.2pt;
          font-weight: 900;
          padding: 1px 5px;
          border-radius: 4px;
          margin-right: 4px;
          vertical-align: middle;
        }
        .tag-in { background: #d1fae5; color: #065f46; }
        .tag-out { background: #fee2e2; color: #991b1b; }

        .list-box ul { font-size: 9.4pt; }
        .list-box li { margin-bottom: 4px; gap: 5px; line-height: 1.38; }
        .qty { min-width: 22px; }

        .sec-head { font-size: 10.6pt; padding: 6px 10px; margin: 11px 0 7px 0; }
        .card-entry { font-size: 9.4pt; line-height: 1.46; }
        .card-name { font-size: 10.8pt; line-height: 1.24; }
        .card-es { font-size: 8.6pt; margin-top: 1px; }
        .card-role { font-size: 8.8pt; margin-top: 2px; }
        .card-stats { font-size: 8.6pt; margin: 3px 0; }
        .rarity-badge, .lang-badge { font-size: 7.4pt; padding: 1.5px 5px; }
        .card-text, .card-tip { margin-top: 4.5px; }
        .card-tip { padding: 5.5px 8px; }
        """
    else:
        page_css = """
        @page {
          size: A4;
          margin: 11mm 11mm 13mm 11mm;
          @bottom-left {
            content: "DUELIST DECKBOOK PRO · Manual Táctico de Juego (Dic 2026)";
            font-size: 7.2pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
          @bottom-right {
            content: "Página " counter(page) " de " counter(pages);
            font-size: 7.2pt;
            color: #64748b;
            font-family: 'Segoe UI', Arial, sans-serif;
          }
        }
        """
        layout_css = """
        body { font-size: 8.7pt; line-height: 1.38; }
        .cover { min-height: 270mm; }
        .cover-title { font-size: 28pt; }
        .deck-title { font-size: 17pt; }
        .kpi-row { grid-template-columns: repeat(auto-fit, minmax(85px, 1fr)); gap: 6px; }
        .playbook-grid { grid-template-columns: repeat(3, 1fr); }
        .phases-grid { grid-template-columns: repeat(3, 1fr); }
        .mistakes-grid { grid-template-columns: repeat(2, 1fr); }
        .list-grid { grid-template-columns: repeat(3, 1fr); }
        .card-grid { grid-template-columns: repeat(2, 1fr); }
        """

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8" />
<title>Duelist Deckbook — Manual Táctico de Mazos</title>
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
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
    justify-content: center;
    background: linear-gradient(155deg, #060b18 0%, #0f172a 50%, #1e293b 100%);
    color: #f8fafc;
    border-radius: 10px;
    page-break-after: always;
  }}
  .cover-kicker {{
    font-size: 7.3pt;
    letter-spacing: 0.22em;
    text-transform: uppercase;
    color: #38bdf8;
    font-weight: 800;
    margin-bottom: 8px;
  }}
  .cover-title {{
    margin: 0 0 8px 0;
    line-height: 1.08;
    font-weight: 900;
    color: #ffffff;
  }}
  .cover-sub {{
    font-size: 9pt;
    color: #cbd5e1;
    margin: 0 0 16px 0;
    line-height: 1.45;
  }}
  .cover-deck {{
    color: #0f172a;
    border-radius: 8px;
    padding: 11px 13px;
    margin-bottom: 11px;
  }}
  .cover-row {{
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    margin-bottom: 3px;
  }}
  .cover-num {{
    color: #ffffff;
    font-size: 6.5pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 99px;
    letter-spacing: 0.08em;
  }}
  .cover-tag {{
    font-size: 7pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }}
  .cover-name {{
    font-size: 12pt;
    font-weight: 900;
    margin: 2px 0;
    color: #0f172a;
  }}
  .cover-meta {{
    font-size: 7.6pt;
    font-weight: 700;
    color: #334155;
    margin-bottom: 4px;
  }}
  .cover-desc {{
    font-size: 7.5pt;
    color: #475569;
    margin-bottom: 6px;
  }}
  .cover-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
  }}
  .cover-pill {{
    font-size: 6.4pt;
    font-weight: 700;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    color: #1e293b;
    padding: 1.5px 6px;
    border-radius: 99px;
  }}
  .cover-guide-box {{
    margin-top: 8px;
    padding: 10px 12px;
    border-radius: 8px;
    background: rgba(56, 189, 248, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.35);
    color: #e2e8f0;
    font-size: 7.5pt;
  }}
  .cover-guide-box strong {{
    color: #7dd3fc;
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
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--accent-dark);
  }}
  .deck-title {{
    margin: 2px 0 4px 0;
    color: #0f172a;
    font-weight: 900;
  }}
  .deck-tagline {{
    font-size: 8pt;
    color: #334155;
    margin-bottom: 6px;
  }}
  .deck-pills {{
    display: flex;
    flex-wrap: wrap;
    gap: 4px;
    margin-bottom: 7px;
  }}
  .deck-pill {{
    font-size: 6.5pt;
    font-weight: 800;
    background: #ffffff;
    border: 1px solid var(--accent-border);
    color: var(--accent-dark);
    padding: 1.5px 6px;
    border-radius: 99px;
  }}
  .comp-bar {{
    display: flex;
    height: 6px;
    border-radius: 99px;
    overflow: hidden;
    background: #e2e8f0;
    margin-bottom: 3px;
  }}
  .comp-legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    font-size: 6.7pt;
    font-weight: 700;
    color: #475569;
    margin-bottom: 7px;
  }}
  .comp-legend i {{
    display: inline-block;
    width: 7px;
    height: 7px;
    border-radius: 2px;
    margin-right: 3px;
    vertical-align: middle;
  }}
  .kpi-row {{
    display: grid;
  }}
  .kpi {{
    background: #ffffff;
    border: 1px solid var(--accent-border);
    border-radius: 6px;
    padding: 5px 6px;
    text-align: center;
  }}
  .kpi-label {{
    font-size: 6.2pt;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #64748b;
    font-weight: 700;
  }}
  .kpi-val {{
    font-size: 10pt;
    font-weight: 900;
    color: var(--accent-dark);
  }}
  .golden-box {{
    background: linear-gradient(135deg, #0f172a, #1e293b);
    color: #f8fafc;
    border-left: 5px solid var(--accent);
    border-radius: 6px;
    padding: 9px 11px;
    margin-bottom: 10px;
    break-inside: avoid;
  }}
  .golden-title {{
    font-size: 8.6pt;
    font-weight: 800;
    color: #fbbf24;
    margin-bottom: 3px;
  }}
  .golden-body {{
    font-size: 7.8pt;
    color: #e2e8f0;
  }}
  .block-title {{
    font-size: 10pt;
    font-weight: 900;
    color: var(--accent-dark);
    border-bottom: 2px solid var(--accent-border);
    padding-bottom: 2px;
    margin: 9px 0 5px 0;
    break-after: avoid;
  }}
  .playbook-grid, .phases-grid, .mistakes-grid, .list-grid, .card-grid {{
    display: grid;
    gap: 6px;
  }}
  .pb-card, .phase-card, .combo-card, .mistake-card, .list-box, .card-entry {{
    border: 1px solid #e2e8f0;
    border-radius: 6px;
    padding: 6px 8px;
    background: #ffffff;
    break-inside: avoid;
  }}
  .pb-first {{ border-top: 3.5px solid #0284c7; background: #f8fcff; }}
  .pb-second {{ border-top: 3.5px solid #d97706; background: #fffdf7; }}
  .pb-rescue {{ border-top: 3.5px solid #7c3aed; background: #fcfaff; }}
  .pb-head {{
    display: flex;
    align-items: center;
    gap: 5px;
    margin-bottom: 4px;
    flex-wrap: wrap;
  }}
  .pb-badge {{
    font-size: 6pt;
    font-weight: 900;
    padding: 1.5px 5px;
    border-radius: 4px;
    color: #ffffff;
    background: #0f172a;
    letter-spacing: 0.06em;
  }}
  .pb-first .pb-badge {{ background: #0369a1; }}
  .pb-second .pb-badge {{ background: #b45309; }}
  .pb-rescue .pb-badge {{ background: #6d28d9; }}
  .pb-title {{
    font-weight: 800;
    font-size: 7.8pt;
    color: #0f172a;
  }}
  .pb-card ul, .phase-card ul, .list-box ul, .ref-callout ul {{
    margin: 0;
    padding-left: 14px;
  }}
  .pb-card li, .phase-card li, .ref-callout li {{
    margin-bottom: 2.5px;
    font-size: 7.4pt;
    color: #1e293b;
  }}
  .ref-callout {{
    background: var(--accent-bg);
    border: 1px solid var(--accent-border);
    border-left: 4px solid var(--accent);
    border-radius: 6px;
    padding: 7px 9px;
    margin-bottom: 7px;
    break-inside: avoid;
  }}
  .ref-callout-title {{
    font-size: 8pt;
    font-weight: 800;
    color: var(--accent-dark);
    margin-bottom: 3px;
  }}
  .ref-table, .side-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.3pt;
    margin-bottom: 8px;
  }}
  .ref-table th, .side-table th {{
    background: var(--accent-dark);
    color: #ffffff;
    text-align: left;
    padding: 5px 6px;
    font-weight: 700;
  }}
  .ref-table td, .side-table td {{
    border: 1px solid #cbd5e1;
    padding: 4.5px 6px;
    vertical-align: top;
  }}
  .ref-table tr:nth-child(even), .side-table tr:nth-child(even) {{
    background: #f8fafc;
  }}
  .ref-table tr, .side-table tr {{
    break-inside: avoid;
  }}
  .phase-num {{
    font-size: 6pt;
    font-weight: 900;
    letter-spacing: 0.1em;
    color: var(--accent-dark);
    margin-bottom: 1px;
  }}
  .phase-title {{
    font-weight: 800;
    font-size: 8pt;
    color: #0f172a;
    margin-bottom: 4px;
  }}
  .combo-card {{
    margin-bottom: 6px;
    border-left: 4px solid var(--accent);
  }}
  .combo-head {{
    font-weight: 800;
    font-size: 8.4pt;
    color: #0f172a;
    margin-bottom: 3px;
  }}
  .combo-req, .combo-res {{
    font-size: 7.4pt;
    color: #334155;
    margin: 3px 0;
  }}
  .tag-req, .tag-res {{
    display: inline-block;
    font-size: 5.8pt;
    font-weight: 900;
    padding: 1px 5px;
    border-radius: 4px;
    margin-right: 4px;
    letter-spacing: 0.06em;
    vertical-align: middle;
  }}
  .tag-req {{ background: #e2e8f0; color: #334155; }}
  .tag-res {{ background: #d1fae5; color: #065f46; }}
  .combo-steps {{
    list-style: none;
    margin: 4px 0;
    padding-left: 0;
  }}
  .combo-steps li {{
    display: flex;
    align-items: flex-start;
    gap: 5px;
    font-size: 7.4pt;
    margin-bottom: 2.5px;
    color: #1e293b;
  }}
  .step-dot {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 13px;
    height: 13px;
    min-width: 13px;
    border-radius: 99px;
    background: var(--accent-dark);
    color: #ffffff;
    font-size: 6.2pt;
    font-weight: 800;
    margin-top: 1px;
  }}
  .mistake-bad {{
    font-weight: 800;
    color: #b91c1c;
    font-size: 7.6pt;
    margin-bottom: 2.5px;
  }}
  .mistake-fix {{
    font-size: 7.4pt;
    color: #1e293b;
  }}
  .mistake-fix strong {{ color: #047857; }}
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
    font-size: 7.2pt;
  }}
  .list-box li {{
    margin-bottom: 2px;
    display: flex;
    align-items: baseline;
    gap: 4px;
    flex-wrap: nowrap;
  }}
  .l-name {{
    flex: 1;
    min-width: 0;
  }}
  .qty {{
    display: inline-block;
    min-width: 16px;
    flex-shrink: 0;
    font-weight: 800;
    color: var(--accent-dark);
  }}
  .sec-head {{
    color: #ffffff;
    font-size: 8.8pt;
    padding: 4.5px 9px;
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
    font-size: 6pt;
    font-weight: 700;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 1px 4px;
    color: #334155;
    white-space: nowrap;
  }}
  .lang-badge {{
    font-size: 5.8pt;
    font-weight: 800;
    border-radius: 4px;
    padding: 0.5px 4px;
    border: 1px solid #cbd5e1;
    background: #f8fafc;
    color: #334155;
    white-space: nowrap;
  }}
  .lang-fr {{ background: #e0e7ff; border-color: #818cf8; color: #3730a3; }}
  .lang-es {{ background: #fef3c7; border-color: #f59e0b; color: #92400e; }}
  .lang-en {{ background: #e0f2fe; border-color: #38bdf8; color: #075985; }}
  .prestado-badge {{ background: #fef3c7; border-color: #d97706; color: #92400e; }}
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
    padding: 3.5px 6px;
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
    <div class="cover-kicker">Duelist Deckbook Pro · Manual Táctico Actualizado (Dic 2026)</div>
    <h1 class="cover-title">Guía Maestra de Juego</h1>
    <p class="cover-sub">Guía completa de tus <strong>2 versiones de Lightsworn Twilight Edison</strong> (V1 Actual <code>40+8+15</code> y V2 EWC26 Adaptada <code>40+9+15 · 0 Faltantes</code>) más tu mazo <strong>Ice Barrier / AGUA</strong> (<code>40+15+15</code>) — con apertura T1/T2, plan de rescate, tablas de Sincronías, combos, matriz de Side Deck y enciclopedia carta por carta con etiquetas <code>PRESTADO</code>, idioma físico y rareza.</p>
    {cover_cards}
    <div class="cover-guide-box">
      <strong>Cómo usar este manual en mesa:</strong> Antes de cada ronda revisa las secciones <strong>1 (Apertura T1/T2)</strong> y <strong>2 (Tabla Maestra de Sincronías / Lock AGUA)</strong>; entre Duelo 1 y Duelo 2 consulta la <strong>Sección 6 (Side Deck)</strong>; y usa la <strong>Sección 8</strong> para confirmar efectos exactos en Español de tus cartas en Inglés o Francés (<code>FR</code>).
    </div>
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
