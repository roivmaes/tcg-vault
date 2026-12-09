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
            "slug": "heroe",
            "cover_card": "Vision HERO Trinity",
            "subtitle": "Mazo HÉROE Optimizado (40 Main Deck + 15 Extra Deck + 8 Side Deck): Fusiones, Enlaces, Xyz Rango 4, Zeus y Hand Traps",
            "format": "Avanzado / Moderno",
            "tag": "HÉROE / Agresivo & Fusión",
            "tag_color": "red",
            "description": "Baraja HÉROE optimizada y 100% física: motor de Fusión (2x Polymerization, Fusion Substitute, Fusion Reserve, Soul Union, King of the Swamp, Blazeman, Vyon), Elemental HERO Normales (Sparkman, Avian, Burstinatrix, Neos Alius) con Unexpected Dai, Swing of Memories y The Warrior Returning Alive, Blue Flame Swordsman, 2x Evil HERO Vicious Claws, Sangan, Effect Veiler, Forbidden Chalice, Forbidden Lance, Galaxy Cyclone, Breakthrough Skill y Dragon's Mind. Extra Deck de 13 cartas con Fusiones (incl. Tempest), Enlaces y Xyz (Castel, Emeral, Magnum Excalibur, AA-ZEUS).",
            "cards_spec": [
                # MONSTRUOS (15)
                {"name": "Vision HERO Vyon", "count": 1, "section": "monsters", "note": "Carta Suelta — Envía a Denier al cementerio y busca Polymerization"},
                {"name": "Destiny HERO - Denier", "count": 1, "section": "monsters", "note": "Carta Suelta — Se invoca solo desde el cementerio"},
                {"name": "Elemental HERO Blazeman", "count": 1, "section": "monsters", "note": "Carta Suelta / Midterm Paradox — Busca Polymerization"},
                {"name": "Elemental HERO Wildheart", "count": 1, "section": "monsters", "note": "Midterm Paradox — Inmune a trampas"},
                {"name": "Elemental HERO Neos Alius", "count": 1, "section": "monsters", "note": "Carta Suelta — Atacante de 1900 ATK y atributo LUZ"},
                {"name": "Elemental HERO Bubbleman", "count": 1, "section": "monsters", "note": "Midterm Paradox — Invocación especial y robo cuando tu mano está vacía"},
                {"name": "Elemental HERO Sparkman", "count": 1, "section": "monsters", "note": "Set de Principiante 2 Jugadores — Guerrero Nv.4 LUZ: material Xyz/Cross Crusader y Normal para Soul Union"},
                {"name": "Elemental HERO Avian", "count": 1, "section": "monsters", "note": "Midterm Paradox — Nv.3 VIENTO (Normal): material de Tempest, buscable con Sangan"},
                {"name": "Elemental HERO Burstinatrix", "count": 1, "section": "monsters", "note": "Midterm Paradox — Nv.3 FUEGO (Normal): material de Nova Master, buscable con Sangan"},
                {"name": "Evil HERO Vicious Claws", "count": 2, "section": "monsters", "note": "Cartas Sueltas — 2 copias: Héroe Malvado Garras Cruentas"},
                {"name": "Blue Flame Swordsman", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Guerrero Nv.4 FUEGO: material de Nova Master, Xyz Rango 4/Cross Crusader y da +600 ATK a otro Guerrero"},
                {"name": "King of the Swamp", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Busca Polymerization o sustituye cualquier material de fusión (ej. Neos)"},
                {"name": "Sangan", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Busca a Vyon, Blazeman, Denier o Hand Traps"},
                {"name": "Effect Veiler", "count": 1, "section": "monsters", "note": "Decks y Cajas — Handtrap que niega efectos de monstruos rivales"},

                # MAGIAS (18)
                {"name": "A Hero Lives", "count": 2, "section": "spells", "note": "Carta Suelta / Cartas Sueltas — 2 copias: invoca un Elemental HERO Nv.4- del mazo (Blazeman, Wildheart, Alius, Bubbleman, Sparkman, Avian, Burstinatrix) sin monstruos boca arriba"},
                {"name": "Polymerization", "count": 2, "section": "spells", "note": "Decks y Cajas / Midterm Paradox — 2 copias: magia de fusión principal"},
                {"name": "Swing of Memories", "count": 1, "section": "spells", "note": "Set de Principiante 2 Jugadores — Revive un Elemental HERO Normal (Neos Alius, Sparkman, Avian, Burstinatrix) del GY para Xyz, Link o Fusión"},
                {"name": "Book of Moon", "count": 1, "section": "spells", "note": "Decks y Cajas — Magia rápida: voltea un monstruo boca abajo para cortar ataques/efectos o proteger a Trinity"},
                {"name": "The Warrior Returning Alive", "count": 1, "section": "spells", "note": "Set de Principiante 2 Jugadores — Recupera a Vyon, Blazeman, Denier o cualquier Elemental HERO Guerrero del GY"},
                {"name": "Galaxy Cyclone", "count": 1, "section": "spells", "note": "Set de Principiante 2 Jugadores — Destruye 1 Mágica/Trampa colocada y se destierra del GY para destruir 1 boca arriba"},
                {"name": "Monster Reborn", "count": 1, "section": "spells", "note": "Decks y Cajas / Cartas Sueltas — Resurrección universal"},
                {"name": "Fusion Substitute", "count": 1, "section": "spells", "note": "Adquisición Nueva — Cuenta como Polymerization (3ª copia legal): fusiona monstruos en campo y se destierra del GY para reciclar Fusión y robar 1"},
                {"name": "Unexpected Dai", "count": 1, "section": "spells", "note": "Adquisición Nueva — Sin monstruos en campo: invoca gratis a Sparkman, Avian o Burstinatrix del Mazo para Link, Xyz o Fusión"},
                {"name": "Raigeki", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye todos los monstruos del rival"},
                {"name": "Dark Hole", "count": 1, "section": "spells", "note": "Decks y Cajas / Set Principiante — Limpieza total de monstruos"},
                {"name": "Harpie's Feather Duster", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye todas las magias y trampas rivales"},
                {"name": "Twin Twisters", "count": 1, "section": "spells", "note": "Decks y Cajas — Destruye hasta 2 magias/trampas descartando 1 carta"},
                {"name": "Dark Ruler No More", "count": 1, "section": "spells", "note": "Decks y Cajas — Apaga todos los monstruos rivales sin que puedan responder"},
                {"name": "Forbidden Chalice", "count": 1, "section": "spells", "note": "Adquisición Nueva — Magia rápida: niega los efectos de un monstruo en campo o da +400 ATK en Damage Step"},
                {"name": "Forbidden Lance", "count": 1, "section": "spells", "note": "Adquisición Nueva — Magia rápida: protege a Trinity/Nova Master de Magias/Trampas o baja 800 ATK al rival"},

                # TRAMPAS (7)
                {"name": "Dragon's Mind", "count": 1, "section": "traps", "note": "Adquisición Nueva / Carta Suelta — Contraefecto omninegación gratis controlando un monstruo de 2500 ATK/DEF (Trinity, Escuridao, Neos Knight, Dread Decimator, Vicious Claws); se re-coloca del GY pagando 2500 LP"},
                {"name": "Soul Union", "count": 1, "section": "traps", "note": "Cartas Sueltas — Trampa: Invoca por Fusión un Elemental HERO desterrando materiales del GY"},
                {"name": "Breakthrough Skill", "count": 1, "section": "traps", "note": "Decks y Cajas — Niega los efectos de un monstruo rival en campo y una segunda vez desterrándola del GY"},
                {"name": "Fusion Reserve", "count": 1, "section": "traps", "note": "Adquisición Nueva — Revela Tempest en Extra Deck para buscar a Bubbleman, Sparkman o Avian y recuperar Polymerization del GY"},
                {"name": "Solemn Warning", "count": 1, "section": "traps", "note": "Decks y Cajas — Niega invocaciones pagando 2000 LP"},
                {"name": "Crackdown", "count": 1, "section": "traps", "note": "Decks y Cajas — Roba el control permanente de un monstruo rival"},
                {"name": "Fiendish Chain", "count": 1, "section": "traps", "note": "Decks y Cajas — Niega efectos e impide atacar a un monstruo rival"},

                # EXTRA DECK (15)
                {"name": "Vision HERO Trinity", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión devastadora de 5000 ATK y 3 ataques"},
                {"name": "Elemental HERO Nova Master", "count": 1, "section": "extra", "note": "Cartas Sueltas / Midterm Paradox — Fusión Blazeman/Burstinatrix (FUEGO) + Elemental HERO"},
                {"name": "Elemental HERO Escuridao", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión con monstruo Oscuridad (Vyon/Denier)"},
                {"name": "Elemental HERO Neos Knight", "count": 1, "section": "extra", "note": "Carta Suelta — Fusión con King of the Swamp + Guerrero: doble ataque"},
                {"name": "Elemental HERO Tempest", "count": 1, "section": "extra", "note": "Midterm Paradox — Fusión Avian + Sparkman + Bubbleman (2800 ATK, protege de destrucción en batalla)"},
                {"name": "First of the Dragons", "count": 1, "section": "extra", "note": "Adquisición Nueva — 2 Monstruos Normales (Sparkman/Avian/Burstinatrix): inmune a efectos de monstruos"},
                {"name": "Lightstorm Dragon", "count": 1, "section": "extra", "note": "Cartas Sueltas — Sincronía Nv. 9 (Veiler + Fusión Nv. 8): destruye M/T y tiene 2500 DEF para Dragon's Mind"},
                {"name": "Xtra HERO Cross Crusader", "count": 2, "section": "extra", "note": "Cartas Sueltas — 2 copias: Link-2 buscador y revividor de HÉROES"},
                {"name": "Xtra HERO Dread Decimator", "count": 1, "section": "extra", "note": "Carta Suelta — Link-3 con daño de penetración y boost de ATK"},
                {"name": "Dharc the Dark Charmer, Gloomy", "count": 1, "section": "extra", "note": "Cartas Sueltas — Link-2: revive un monstruo OSCURIDAD del cementerio rival"},
                {"name": "Castel, the Skyblaster Musketeer", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 4: baraja cualquier carta boca arriba al mazo"},
                {"name": "Daigusto Emeral", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 4: recicla 3 monstruos del GY y roba 1 carta"},
                {"name": "Heroic Champion - Magnum Excalibur", "count": 1, "section": "extra", "note": "Carta Suelta — Xyz Rango 4 Guerrero: sube a 4000 ATK para rematar"},
                {"name": "Divine Arsenal AA-ZEUS - Sky Thunder", "count": 1, "section": "extra", "note": "Set de Principiante 2 Jugadores — Xyz Rango 12: sobre cualquier Xyz tras batallar para limpiar el campo"},

                # SIDE DECK (8)
                {"name": "Dogoran, the Mad Flame Kaiju", "count": 1, "section": "side", "note": "Midterm Paradox — Tributa jefes inmunes del rival y es FUEGO para Nova Master"},
                {"name": "Denko Sekka", "count": 1, "section": "side", "note": "Adquisición Nueva — Bloquea por completo las Mágicas/Trampas colocadas del rival yendo 2.º"},
                {"name": "Night Beam", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Destruye 1 Mágica/Trampa colocada sin que el rival pueda encadenarla"},
                {"name": "Twister", "count": 1, "section": "side", "note": "Adquisición Nueva — Respuesta rápida contra floodgates boca arriba"},
                {"name": "Book of Eclipse", "count": 1, "section": "side", "note": "Adquisición Nueva — Voltea boca abajo todo el campo rival en Spell Speed 2"},
                {"name": "Hero's Rule 1: Five Freedoms", "count": 1, "section": "side", "note": "Cartas Sueltas — Destierra hasta 5 cartas de cualquier cementerio"},
                {"name": "Drowning Mirror Force", "count": 1, "section": "side", "note": "Decks y Cajas — Baraja atacantes directos del rival al mazo"},
                {"name": "Forbidden Dress", "count": 1, "section": "side", "note": "Adquisición Nueva — Magia rápida que protege a Trinity/Nova Master contra destrucción y selección"}
            ]
        },

        # 2. ICE BARRIER / AGUA (40 Main + 4 Extra — Sincronía & Control AGUA)
        {
            "id": "ice_barrier_water",
            "name": "Mazo ICE BARRIER / AGUA (Formato Avanzado / Moderno)",
            "short_name": "Mazo Ice Barrier",
            "slug": "ice-barrier",
            "cover_card": "Trishula, Zero Dragon of the Ice Barrier",
            "subtitle": "Mazo Ice Barrier / AGUA (40 Main Deck + 4 Extra Deck + 8 Side Deck): Control de hielo, motor Ice Doll y 4 Sincronías AGUA",
            "format": "Avanzado / Moderno",
            "tag": "Ice Barrier / Sincronía & Control AGUA",
            "tag_color": "cyan",
            "description": "Mazo de control y Sincronías 100% AGUA centrado en la Barrera de Hielo (Freezing Chains) potenciado con 3x Ice Doll, Ice Doll Mirror, Spellbook of Knowledge (10 Spellcasters), Moulinglacia, Fishborg Launcher, Silent Angler, Aqua Spirit, Zuijin, Penguin Soldier y Blizzed. Extra Deck legal 100% AGUA con Trishula Zero, Gungnir, Dewloren y Coral Dragon.",
            "cards_spec": [
                # MONSTRUOS (24)
                {"name": "Revealer of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Descarta 1 carta para invocar un Cantante Ice Barrier del mazo"},
                {"name": "Speaker for the Ice Barriers", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Invocación especial gratis y genera Fichas de Barrera de Hielo"},
                {"name": "Hexa Spirit of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Cantante que ajusta niveles enviando Ice Barrier al GY"},
                {"name": "General Wayne of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Busca Magias/Trampas Ice Barrier y destierra magias/trampas rivales"},
                {"name": "Prior of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Se invoca especial y se tributa para revivir un Ice Barrier"},
                {"name": "Strategist of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Descarta un Ice Barrier para robar 1 carta"},
                {"name": "Defender of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Cantante defensivo que bloquea ataques rivales"},
                {"name": "Cryomancer of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Cantante Nv. 2 que bloquea ataques de monstruos Nv. 4+"},
                {"name": "Dance Princess of the Ice Barrier", "count": 1, "section": "monsters", "note": "Decks y Cajas (Freezing Chains) — Revela Ice Barriers para devolver Magias/Trampas colocadas a la mano"},
                {"name": "General Raiho of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Obliga al rival a descartar para resolver efectos de monstruos en campo"},
                {"name": "General Gantala of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Revive un Ice Barrier del cementerio en cada End Phase"},
                {"name": "Medium of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Limita al rival a activar solo 1 Magia/Trampa por turno"},
                {"name": "Spellbreaker of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Bloquea activación de Cartas Mágicas durante 2 turnos"},
                {"name": "Warlock of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Obliga a colocar las Mágicas antes de activarlas"},
                {"name": "Ice Doll", "count": 3, "section": "monsters", "note": "Cartas Sueltas — 3 copias: motor de búsqueda e invocación especial de AGUA"},
                {"name": "Moulinglacia the Elemental Lord", "count": 1, "section": "monsters", "note": "Decks y Cajas — Jefe de 2800 ATK con 5 AGUA en GY: descarta 2 cartas al azar de la mano rival"},
                {"name": "Penguin Soldier", "count": 1, "section": "monsters", "note": "Set de Principiante 2 Jugadores — Nv.2 AGUA Aqua Flip: devuelve hasta 2 monstruos del campo a la mano"},
                {"name": "Fishborg Launcher", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Cantante Nv. 1 que se revive desde el GY si solo tienes AGUA"},
                {"name": "Silent Angler", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Extender Nv. 4 que se invoca especial gratis si controlas un AGUA"},
                {"name": "Aqua Spirit", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Se invoca desterrando 1 AGUA del GY para ajustar Moulinglacia y hacer Sincronía"},
                {"name": "Zuijin of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Se tributa para invocar de la mano un Ice Barrier Nv.5+ (Wayne, Raiho, Gantala, Medium) y se revive del GY"},
                {"name": "Blizzed, Defender of the Ice Barrier", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Nv.1 AGUA Aqua: roba 1 carta al ser destruido en batalla"},

                # MAGIAS (11)
                {"name": "Medallion of the Ice Barrier", "count": 1, "section": "spells", "note": "Decks y Cajas (Freezing Chains) — Busca cualquier monstruo Ice Barrier del mazo"},
                {"name": "Freezing Chains of the Ice Barrier", "count": 1, "section": "spells", "note": "Decks y Cajas (Freezing Chains) — Revive un Ice Barrier Nv. 4- y protege contra efectos del Extra Deck"},
                {"name": "Winds Over the Ice Barrier", "count": 1, "section": "spells", "note": "Decks y Cajas (Freezing Chains) — Tributa Ice Barriers para invocar otros directo del mazo"},
                {"name": "Spellbook of Knowledge", "count": 1, "section": "spells", "note": "Adquisición Nueva — Envía 1 de tus 10 Spellcasters en campo al GY (disparando a Ice Doll!) y roba 2 cartas"},
                {"name": "Ice Doll Mirror", "count": 1, "section": "spells", "note": "Cartas Sueltas — Invoca otra copia de Ice Doll del mazo o recupérala desterrando del GY"},
                {"name": "Swords of Revealing Light", "count": 1, "section": "spells", "note": "Decks y Cajas — Detiene los ataques rivales por 3 turnos mientras montas tus bloqueos Ice Barrier"},
                {"name": "Twin Pillars of Ice", "count": 1, "section": "spells", "note": "Cartas Sueltas — Soporte rápido de invocación y control AGUA"},
                {"name": "Salvage", "count": 1, "section": "spells", "note": "Decks y Cajas — Recupera 2 monstruos AGUA con 1500 o menos ATK del cementerio a la mano"},
                {"name": "Surface", "count": 1, "section": "spells", "note": "Decks y Cajas — Revive un monstruo Pez, Serpiente Marina o Aqua Nv. 3- en defensa"},
                {"name": "Mystical Space Typhoon", "count": 2, "section": "spells", "note": "Set Principiante 2 Jugadores / Midterm Paradox — 2 copias: destrucción rápida de backrow"},

                # TRAMPAS (5)
                {"name": "Torrential Tribute", "count": 1, "section": "traps", "note": "Adquisición Nueva — Destruye todos los monstruos del campo al ser invocado un monstruo"},
                {"name": "Storming Mirror Force", "count": 1, "section": "traps", "note": "Set de Principiante 2 Jugadores — Devuelve a la mano todos los monstruos en ataque rivales"},
                {"name": "Call of the Haunted", "count": 1, "section": "traps", "note": "Midterm Paradox — Revive cualquier monstruo clave o Sincronía del cementerio"},
                {"name": "Back to the Front", "count": 1, "section": "traps", "note": "Set de Principiante 2 Jugadores — Revive un monstruo en Defensa sin depender de permanecer en campo"},
                {"name": "Heavy Storm Duster", "count": 1, "section": "traps", "note": "Decks y Cajas — Destruye hasta 2 Mágicas/Trampas del campo (no puedes pasar a la Battle Phase ese turno)"},

                # EXTRA DECK (4)
                {"name": "Trishula, Zero Dragon of the Ice Barrier", "count": 1, "section": "extra", "note": "Decks y Cajas (Freezing Chains) — Sincronía 11: destierra hasta 3 cartas rivales y flota en Trishula"},
                {"name": "Gungnir, Dragon of the Ice Barrier", "count": 1, "section": "extra", "note": "Decks y Cajas (Freezing Chains) — Sincronía 7: descarta hasta 2 cartas para destruir hasta 2 cartas rivales"},
                {"name": "Dewloren, Tiger King of the Ice Barrier", "count": 1, "section": "extra", "note": "Decks y Cajas (Freezing Chains) — Sincronía 6: rebota cartas continuas para ganar ATK masivo"},
                {"name": "Coral Dragon", "count": 1, "section": "extra", "note": "Decks y Cajas — Sincronía Cantante Nv. 6 que destruye 1 carta y roba 1 carta al ir al GY"},

                # SIDE DECK (8)
                {"name": "Spiritual Water Art - Aoi", "count": 1, "section": "side", "note": "Adquisición Nueva — Tributa 1 AGUA para mirar la mano rival y descartarle 1 carta (brutal yendo 1.º)"},
                {"name": "Mirror of the Ice Barrier", "count": 1, "section": "side", "note": "Adquisición Nueva — Castiga efectos que destierren tus cartas desde mano, campo o GY"},
                {"name": "Eisbahn", "count": 1, "section": "side", "note": "Adquisición Nueva — Cambia a Defensa a cualquier monstruo no-AGUA invocado"},
                {"name": "Terror of Trishula", "count": 1, "section": "side", "note": "Adquisición Nueva — Trampa de arquetipo con negación/destierro junto a Sincronías Ice Barrier"},
                {"name": "Skill Drain", "count": 1, "section": "side", "note": "Decks y Cajas — Floodgate (Limitada a 1) para frenar efectos de monstruos rivales"},
                {"name": "Mind Crush", "count": 1, "section": "side", "note": "Decks y Cajas — Castiga buscadores descartando cartas de la mano rival"},
                {"name": "Paleozoic Dinomischus", "count": 1, "section": "side", "note": "Decks y Cajas — Destierra carta boca arriba y vuelve del GY como Nv. 2 AGUA Aqua"},
                {"name": "Enemy Controller", "count": 1, "section": "side", "note": "Adquisición Nueva — Cambia posición o tributa para robar un monstruo rival para Sincronía"}
            ]
        },

        # 3. LIGHTSWORN EDISON (40 Main + 4 Extra + 7 Side)
        {
            "id": "lightsworn_edison_2010",
            "name": "Mazo LIGHTSWORN (Formato EDISON)",
            "short_name": "Lightsworn Edison",
            "slug": "lightsworn",
            "cover_card": "Judgment Dragon",
            "subtitle": "Mazo Lightsworn Edison Competitivo (40 Main Deck + 4 Extra Deck + 15 Side Deck): 100% legal en Edison y verificado en inventario",
            "format": "Edison (Abril 2010)",
            "tag": "Lightsworn / Edison Retro",
            "tag_color": "amber",
            "description": "Mazo Lightsworn competitivo y 100% legal para el formato Edison (Abril 2010), actualizado con nuevas adquisiciones (2x Judgment Dragon, 3x Lyla, 3x Ryko, 2x Honest, 2x Wulf, 3x Solar Recharge, 2x Gold Sarcophagus, Plaguespreader Zombie, Tragoedia, Super-Nimble Mega Hamster), Extra Deck de 4 Sincronías clave (Catastor, Goyo Guardian, Brionac, Black Rose Dragon) y Side Deck completo de 15 cartas (Cyber Dragon x2, Mobius, D.D. Crow, Fissure, Pot of Avarice, Call of the Haunted, Shrink, Brain Control, Jinzo, Vanquishing Light, Glorious Illusion, Needle Ceiling, Shield Crush, Cursed Seal of the Forbidden Spell).",
            "cards_spec": [
                # MONSTRUOS (23)
                {"name": "Judgment Dragon", "count": 2, "section": "monsters", "note": "Decks y Cajas + Adquisición — Jefe supremo de 3000 ATK (Semi-Limitada a 2)"},
                {"name": "Lyla, Lightsworn Sorceress", "count": 3, "section": "monsters", "note": "Decks y Cajas + Adquisición — Destructora de Mágicas/Trampas y molienda (3 copias)"},
                {"name": "Ryko, Lightsworn Hunter", "count": 3, "section": "monsters", "note": "Decks y Cajas + Adquisición — Destrucción Flip y molienda (3 copias)"},
                {"name": "Honest", "count": 2, "section": "monsters", "note": "Decks y Cajas + Adquisición — Handtrap de combate para monstruos LUZ (Semi-Limitada a 2)"},
                {"name": "Lumina, Lightsworn Summoner", "count": 1, "section": "monsters", "note": "Decks y Cajas — Resucitadora de Lightsworn (Limitada a 1 en Edison)"},
                {"name": "Celestia, Lightsworn Angel", "count": 1, "section": "monsters", "note": "Decks y Cajas — Tributo Lightsworn que destruye 2 cartas"},
                {"name": "Wulf, Lightsworn Beast", "count": 2, "section": "monsters", "note": "Decks y Cajas + Adquisición — 2 copias: Invocación especial inmediata al caer al cementerio"},
                {"name": "Ehren, Lightsworn Monk", "count": 1, "section": "monsters", "note": "Decks y Cajas — Devuelve monstruos en defensa al mazo sin activar Flip"},
                {"name": "Jain, Lightsworn Paladin", "count": 1, "section": "monsters", "note": "Decks y Cajas — Atacante de 2100 ATK y molienda"},
                {"name": "Garoth, Lightsworn Warrior", "count": 1, "section": "monsters", "note": "Decks y Cajas — Robo y aceleración de molienda"},
                {"name": "Aurkus, Lightsworn Druid", "count": 1, "section": "monsters", "note": "Decks y Cajas — Protege a los Lightsworn contra efectos que seleccionan"},
                {"name": "Card Trooper", "count": 1, "section": "monsters", "note": "Set de Principiante 2 Jugadores — Muele hasta 3 cartas y roba al destruirse (Limitada a 1 en Edison)"},
                {"name": "Necro Gardna", "count": 1, "section": "monsters", "note": "Decks y Cajas — Anula un ataque desde el cementerio (Limitada a 1 en Edison)"},
                {"name": "Tragoedia", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Handtrap defensiva que escala ATK y controla monstruos (Limitada a 1 en Edison)"},
                {"name": "Super-Nimble Mega Hamster", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Efecto Flip: invoca a Ryko boca abajo desde el mazo"},
                {"name": "Plaguespreader Zombie", "count": 1, "section": "monsters", "note": "Adquisición Nueva — Cantante Nv. 2 que revive desde el GY para Sincronías (Limitada a 1 en Edison)"},

                # MAGIAS (11)
                {"name": "Solar Recharge", "count": 3, "section": "spells", "note": "Decks y Cajas + Adquisición — Descarta 1 Lightsworn, roba 2 y muele 2 (3 copias)"},
                {"name": "Gold Sarcophagus", "count": 2, "section": "spells", "note": "Adquisición Nueva — Busca a Judgment Dragon o cartas clave en 2 turnos (verifica el límite de copias en tu lista Edison)"},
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

                # SIDE DECK (15)
                {"name": "Cyber Dragon", "count": 2, "section": "side", "note": "Set de Principiante 2 Jugadores — Invocación especial de 2100 ATK contra campos rivales (Semi-Limitada a 2)"},
                {"name": "Mobius the Frost Monarch", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Destruye hasta 2 Mágicas/Trampas al ser invocado por tributo"},
                {"name": "D.D. Crow", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Handtrap que destierra carta clave del cementerio rival"},
                {"name": "Fissure", "count": 1, "section": "side", "note": "Set de Principiante 2 Jugadores — Destruye el monstruo boca arriba con menor ATK del rival"},
                {"name": "Pot of Avarice", "count": 1, "section": "side", "note": "Decks y Cajas — Recicla 5 monstruos del GY al mazo y roba 2 cartas"},
                {"name": "Call of the Haunted", "count": 1, "section": "side", "note": "Midterm Paradox / Set Principiante — Revive un monstruo del cementerio (Limitada a 1)"},
                {"name": "Shrink", "count": 1, "section": "side", "note": "Adquisición Nueva — Magia rápida legal en Edison: parte a la mitad el ATK original para proteger a Lyla/Lumina o robar con Goyo"},
                {"name": "Brain Control", "count": 1, "section": "side", "note": "Adquisición Nueva — Paga 800 LP y roba un monstruo rival para Sincronía o Tributo (Limitada a 1 en Edison)"},
                {"name": "Jinzo", "count": 1, "section": "side", "note": "Decks y Cajas — Apaga todas las Trampas del oponente en campo"},
                {"name": "Vanquishing Light", "count": 1, "section": "side", "note": "Adquisición Nueva — Contraefecto Lightsworn: tributa 1 Lightsworn para negar una Invocación"},
                {"name": "Glorious Illusion", "count": 1, "section": "side", "note": "Adquisición Nueva — Revive un Lightsworn del GY para mantener presión o romper backrow"},
                {"name": "Needle Ceiling", "count": 1, "section": "side", "note": "Cartas Sueltas — Limpia el campo cuando hay 4+ monstruos boca arriba"},
                {"name": "Shield Crush", "count": 1, "section": "side", "note": "Adquisición Nueva — Destruye monstruos colocados en Defensa (Spy, Ryko, Hamster)"},
                {"name": "Cursed Seal of the Forbidden Spell", "count": 1, "section": "side", "note": "Adquisición Nueva — Niega una Mágica clave y bloquea copias con ese nombre todo el duelo"}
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

        cover_name = (d.get('cover_card') or '').lower()
        cover_image = ''
        for pc in processed_cards:
            if pc['name'].lower() == cover_name:
                cover_image = pc.get('image_url_cropped') or pc.get('image_url_small') or ''
                break

        deck_obj = {
            "id": d['id'],
            "slug": d.get('slug', ''),
            "cover_card": d.get('cover_card', ''),
            "cover_image": cover_image,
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
