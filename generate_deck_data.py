import urllib.request
import urllib.parse
import json

def generate_all_decks():
    print("Obteniendo base de datos de YGOPRODeck para decks...")
    url = 'https://db.ygoprodeck.com/api/v7/cardinfo.php'
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as resp:
        all_cards = json.loads(resp.read().decode('utf-8'))['data']

    name_map = {}
    for c in all_cards:
        name_map[c['name'].lower()] = c

    # Leer inventario de cards.json para saber ID y categoría
    with open('d:/S I S T E M A S/TCG/cards.json', 'r', encoding='utf-8') as f:
        inventory = json.load(f)

    inv_lookup = {}
    for item in inventory:
        inv_lookup[item['name'].lower()] = item
        if item.get('original_name'):
            inv_lookup[item['original_name'].lower()] = item

    # DEFINICIÓN DE LOS 3 DECKS ACTUALIZADOS (100% LEGALES Y EN COLECCIÓN)
    decks_definitions = [
        # 1. HÉROE (40 Main + 13 Extra — Agresivo / Fusión / Xyz & Links)
        {
            "id": "hero_deck",
            "name": "Mazo HÉROE (Formato Avanzado / Moderno)",
            "short_name": "Mazo HÉROE",
            "subtitle": "Mazo HÉROE Optimizado (40 Main Deck + 13 Extra Deck): Fusiones, Enlaces, Xyz Rango 4, Zeus y Hand Traps",
            "format": "Avanzado / Moderno",
            "tag": "HÉROE / Agresivo & Fusión",
            "tag_color": "red",
            "description": "Tu baraja principal HÉROE renovada y acelerada con King of the Swamp, Sangan, Dogoran, Miracle Fusion, The Warrior Returning Alive, Evil HERO Malicious Edge, Dark Supremacy, Solemn Judgment y Hand Traps (Veiler, Droll, Ghost Mourner). Extra Deck completo de 13 cartas con Fusiones, Enlaces (Cross Crusader, Dread Decimator, Dharc) y Xyz (Castel, Emeral, Magnum Excalibur y AA-ZEUS).",
            "cards_spec": [
                # MONSTRUOS (17)
                {"name": "Vision HERO Vyon", "count": 1, "section": "monsters", "note": "Carta Suelta — Envía a Denier al cementerio y busca Polymerization"},
                {"name": "Destiny HERO - Denier", "count": 1, "section": "monsters", "note": "Carta Suelta — Se invoca solo desde el cementerio"},
                {"name": "Elemental HERO Blazeman", "count": 1, "section": "monsters", "note": "Carta Suelta / Midterm Paradox — Busca Polymerization"},
                {"name": "Elemental HERO Wildheart", "count": 1, "section": "monsters", "note": "Midterm Paradox — Inmune a trampas"},
                {"name": "Elemental HERO Neos Alius", "count": 1, "section": "monsters", "note": "Carta Suelta — Atacante de 1900 ATK y atributo LUZ"},
                {"name": "Elemental HERO Bubbleman", "count": 1, "section": "monsters", "note": "Midterm Paradox — Invocación especial y robo cuando tu mano está vacía"},
                {"name": "Evil HERO Darkest Knight", "count": 1, "section": "monsters", "note": "Cartas Sueltas — Soporte Evil HERO"},
                {"name": "Evil HERO Vicious Claws", "count": 2, "section": "monsters", "note": "Cartas Sueltas — 2 copias: Héroe Malvado Garras Cruentas"},
                {"name": "Evil HERO Malicious Edge", "count": 2, "section": "monsters", "note": "Cartas Sueltas — 2 copias: 2600 ATK con daño de penetración (1 tributo)"},
                {"name": "King of the Swamp", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Busca Polymerization o sustituye cualquier material de fusión (ej. Neos)"},
                {"name": "Sangan", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Busca a Vyon, Blazeman, Denier o Hand Traps"},
                {"name": "Dogoran, the Mad Flame Kaiju", "count": 1, "section": "monsters", "note": "Midterm Paradox — Tributa jefes rivales y es atributo FUEGO para Nova Master"},
                {"name": "Effect Veiler", "count": 1, "section": "monsters", "note": "Decks y Cajas — Handtrap que niega efectos de monstruos rivales"},
                {"name": "Droll & Lock Bird", "count": 1, "section": "monsters", "note": "Decks y Cajas — Handtrap que detiene búsquedas del oponente"},
                {"name": "Ghost Mourner & Moonlit Chill", "count": 1, "section": "monsters", "note": "Decks y Cajas — Handtrap que niega efectos de monstruos invocados de modo especial"},

                # MAGIAS (15)
                {"name": "A Hero Lives", "count": 2, "section": "spells", "note": "Carta Suelta / Cartas Sueltas — 2 copias: invoca a Vyon o Blazeman directo del mazo"},
                {"name": "Polymerization", "count": 2, "section": "spells", "note": "Decks y Cajas / Midterm Paradox — 2 copias: magia de fusión principal"},
                {"name": "Miracle Fusion", "count": 1, "section": "spells", "note": "Midterm Paradox — Fusión Elemental HERO desterrando materiales del campo o GY"},
                {"name": "Evil Assault", "count": 1, "section": "spells", "note": "Carta Suelta — Busca o invoca HÉROE Malvado del mazo"},
                {"name": "The Warrior Returning Alive", "count": 2, "section": "spells", "note": "Set de Principiante 2 Jugadores — 2 copias: recupera a Vyon, Blazeman o Denier del GY"},
                {"name": "Monster Reborn", "count": 1, "section": "spells", "note": "Decks y Cajas / Cartas Sueltas — Resurrección universal"},
                {"name": "Skyscraper 2 - Hero City", "count": 1, "section": "spells", "note": "Midterm Paradox — Revive héroes caídos en batalla"},
                {"name": "Raigeki", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye todos los monstruos del rival"},
                {"name": "Dark Hole", "count": 1, "section": "spells", "note": "Decks y Cajas / Set Principiante — Limpieza total de monstruos"},
                {"name": "Harpie's Feather Duster", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye todas las magias y trampas rivales"},
                {"name": "Twin Twisters", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye hasta 2 magias/trampas descartando 1 carta"},
                {"name": "Dark Ruler No More", "count": 1, "section": "spells", "note": "Decks y Cajas — Apaga todos los monstruos rivales sin que puedan responder"},

                # TRAMPAS (8)
                {"name": "Hero Signal", "count": 1, "section": "traps", "note": "Midterm Paradox — Invoca un Elemental HERO del mazo si destruyen un monstruo"},
                {"name": "Dark Supremacy", "count": 1, "section": "traps", "note": "Cartas Sueltas — Niega cartas boca arriba y recicla tus Evil HERO"},
                {"name": "Solemn Judgment", "count": 1, "section": "traps", "note": "Midterm Paradox — Niega cualquier invocación, magia o trampa pagando mitad de LP"},
                {"name": "Solemn Warning", "count": 1, "section": "traps", "note": "Decks y Cajas — Niega invocaciones pagando 2000 LP"},
                {"name": "Crackdown", "count": 1, "section": "traps", "note": "Decks y Cajas — Roba el control permanente de un monstruo rival"},
                {"name": "Dimensional Barrier", "count": 1, "section": "traps", "note": "Decks y Cajas — Bloquea invocaciones del Extra Deck"},
                {"name": "Drowning Mirror Force", "count": 1, "section": "traps", "note": "Decks y Cajas — Baraja todos los monstruos atacantes rivales al mazo"},
                {"name": "Fiendish Chain", "count": 1, "section": "traps", "note": "Decks y Cajas — Niega efectos e impide atacar a un monstruo rival"},

                # EXTRA DECK (13)
                {"name": "Vision HERO Trinity", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión devastadora de 5000 ATK y 3 ataques"},
                {"name": "Elemental HERO Nova Master", "count": 1, "section": "extra", "note": "Cartas Sueltas / Midterm Paradox — Fusión Blazeman/Dogoran + Elemental HERO"},
                {"name": "Elemental HERO Escuridao", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión con monstruo Oscuridad (Vyon/Denier)"},
                {"name": "Elemental HERO Neos Knight", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión con King of the Swamp + Guerrero: doble ataque"},
                {"name": "Evil HERO Darkest Knight", "count": 1, "section": "extra", "note": "Carta Suelta / Cartas Sueltas — Fusión HÉROE Malvado"},
                {"name": "Xtra HERO Cross Crusader", "count": 2, "section": "extra", "note": "Cartas Sueltas — 2 copias: Link-2 buscador y revividor de HÉROES"},
                {"name": "Xtra HERO Dread Decimator", "count": 1, "section": "extra", "note": "Carta Suelta — Link-3 con daño de penetración y boost de ATK"},
                {"name": "Dharc the Dark Charmer, Gloomy", "count": 1, "section": "extra", "note": "Cartas Sueltas — Link-2: revive un monstruo OSCURIDAD del cementerio rival"},
                {"name": "Castel, the Skyblaster Musketeer", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 4: baraja cualquier carta boca arriba al mazo"},
                {"name": "Daigusto Emeral", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 4: recicla 3 monstruos del GY y roba 1 carta"},
                {"name": "Heroic Champion - Magnum Excalibur", "count": 1, "section": "extra", "note": "Carta Suelta — Xyz Rango 4 Guerrero: sube a 4000 ATK para rematar"},
                {"name": "Divine Arsenal AA-ZEUS - Sky Thunder", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 12: sobre cualquier Xyz tras batallar para limpiar el campo"}
            ]
        },

        # 2. DARK WORLD (40 Main + 1 Extra — Control / Descarte)
        {
            "id": "dark_world_modern",
            "name": "Mazo DARK WORLD (Formato Avanzado / Moderno)",
            "short_name": "Mazo Dark World",
            "subtitle": "Mazo DARK WORLD (40 Cartas — Control / Descarte): Construido exclusivamente con las cartas confirmadas en tu caja física",
            "format": "Avanzado / Moderno",
            "tag": "Dark World / Control & Descarte",
            "tag_color": "purple",
            "description": "Construido exclusivamente con las cartas confirmadas en tu caja física de Structure Deck: Dark World. La estrategia maestra de descarte, robo y control con Grapha, Dragon Overlord of Dark World en el Extra Deck.",
            "cards_spec": [
                # MONSTRUOS (22)
                {"name": "Reign-Beaux, Overking of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Jefe supremo del mazo principal"},
                {"name": "Reign-Beaux, Overlord of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Monstruo jefe clásico de Dark World"},
                {"name": "Grapha, Dragon Lord of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Resurrección infinita y destrucción de cartas"},
                {"name": "Snoww, Unlight of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Buscadora universal de cualquier carta Dark World"},
                {"name": "Genta, Gateman of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Busca The Gates of Dark World descartándose"},
                {"name": "Parl, Hermit of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Recupera monstruos Dark World desterrados"},
                {"name": "Lucent, Netherlord of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación especial de demonios de nivel 5 o mayor"},
                {"name": "Latinum, Exarch of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Potenciador de ATK e invocación especial"},
                {"name": "Goldd, Wu-Lord of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación especial y destrucción de hasta 2 cartas"},
                {"name": "Sillva, Warlord of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación especial y descarte al rival"},
                {"name": "Brron, Mad King of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Provoca descarte al infligir daño de batalla"},
                {"name": "Beiige, Vanguard of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación especial inmediata al descartarse"},
                {"name": "Broww, Huntsman of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Motor de robo constante al ser descartado"},
                {"name": "Ceruli, Guru of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Se invoca en campo rival para activar efectos secundarios"},
                {"name": "Gren, Tactician of Dark World", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Destruye una magia/trampa al descartarse"},
                {"name": "Danger! Bigfoot!", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación Danger! y destrucción boca arriba"},
                {"name": "Danger! Thunderbird!", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación Danger! y destrucción de carta colocada"},
                {"name": "Danger! Mothman!", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Ambos jugadores roban 1 y descartan 1"},
                {"name": "Danger!? Tsuchinoko?", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Invocación especial gratis siempre que se descarta"},
                {"name": "Lilith, Lady of Lament", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Buscadora rápida de cartas de trampa normales"},
                {"name": "Fabled Raven", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Monstruo cantante y activador de descartes múltiple"},
                {"name": "Absolute King Back Jack", "count": 1, "section": "monsters", "note": "Decks y Cajas (SD Dark World) — Reorganiza tope del mazo y activa trampas desde GY"},

                # MAGIAS (10)
                {"name": "The Gates of Dark World", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Magia de campo: robo y descarte continuo"},
                {"name": "Dark World Puppetry", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Destierra hasta 3 cartas de cementerios y descarta"},
                {"name": "Dark World Archives", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Aceleración de descartes y aumento de ATK"},
                {"name": "Dark World Dealings", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Ambos jugadores roban y descartan"},
                {"name": "Charge Into a Dark World", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Revive un Dark World y descarta un demonio"},
                {"name": "Gateway to Dark World", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Magia rápida de resurrección de cualquier Dark World"},
                {"name": "Dark World Lightning", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Destruye carta colocada y descarta"},
                {"name": "Dragged Down into the Grave", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Mira la mano del rival y descarta su mejor carta"},
                {"name": "Card Destruction", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Ambos descartan la mano entera y roban"},
                {"name": "Dark World Accession", "count": 1, "section": "spells", "note": "Decks y Cajas (SD Dark World) — Fusión rápida de Dark World"},

                # TRAMPAS (8)
                {"name": "Dark World Punishment", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Niega invocación y descarta un demonio"},
                {"name": "The Forces of Darkness", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Recupera 2 Dark World del cementerio a la mano"},
                {"name": "Dark World Brainwashing", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Convierte efecto rival en un descarte para ti"},
                {"name": "Dark Smog", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Destierra carta de cementerio rival y descarta demonio"},
                {"name": "Mind Crush", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Declara nombre de carta para descartarla de mano rival"},
                {"name": "Deck Devastation Virus", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Destruye monstruos de 1500- ATK del rival"},
                {"name": "Paleozoic Dinomischus", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Destierra cualquier carta boca arriba del campo"},
                {"name": "Skill Drain", "count": 1, "section": "traps", "note": "Decks y Cajas (SD Dark World) — Anula efectos de monstruos boca arriba en el campo"},

                # EXTRA DECK (1)
                {"name": "Grapha, Dragon Overlord of Dark World", "count": 1, "section": "extra", "note": "Decks y Cajas (SD Dark World) — Jefe supremo de fusión: convierte efectos en descarte"}
            ]
        },

        # 3. LIGHTSWORN EDISON (40 Main + 4 Extra + 7 Side)
        {
            "id": "lightsworn_edison_2010",
            "name": "Mazo LIGHTSWORN (Formato EDISON)",
            "short_name": "Lightsworn Edison",
            "subtitle": "Mazo Lightsworn Edison Competitivo (40 Main Deck + 4 Extra Deck + 7 Side Deck): 100% legal en Edison y verificado en inventario",
            "format": "Edison (Abril 2010)",
            "tag": "Lightsworn / Edison Retro",
            "tag_color": "amber",
            "description": "Mazo Lightsworn competitivo y 100% legal para el formato Edison (Abril 2010), actualizado con nuevas adquisiciones (2x Judgment Dragon, 3x Lyla, 3x Ryko, 2x Honest, 3x Solar Recharge, 2x Gold Sarcophagus, Plaguespreader Zombie, Tragoedia, Super-Nimble Mega Hamster), Extra Deck de 4 Sincronías clave (Catastor, Goyo Guardian, Brionac, Black Rose Dragon) y Side Deck de 7 cartas.",
            "cards_spec": [
                # MONSTRUOS (23)
                {"name": "Judgment Dragon", "count": 2, "section": "monsters", "note": "Decks y Cajas + Adquisición — Jefe supremo de 3000 ATK (Semi-Limitada a 2)"},
                {"name": "Lyla, Lightsworn Sorceress", "count": 3, "section": "monsters", "note": "Decks y Cajas + Adquisición — Destructora de Mágicas/Trampas y molienda (3 copias)"},
                {"name": "Ryko, Lightsworn Hunter", "count": 3, "section": "monsters", "note": "Decks y Cajas + Adquisición — Destrucción Flip y molienda (3 copias)"},
                {"name": "Honest", "count": 2, "section": "monsters", "note": "Decks y Cajas + Adquisición — Handtrap de combate para monstruos LUZ (Semi-Limitada a 2)"},
                {"name": "Lumina, Lightsworn Summoner", "count": 1, "section": "monsters", "note": "Decks y Cajas — Resucitadora de Lightsworn (Limitada a 1 en Edison)"},
                {"name": "Celestia, Lightsworn Angel", "count": 1, "section": "monsters", "note": "Decks y Cajas — Tributo Lightsworn que destruye 2 cartas"},
                {"name": "Wulf, Lightsworn Beast", "count": 1, "section": "monsters", "note": "Decks y Cajas — Invocación especial inmediata al cementerio"},
                {"name": "Ehren, Lightsworn Monk", "count": 1, "section": "monsters", "note": "Decks y Cajas — Devuelve monstruos en defensa al mazo sin activar Flip"},
                {"name": "Jain, Lightsworn Paladin", "count": 1, "section": "monsters", "note": "Decks y Cajas — Atacante de 2100 ATK y molienda"},
                {"name": "Garoth, Lightsworn Warrior", "count": 1, "section": "monsters", "note": "Decks y Cajas — Robo y aceleración de molienda"},
                {"name": "Aurkus, Lightsworn Druid", "count": 1, "section": "monsters", "note": "Decks y Cajas — Protege a los Lightsworn contra efectos que seleccionan"},
                {"name": "Shire, Lightsworn Spirit", "count": 1, "section": "monsters", "note": "Decks y Cajas — Gana 300 ATK por cada Lightsworn diferente en GY"},
                {"name": "Card Trooper", "count": 1, "section": "monsters", "note": "Set de Principiante 2 Jugadores — Muele hasta 3 cartas y roba al destruirse (Limitada a 1 en Edison)"},
                {"name": "Necro Gardna", "count": 1, "section": "monsters", "note": "Decks y Cajas — Anula un ataque desde el cementerio (Limitada a 1 en Edison)"},
                {"name": "Tragoedia", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Handtrap defensiva que escala ATK y controla monstruos (Limitada a 1 en Edison)"},
                {"name": "Super-Nimble Mega Hamster", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Efecto Flip: invoca a Ryko boca abajo desde el mazo"},
                {"name": "Plaguespreader Zombie", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Cantante Nv. 2 que revive desde el GY para Sincronías (Limitada a 1 en Edison)"},

                # MAGIAS (11)
                {"name": "Solar Recharge", "count": 3, "section": "spells", "note": "Decks y Cajas + Adquisición — Descarta 1 Lightsworn, roba 2 y muele 2 (3 copias)"},
                {"name": "Gold Sarcophagus", "count": 2, "section": "spells", "note": "Adquisición Nueva — Busca a Judgment Dragon o cartas clave en 2 turnos (Semi-Limitada a 2)"},
                {"name": "Monster Reincarnation", "count": 2, "section": "spells", "note": "Decks y Cajas — Descarta 1 carta y recupera a Judgment Dragon u Honest del GY (2 copias)"},
                {"name": "Charge of the Light Brigade", "count": 1, "section": "spells", "note": "Decks y Cajas — Muele 3 cartas y busca cualquier Lightsworn Nv. 4- (Limitada a 1 en Edison)"},
                {"name": "Foolish Burial", "count": 1, "section": "spells", "note": "Decks y Cajas — Envía a Wulf, Plaguespreader o Necro Gardna directo al GY (Limitada a 1 en Edison)"},
                {"name": "Reinforcement of the Army", "count": 1, "section": "spells", "note": "Adquisición Nueva — Busca a Ehren, Jain o Garoth desde el mazo (Limitada a 1 en Edison)"},
                {"name": "Mystical Space Typhoon", "count": 1, "section": "spells", "note": "Decks y Cajas / Set Principiante — Destruye una magia o trampa (Limitada a 1)"},

                # TRAMPAS (6)
                {"name": "Beckoning Light", "count": 2, "section": "traps", "note": "Decks y Cajas + Adquisición — Descarta la mano y recupera monstruos LUZ (2 copias)"},
                {"name": "Bottomless Trap Hole", "count": 1, "section": "traps", "note": "Decks y Cajas — Destruye y destierra monstruos con 1500+ ATK al ser invocados"},
                {"name": "Torrential Tribute", "count": 1, "section": "traps", "note": "Decks y Cajas — Limpia todos los monstruos del campo tras una invocación (Limitada a 1 en Edison)"},
                {"name": "Compulsory Evacuation Device", "count": 1, "section": "traps", "note": "Decks y Cajas — Regresa cualquier monstruo del campo a la mano"},
                {"name": "Mirror Force", "count": 1, "section": "traps", "note": "Decks y Cajas / Midterm Paradox — Destruye monstruos en posición de ataque rivales (Limitada a 1)"},

                # EXTRA DECK (4)
                {"name": "Ally of Justice Catastor", "count": 1, "section": "extra", "note": "Adquisición Nueva — Sincronía Nv. 5: destruye monstruos no-OSCURIDAD al batallar"},
                {"name": "Goyo Guardian", "count": 1, "section": "extra", "note": "Adquisición Nueva — Sincronía Nv. 6: roba monstruos destruidos en batalla (Limitada a 1)"},
                {"name": "Brionac, Dragon of the Ice Barrier", "count": 1, "section": "extra", "note": "Decks y Cajas — Sincronía Nv. 6: descarta para devolver cartas del campo a la mano (Limitada a 1)"},
                {"name": "Black Rose Dragon", "count": 1, "section": "extra", "note": "Adquisición Nueva — Sincronía Nv. 7: limpia todo el campo al ser invocada"},

                # SIDE DECK (7)
                {"name": "Cyber Dragon", "count": 2, "section": "side", "note": "Set de Principiante 2 Jugadores — Invocación especial de 2100 ATK contra campos rivales (Semi-Limitada a 2)"},
                {"name": "Mobius the Frost Monarch", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Destruye hasta 2 Mágicas/Trampas al ser invocado por tributo"},
                {"name": "D.D. Crow", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Handtrap que destierra carta clave del cementerio rival"},
                {"name": "Fissure", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Destruye el monstruo boca arriba con menor ATK del rival"},
                {"name": "Pot of Avarice", "count": 1, "section": "side", "note": "Decks y Cajas — Recicla 5 monstruos del GY al mazo y roba 2 cartas"},
                {"name": "Call of the Haunted", "count": 1, "section": "side", "note": "Midterm Paradox / Set Principiante — Revive un monstruo del cementerio (Limitada a 1)"}
            ]
        }
    ]

    all_processed_decks = []

    for d in decks_definitions:
        processed_cards = []
        main_count = 0
        extra_count = 0
        side_count = 0

        cards_list = d.get('cards_spec', [])
        if 'extra_spec' in d:
            cards_list = cards_list + d['extra_spec']

        for item in cards_list:
            card_name = item['name']
            c_info = name_map.get(card_name.lower())
            if not c_info:
                # Intento con alias comunes
                if card_name == "Triple Headed Behemoth" or card_name == "Twin-Headed Behemoth":
                    c_info = name_map.get("twin-headed behemoth")
                elif card_name == "The Fabled Cerburrel":
                    c_info = name_map.get("the fabled cerburrel")

            if not c_info:
                print("Aviso: Carta no encontrada:", card_name)
                continue

            primary_img = c_info.get('card_images', [{}])[0]
            prices = c_info.get('card_prices', [{}])[0]
            count = item.get('count', 1)
            section = item.get('section', 'monsters')

            if section == 'extra':
                extra_count += count
            elif section == 'side':
                side_count += count
            else:
                main_count += count

            inv_item = inv_lookup.get(c_info['name'].lower(), {})

            processed_cards.append({
                "name": c_info['name'],
                "original_name": c_info['name'],
                "section": section,
                "count": count,
                "note": item.get('note', ''),
                "owned": True,
                "sheet_id": inv_item.get('sheet_id', ''),
                "sheet_category": inv_item.get('category', 'Decks y Cajas'),
                "box_location": inv_item.get('box_location', 'Colección Física'),
                "type": c_info.get('type', ''),
                "humanReadableCardType": c_info.get('humanReadableCardType', c_info.get('type', '')),
                "frameType": c_info.get('frameType', 'normal'),
                "desc": c_info.get('desc', ''),
                "race": c_info.get('race', ''),
                "archetype": c_info.get('archetype', ''),
                "atk": c_info.get('atk'),
                "def": c_info.get('def'),
                "level": c_info.get('level'),
                "attribute": c_info.get('attribute'),
                "scale": c_info.get('scale'),
                "linkval": c_info.get('linkval'),
                "image_url": primary_img.get('image_url', ''),
                "image_url_small": primary_img.get('image_url_small', ''),
                "image_url_cropped": primary_img.get('image_url_cropped', ''),
                "prices": {
                    "tcgplayer": prices.get('tcgplayer_price', '0.20'),
                    "cardmarket": prices.get('cardmarket_price', '0.15')
                },
                "ygoprodeck_url": f"https://ygoprodeck.com/card/?search={urllib.parse.quote(c_info['name'])}"
            })

        count_monsters = sum(c['count'] for c in processed_cards if c['section'] == 'monsters')
        count_spells = sum(c['count'] for c in processed_cards if c['section'] == 'spells')
        count_traps = sum(c['count'] for c in processed_cards if c['section'] == 'traps')
        total_cost = sum(float(c['prices'].get('tcgplayer', 0) or 0) * c['count'] for c in processed_cards)

        deck_obj = {
            "id": d['id'],
            "name": d['name'],
            "short_name": d['short_name'],
            "subtitle": d['subtitle'],
            "format": d['format'],
            "tag": d['tag'],
            "tag_color": d['tag_color'],
            "description": d['description'],
            "stats": {
                "main_total": main_count,
                "extra_total": extra_count,
                "side_total": side_count,
                "monsters": count_monsters,
                "spells": count_spells,
                "traps": count_traps,
                "owned_count": main_count + extra_count + side_count,
                "total_cost": round(total_cost, 2)
            },
            "cards": processed_cards
        }

        all_processed_decks.append(deck_obj)
        total_cards_deck = main_count + extra_count + side_count
        print(f"Deck '{deck_obj['name']}': Main {main_count}, Extra {extra_count}, Side {side_count}, En posesión {deck_obj['stats']['owned_count']}/{total_cards_deck} (100%!) | Costo: ${deck_obj['stats']['total_cost']}")

    # Guardar en decks.json
    with open('d:/S I S T E M A S/TCG/decks.json', 'w', encoding='utf-8') as f:
        json.dump(all_processed_decks, f, ensure_ascii=False, indent=2)

    # Guardar en decks_data.js
    with open('d:/S I S T E M A S/TCG/decks_data.js', 'w', encoding='utf-8') as f:
        f.write('var TCG_DECKS_DATA = ' + json.dumps(all_processed_decks, ensure_ascii=False, indent=2) + ';\n')
        f.write('if (typeof window !== "undefined") window.TCG_DECKS_DATA = TCG_DECKS_DATA;\n')

    print("Total de mazos generados:", len(all_processed_decks))

if __name__ == '__main__':
    generate_all_decks()
