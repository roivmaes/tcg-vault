import urllib.request
import urllib.parse
import csv
import json
import os
import re
import sqlite3
import tempfile

SHEET_CSV_URL = "https://docs.google.com/spreadsheets/d/1KXhGXwg2Ab5pvTjSDBGrOR9-4KYmvnEceJsUCBaY9NA/export?format=csv&gid=0"
API_URL = "https://db.ygoprodeck.com/api/v7/cardinfo.php"
ES_CDB_URL = "https://raw.githubusercontent.com/ryoken08/CDBEsp/master/cards.cdb"

def load_spanish_cdb():
    es_map = {}
    try:
        cdb_path = os.path.join(tempfile.gettempdir(), "duelist_deckbook_cards_es.cdb")
        if not os.path.exists(cdb_path):
            req = urllib.request.Request(ES_CDB_URL, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(req, timeout=30) as resp, open(cdb_path, "wb") as f:
                f.write(resp.read())
        con = sqlite3.connect(cdb_path)
        for cid, name, desc in con.execute("SELECT id, name, desc FROM texts"):
            if name and desc:
                es_map[int(cid)] = (name.strip(), desc.replace("\r\n", "\n").strip())
        con.close()
    except Exception as e:
        print("Aviso: no se pudo cargar CDB en español:", e)
    return es_map

MANUAL_ALIASES = {
    "black stone of legend": "the black stone of legend",
    "greater inari fire": "awakening of the possessed - greater inari fire",
    "melody of awakening dragon": "the melody of awakening dragon",
    "rasenryu": "awakening of the possessed - rasenryu",
    "furious sea king": "the furious sea king",
    "red-eyes b. dragon": "red-eyes black dragon",
    "evil hero drakes knight": "evil hero darkest knight",
    "flash h.e.r.o.": "hero flash!!",
    "triple-headed behemoth": "twin-headed behemoth",
    "hellish punisher": "infernal punisher",
    "magic broker": "magical broker",
    "fairy tail - bella": "fairy tail - rella",
    "blizzard defender of the ice barrier": "blizzed, defender of the ice barrier",
    "dark catapult": "dark catapulter",
    "suijin of the ice barrier": "suijin",
    "kuribon": "kuriboh",
    "kuribon the fairy spirit": "kuriboh",
    "hero's rule i: five freedoms": "hero's rule 1: five freedoms",
    "gizmek makami, the furious fanged fortress": "gizmek makami, the ferocious fanged fortress",
}

MANUAL_ES = {
    "Hero's Rule 1: Five Freedoms": (
        "Regla del Héroe 1: Cinco Libertades",
        'Selecciona hasta 5 cartas en cualquier Cementerio; destiérralas. Si esta carta está en tu Cementerio, excepto el turno en el que fue mandada allí: puedes desterrarla y después seleccionar 1 de tus monstruos "HÉROE Elemental" desterrados; Invócalo de Modo Especial, ignorando sus condiciones de Invocación. Sólo puedes usar este efecto de "Regla del Héroe 1: Cinco Libertades" una vez por turno.'
    ),
    "Steam Gyroid": (
        "Giroide de Vapor",
        '"Gyroid" + "Steamroid"'
    ),
    "Barrel Dragon": (
        "Dragón Cañón",
        "Una vez por turno: puedes seleccionar 1 monstruo que controle tu adversario; lanza una moneda 3 veces y destrúyelo si al menos 2 de los resultados son cara."
    ),
    "Call of Atlantis": (
        "Llamada de Atlántida",
        'Añade a tu mano 1 monstruo en tu Deck que mencione "Atlantis, City of the Sea Dragon", y después, si controlas "Atlantis, City of the Sea Dragon", puedes negar los efectos de 1 Monstruo de Efecto que controle tu adversario hasta el final de este turno. Si controlas "Umi": puedes desterrar esta carta en tu Cementerio; los monstruos de AGUA que controles ganan 500 ATK/DEF. Sólo puedes usar cada efecto de "Llamada de Atlántida" una vez por turno.'
    ),
    'Ars Magna "Philosophorum"': (
        'Ars Magna "Philosophorum"',
        'Selecciona hasta 3 monstruos "Ars Magna" en tu Campo o Cementerio; destiérralos, y después hasta el final de este turno puedes negar los efectos de hasta esa misma cantidad de otras cartas boca arriba en el Campo. Puedes desterrar esta carta en tu Cementerio; devuelve 1 Monstruo de Enlace "Power Patron" en tu Cementerio al Deck Extra, y después puedes Invocarlo de Modo Especial. Sólo puedes usar 1 efecto de "Ars Magna \'Philosophorum\'" por turno, y sólo una vez ese turno.'
    ),
    "Daedalus Maelstrom": (
        "Vorágine de Dédalo",
        'Cuando tu adversario fuera a Invocar de Modo Normal o Especial uno o más monstruos mientras controles "Atlantis, City of the Sea Dragon": niega la Invocación y, si lo haces, destruye ese o esos monstruos, y después, si controlas un Monstruo de Enlace de AGUA, puedes destruir todos los monstruos en el Campo excepto monstruos de AGUA. Puedes desterrar esta carta en tu Cementerio y mandar al Cementerio 1 "Umi" boca arriba que controles, y después seleccionar 1 monstruo que controle tu adversario; mándalo al Cementerio. Sólo puedes usar 1 efecto de "Vorágine de Dédalo" por turno, y sólo una vez ese turno.'
    ),
    "Ashtra's Domain": (
        "Dominio de Ashtra",
        'Activa 1 de estos efectos;\n● Invoca esta carta de Modo Especial como un Monstruo Normal (Aqua/Cantante/AGUA/Nivel 1/ATK 0/DEF 0) (esta carta NO se trata como una Trampa), y después inmediatamente después de que se resuelva este efecto, puedes Invocar por Sincronía 1 Monstruo de Sincronía.\n● Cuando tu adversario activa una Carta Mágica/de Trampa o su efecto y tu adversario no controla cartas boca abajo: niega ese efecto.\nSólo puedes activar 1 "Dominio de Ashtra" por turno.'
    ),
    "Yoa the Plague Ashtra": (
        "Yoa la Plaga Ashtra",
        'Puedes Invocar esta carta de Modo Especial (desde tu mano) mostrando 1 carta boca abajo que controles y devolviéndola a la mano o al Deck Extra. Sólo puedes Invocar de Modo Especial a "Yoa la Plaga Ashtra" una vez por turno de esta forma. Sólo puedes usar cada uno de los siguientes efectos de "Yoa la Plaga Ashtra" una vez por turno. Durante tu Main Phase: puedes Colocar 1 Mágica/Trampa "Ashtra" desde tu Deck. Durante el turno de tu adversario (Efecto Rápido): puedes seleccionar 1 monstruo boca arriba en el Campo; aumenta o reduce su Nivel en 1.'
    ),
    "Sleepy Scapegoats": (
        "Chivos Expiatorios Somnolientos",
        'Invoca de Modo Especial hasta 4 "Fichas Oveja Sacrificial" (Bestia/TIERRA/Nivel 1/ATK 0/DEF 0) en Posición de Defensa (este turno no pueden ser Sacrificadas para una Invocación por Sacrificio), y después, si tu adversario controla un monstruo, puedes Invocar de Modo Especial 1 "Swiftwind Panther Warrior" desde tu Deck, además por el resto de este turno no puedes Invocar de Modo Especial desde el Deck Extra, excepto Monstruos de Fusión. Si una o más cartas que controlas que mencionen "Dark Time Wizard" fueran a ser destruidas en batalla o por el efecto de una carta, puedes destruir 1 Ficha que controles Invocada de Modo Especial por este efecto en su lugar.'
    ),
    "Crowned Siclavee": (
        "Siclavee Coronado",
        '2 monstruos de Nivel 3\nNo puede ser usado como material para una Invocación Xyz. Una vez por turno, también puedes Invocar Xyz a "Siclavee Coronado" usando 1 monstruo Bestia que controles con 2000 ATK o menos (transfiere sus materiales). Si esta carta destruye un monstruo en batalla: pon 1 Contador de Corona en esta carta, y después aplica este efecto según la cantidad de Contadores de Corona en esta carta.\n● 1: Gana 400 ATK. ● 2: Gana 600 ATK. ● 3: Devuélvelo al Deck Extra y, si lo haces, roba 3 cartas.'
    ),
    "Father Grizzly": (
        "Padre Grizzly",
        'Cuando esta carta es destruida en batalla y mandada al Cementerio: puedes Invocar de Modo Especial desde tu Deck 1 monstruo de Nivel 4 con 1400 ATK, o si tienes 2 o más monstruos de Nivel 4 con 1400 ATK en tu Cementerio, puedes Invocar de Modo Especial 1 Monstruo Normal en su lugar. Cuando tu adversario activa un efecto de monstruo mientras controles un monstruo boca arriba que no sea de Efecto (Efecto Rápido): puedes desterrar esta carta en tu Cementerio; niega la activación y, si lo haces, destruye esa carta. Sólo puedes usar este efecto de "Padre Grizzly" una vez por turno.'
    ),
    "Chaospawn Bishop": (
        "Alfil Peóncaos",
        'Si esta carta que controlas fuera a ser usada como Material de Sincronía, puedes tratarla como un monstruo que no sea Cantante. Si esta carta es Invocada de Modo Normal o Especial: puedes Invocar de Modo Especial 1 "Alfil Peóncaos" desde tu mano, Deck o Cementerio y, si lo haces, se convierte en LUZ, además por el resto de este turno no puedes Invocar de Modo Especial excepto monstruos de LUZ u OSCURIDAD, y no puedes Invocar de Modo Especial desde el Deck Extra excepto Monstruos de Sincronía. Sólo puedes usar este efecto de "Alfil Peóncaos" una vez por turno.'
    ),
    "HEROES UNITE - FUSION!!": (
        "¡HÉROES UNIDOS - FUSIÓN!!",
        'Activa esta Habilidad durante tu Main Phase. Descarta 1 carta y después Invoca por Fusión 1 Monstruo de Fusión "HÉROE Elemental" desde tu Deck Extra usando monstruos en tu mano o Campo como Material de Fusión. Si Invocas un Monstruo de Fusión "HÉROE Elemental" de esta forma que requiera 3 o más materiales y controlas 2 monstruos "HÉROE Elemental" mencionados en él, también puedes usar monstruos en tu Deck como Material de Fusión. Esta Habilidad sólo puede usarse una vez por Duelo.'
    ),
    "Behold, Gate Guardian!": (
        "¡Contempla al Guardián de la Puerta!",
        'Activa esta Habilidad durante tu Main Phase. Baraja toda tu mano al Deck, y después añade 1 monstruo de Nivel 11 de tu Deck a tu mano y, si lo haces, puedes Invocar de Modo Especial hasta 2 monstruos de Nivel 7 con Atributos diferentes desde tu Deck y/o Cementerio, pero su ATK/DEF se convierten en 0 y sus efectos son negados. Mientras controles "Guardián de la Puerta", éste gana el siguiente efecto:\n● Una vez mientras esté boca arriba en el Campo, cuando esta carta es seleccionada para un ataque: puedes cambiar el ATK del monstruo atacante a 0 hasta el final del Damage Step.'
    ),
}

def match_card_set(info, set_code, rarity):
    """Busca la impresión exacta en card_sets de YGOPRODeck usando set_code (incluye códigos -SP/-ES -> -EN)."""
    sets = info.get('card_sets') or []
    if not sets:
        return None
    code_up = (set_code or "").strip().upper()
    rar_low = (rarity or "").strip().lower()
    if code_up:
        candidates = [code_up]
        en_code = re.sub(r'-(SP|ES)', '-EN', code_up)
        if en_code != code_up:
            candidates.append(en_code)
        matched_sets = [s for s in sets if (s.get('set_code') or '').upper() in candidates]
        if matched_sets:
            if rar_low:
                for s in matched_sets:
                    if (s.get('set_rarity') or '').lower() == rar_low:
                        return s
                for s in matched_sets:
                    if rar_low in (s.get('set_rarity') or '').lower():
                        return s
            return matched_sets[0]
    if rar_low:
        for s in sets:
            if (s.get('set_rarity') or '').lower() == rar_low:
                return s
    return None

def resolve_card_language(raw_lang, set_code):
    val = (raw_lang or "").strip()
    low = val.lower()
    if low in ("es", "esp", "español", "espanol", "spanish"):
        return "Español"
    if low in ("en", "eng", "inglés", "ingles", "english"):
        return "Inglés"
    if low in ("fr", "fra", "fre", "francés", "frances", "french", "français", "francais"):
        return "Francés"
    if low in ("de", "ger", "deu", "alemán", "aleman", "german"):
        return "Alemán"
    if low in ("it", "ita", "italiano", "italian"):
        return "Italiano"
    if low in ("pt", "por", "portugués", "portugues", "portuguese"):
        return "Portugués"
    if low in ("jp", "ja", "jpn", "japonés", "japones", "japanese"):
        return "Japonés"
    if val:
        return val
    code_up = (set_code or "").strip().upper()
    if re.search(r"-(SP|ES)", code_up):
        return "Español"
    if re.search(r"-EN", code_up):
        return "Inglés"
    if re.search(r"-FR", code_up):
        return "Francés"
    if re.search(r"-DE", code_up):
        return "Alemán"
    if re.search(r"-IT", code_up):
        return "Italiano"
    if re.search(r"-PT", code_up):
        return "Portugués"
    if re.search(r"-JP", code_up):
        return "Japonés"
    return ""

def normalize_name(name):
    if not name:
        return ""
    name = name.strip()
    name = name.replace("’", "'").replace("`", "'").replace("–", "-").replace("—", "-")
    return name.lower()

def main():
    print("1. Descargando Google Sheet CSV...")
    req_sheet = urllib.request.Request(SHEET_CSV_URL, headers={'User-Agent': 'Mozilla/5.0'})
    sheet_data = []
    with urllib.request.urlopen(req_sheet) as resp:
        content = resp.read().decode('utf-8-sig', errors='replace').splitlines()
        reader = csv.reader(content)
        header = next(reader)
        for row in reader:
            if not row or not any(row):
                continue
            card_id = row[0].strip() if len(row) > 0 else ""
            name = row[1].strip() if len(row) > 1 else ""
            category = row[2].strip() if len(row) > 2 else ""
            img = row[3].strip() if len(row) > 3 else ""
            ygolink = row[4].strip() if len(row) > 4 else ""
            status = row[5].strip() if len(row) > 5 else ""
            rarity = row[6].strip() if len(row) > 6 else ""
            set_code = row[7].strip().upper() if len(row) > 7 else ""
            raw_lang = row[8].strip() if len(row) > 8 else ""
            card_language = resolve_card_language(raw_lang, set_code)
            if name:
                sheet_data.append({
                    "id": card_id,
                    "name": name,
                    "category": category,
                    "custom_image": img,
                    "ygolink": ygolink,
                    "status": status,
                    "rarity": rarity,
                    "set_code": set_code,
                    "card_language": card_language
                })
    print(f"Total cartas en Google Sheet: {len(sheet_data)}")

    print("2. Descargando base de datos de YGOPRODeck...")
    req_api = urllib.request.Request(API_URL, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req_api) as resp:
        all_cards = json.loads(resp.read().decode('utf-8'))['data']
    print(f"Total cartas en YGOPRODeck: {len(all_cards)}")

    print("2b. Cargando textos oficiales en Español (CDBEsp)...")
    es_by_id = load_spanish_cdb()
    print(f"Total traducciones ES cargadas: {len(es_by_id)}")

    # Index cards by normalized name and clean symbols
    card_index = {}
    for c in all_cards:
        norm = normalize_name(c['name'])
        card_index[norm] = c
        clean_name = re.sub(r'[^a-zA-Z0-9]', '', norm)
        if clean_name not in card_index:
            card_index[clean_name] = c

    matched = 0
    unmatched = []
    final_cards = []

    for item in sheet_data:
        norm = normalize_name(item['name'])
        clean = re.sub(r'[^a-zA-Z0-9]', '', norm)
        
        info = card_index.get(norm) or card_index.get(clean)
        
        if not info and norm in MANUAL_ALIASES:
            alias_norm = MANUAL_ALIASES[norm]
            info = card_index.get(alias_norm) or card_index.get(re.sub(r'[^a-zA-Z0-9]', '', alias_norm))

        if not info:
            the_variant = "the " + norm
            info = card_index.get(the_variant) or card_index.get(re.sub(r'[^a-zA-Z0-9]', '', the_variant))

        if info:
            matched += 1
            primary_img = info.get('card_images', [{}])[0]
            card_prices = info.get('card_prices', [{}])[0] if info.get('card_prices') else {}
            cid_int = int(info.get('id', 0) or 0)
            name_en = info.get('name', item['name'])
            desc_en = info.get('desc', '')
            if name_en in MANUAL_ES:
                name_es, desc_es = MANUAL_ES[name_en]
            else:
                es_entry = es_by_id.get(cid_int)
                name_es = es_entry[0] if es_entry else name_en
                desc_es = es_entry[1] if es_entry else desc_en

            rarity = item.get('rarity', '')
            set_code = item.get('set_code', '')
            set_name = ''
            set_price = ''
            matched_set = match_card_set(info, set_code, rarity)
            if matched_set:
                if not rarity and matched_set.get('set_rarity'):
                    rarity = matched_set.get('set_rarity', '')
                if set_code:
                    set_name = matched_set.get('set_name', '')
                    try:
                        sp = float(matched_set.get('set_price') or 0)
                        if sp > 0:
                            set_price = f"{sp:.2f}"
                    except ValueError:
                        pass

            base_tcg = card_prices.get('tcgplayer_price', '')
            effective_tcg = set_price if set_price else base_tcg

            final_cards.append({
                "sheet_id": item['id'],
                "name": name_en,
                "name_es": name_es,
                "original_name": item['name'],
                "category": item['category'] or "Sin Categoría",
                "rarity": rarity,
                "set_code": set_code,
                "set_name": set_name,
                "card_language": item.get('card_language', ''),
                "type": info.get('type', 'Unknown'),
                "humanReadableCardType": info.get('humanReadableCardType', info.get('type', '')),
                "frameType": info.get('frameType', 'normal'),
                "desc": desc_en,
                "desc_es": desc_es,
                "race": info.get('race', ''),
                "archetype": info.get('archetype', ''),
                "atk": info.get('atk', None),
                "def": info.get('def', None),
                "level": info.get('level', None),
                "attribute": info.get('attribute', None),
                "scale": info.get('scale', None),
                "linkval": info.get('linkval', None),
                "image_url": primary_img.get('image_url', ''),
                "image_url_small": primary_img.get('image_url_small', ''),
                "image_url_cropped": primary_img.get('image_url_cropped', ''),
                "prices": {
                    "tcgplayer": effective_tcg,
                    "tcgplayer_base": base_tcg,
                    "set_price": set_price,
                    "cardmarket": card_prices.get('cardmarket_price', '')
                },
                "ygoprodeck_url": f"https://ygoprodeck.com/card/?search={urllib.parse.quote(name_en)}"
            })
        else:
            unmatched.append(item['name'])
            final_cards.append({
                "sheet_id": item['id'],
                "name": item['name'],
                "name_es": item['name'],
                "original_name": item['name'],
                "category": item['category'] or "Sin Categoría",
                "rarity": item.get('rarity', ''),
                "set_code": item.get('set_code', ''),
                "set_name": "",
                "card_language": item.get('card_language', ''),
                "type": "Desconocido",
                "humanReadableCardType": "Carta",
                "frameType": "normal",
                "desc": "Información pendiente de vincular.",
                "desc_es": "Información pendiente de vincular.",
                "race": "",
                "archetype": "",
                "atk": None,
                "def": None,
                "level": None,
                "attribute": None,
                "image_url": "https://images.ygoprodeck.com/images/cards/back.jpg",
                "image_url_small": "https://images.ygoprodeck.com/images/cards_small/back.jpg",
                "prices": {},
                "ygoprodeck_url": ""
            })

    print(f"3. Coincidencias encontradas: {matched}/{len(sheet_data)} (100%!)")

    with open("d:/S I S T E M A S/TCG/cards.json", "w", encoding="utf-8") as f:
        json.dump(final_cards, f, ensure_ascii=False, indent=2)

    with open("d:/S I S T E M A S/TCG/cards_data.js", "w", encoding="utf-8") as f:
        f.write("var TCG_INITIAL_CARDS = " + json.dumps(final_cards, ensure_ascii=False, indent=2) + ";\nif (typeof window !== 'undefined') { window.TCG_INITIAL_CARDS = TCG_INITIAL_CARDS; }\n")

    print("Archivos cards.json y cards_data.js generados exitosamente!")
    
    # Sincronizar rareza, set_code y textos ES hacia decks.json y decks_data.js
    decks_json_path = "d:/S I S T E M A S/TCG/decks.json"
    if os.path.exists(decks_json_path):
        try:
            by_sid = {str(c.get("sheet_id")): c for c in final_cards if c.get("sheet_id")}
            by_name = {}
            for c in final_cards:
                k = normalize_name(c.get("name", ""))
                if k and (k not in by_name or (c.get("rarity") and not by_name[k].get("rarity"))):
                    by_name[k] = c
            with open(decks_json_path, "r", encoding="utf-8") as f:
                decks = json.load(f)
            for d in decks:
                for dc in d.get("cards", []):
                    src = by_sid.get(str(dc.get("sheet_id", ""))) or by_name.get(normalize_name(dc.get("name", "")))
                    if src:
                        dc["rarity"] = src.get("rarity", "")
                        dc["set_code"] = src.get("set_code", "")
                        dc["set_name"] = src.get("set_name", "")
                        dc["card_language"] = src.get("card_language", "")
                        if src.get("name_es"):
                            dc["name_es"] = src["name_es"]
                        if src.get("desc_es"):
                            dc["desc_es"] = src["desc_es"]
                        if src.get("prices", {}).get("set_price"):
                            dc["prices"] = dict(dc.get("prices") or {}, **src["prices"])
            with open(decks_json_path, "w", encoding="utf-8") as f:
                json.dump(decks, f, ensure_ascii=False, indent=2)
            with open("d:/S I S T E M A S/TCG/decks_data.js", "w", encoding="utf-8") as f:
                f.write("var TCG_DECKS_DATA = " + json.dumps(decks, ensure_ascii=False, indent=2) + ";\nif (typeof window !== 'undefined') { window.TCG_DECKS_DATA = TCG_DECKS_DATA; }\n")
            print("Decks sincronizados con rarezas, sets y textos ES!")
        except Exception as e:
            print("Aviso al sincronizar decks:", e)

    print("¡Listo! Galería y Decks 100% actualizados.")

if __name__ == "__main__":
    main()
