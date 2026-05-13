"""
Monument Database for Virasat System
Comprehensive mapping of ALL 30 model class names to specific monuments.

Model classes (30):
Andaman_and_Nicobar_Islands, Archaeological_Sites, Arunanchal_Pradesh,
Buddhist_and_Jain_Heritage, Chandigarh, Colonial_Heritage,
Dadra_and_Nagar_Haveli_and_Daman_and_Diu, Delhi, Forts,
Ghats_and_Riverfront, Haryana, Jammu_and_Kashmir, Karnataka, Kerela,
Ladakh, Madhya_Pradesh, Manipur, Meghalaya, Monuments_and_Memorials,
Mughal_Architecture, Museums, Nagaland, Odisha, Palaces, Puducherry,
Punjab, Sikkim, Stepwells_and_Water_Heritage, Temples, UNESCO_World_Heritage
"""

# Complete monument database with visual characteristics
MONUMENT_DATABASE = {
    "Forts": {
        "monuments": [
            {
                "name": "Chittorgarh Fort",
                "location": "Chittorgarh, Rajasthan",
                "characteristics": "Largest fort in India, sprawling hilltop complex, Vijay Stambha tower, multiple palaces, covers 700 acres",
                "keywords": ["largest", "sprawling", "hilltop", "vijay stambha", "tower", "multiple structures"]
            },
            {
                "name": "Kumbhalgarh Fort",
                "location": "Rajsamand, Rajasthan",
                "characteristics": "Second longest wall after Great Wall of China, 36km wall, Mewar fortress, birthplace of Maharana Pratap",
                "keywords": ["long wall", "mewar", "wall", "pratap", "kumbhalgarh"]
            },
            {
                "name": "Mehrangarh Fort",
                "location": "Jodhpur, Rajasthan",
                "characteristics": "Massive red sandstone walls, vertical cliff, overlooks Jodhpur city, blue city view",
                "keywords": ["red sandstone", "jodhpur", "cliff", "blue city", "massive walls"]
            },
            {
                "name": "Amber Fort",
                "location": "Jaipur, Rajasthan",
                "characteristics": "Yellow/pink sandstone, Sheesh Mahal (mirror palace), elephant rides, near Maota Lake",
                "keywords": ["yellow", "pink", "sheesh mahal", "mirror", "jaipur", "elephant"]
            },
            {
                "name": "Jaisalmer Fort",
                "location": "Jaisalmer, Rajasthan",
                "characteristics": "Golden yellow sandstone, living fort with houses inside, desert setting, Sonar Quila",
                "keywords": ["golden", "yellow", "desert", "living fort", "sonar quila"]
            },
            {
                "name": "Gwalior Fort",
                "location": "Gwalior, Madhya Pradesh",
                "characteristics": "Compact fort on steep hill, Man Singh Palace with blue tiles, sandstone",
                "keywords": ["gwalior", "madhya pradesh", "steep", "man singh", "blue tiles", "compact"]
            },
            {
                "name": "Red Fort",
                "location": "Delhi",
                "characteristics": "Red sandstone, Mughal architecture, Lahori Gate, Diwan-i-Aam, Delhi landmark",
                "keywords": ["red", "delhi", "mughal", "lahori gate", "diwan"]
            },
            {
                "name": "Agra Fort",
                "location": "Agra, Uttar Pradesh",
                "characteristics": "Massive red sandstone fort, Mughal architecture, near Taj Mahal, Jahangir Palace",
                "keywords": ["agra", "red sandstone", "mughal", "jahangir", "massive"]
            },
        ]
    },
    
    "Temples": {
        "monuments": [
            {
                "name": "Konark Sun Temple",
                "location": "Konark, Odisha",
                "characteristics": "Chariot-shaped temple, 24 wheels, UNESCO site, Kalinga architecture, sun god",
                "keywords": ["chariot", "wheels", "sun", "konark", "odisha", "kalinga"]
            },
            {
                "name": "Meenakshi Temple",
                "location": "Madurai, Tamil Nadu",
                "characteristics": "Colorful gopurams, Dravidian architecture, 14 towers, intricate sculptures",
                "keywords": ["colorful", "gopuram", "dravidian", "madurai", "tamil nadu", "towers"]
            },
            {
                "name": "Khajuraho Temples",
                "location": "Khajuraho, Madhya Pradesh",
                "characteristics": "Erotic sculptures, Nagara-style architecture, sandstone, UNESCO site",
                "keywords": ["khajuraho", "sculptures", "erotic", "madhya pradesh", "nagara"]
            },
            {
                "name": "Brihadeeswarar Temple",
                "location": "Thanjavur, Tamil Nadu",
                "characteristics": "Tallest temple tower, Chola architecture, granite, UNESCO site, Big Temple",
                "keywords": ["tall", "chola", "thanjavur", "granite", "big temple"]
            },
        ]
    },
    
    "Palaces": {
        "monuments": [
            {
                "name": "Mysore Palace",
                "location": "Mysore, Karnataka",
                "characteristics": "Indo-Saracenic architecture, illuminated at night, Durbar Hall, Karnataka landmark",
                "keywords": ["mysore", "karnataka", "illuminated", "durbar", "indo-saracenic"]
            },
            {
                "name": "City Palace Jaipur",
                "location": "Jaipur, Rajasthan",
                "characteristics": "Pink city palace, Rajput and Mughal architecture, Chandra Mahal, courtyards",
                "keywords": ["jaipur", "pink", "chandra mahal", "rajput", "courtyards"]
            },
            {
                "name": "Hawa Mahal",
                "location": "Jaipur, Rajasthan",
                "characteristics": "Palace of Winds, 953 windows, pink sandstone, honeycomb structure, Jaipur landmark",
                "keywords": ["windows", "pink", "honeycomb", "winds", "jaipur", "953"]
            },
        ]
    },
    
    "Mughal_Architecture": {
        "monuments": [
            {
                "name": "Taj Mahal",
                "location": "Agra, Uttar Pradesh",
                "characteristics": "White marble mausoleum, UNESCO site, Yamuna river, symmetrical gardens, dome",
                "keywords": ["white", "marble", "taj", "agra", "dome", "mausoleum", "yamuna"]
            },
            {
                "name": "Humayun's Tomb",
                "location": "Delhi",
                "characteristics": "Garden tomb, red sandstone and white marble, UNESCO site, Mughal architecture",
                "keywords": ["humayun", "delhi", "garden", "tomb", "red sandstone", "white marble"]
            },
            {
                "name": "Fatehpur Sikri",
                "location": "Agra, Uttar Pradesh",
                "characteristics": "Red sandstone city, Buland Darwaza, Panch Mahal, abandoned Mughal capital",
                "keywords": ["fatehpur", "buland darwaza", "red sandstone", "abandoned", "panch mahal"]
            },
        ]
    },
    
    "Monuments_and_Memorials": {
        "monuments": [
            {
                "name": "India Gate",
                "location": "New Delhi",
                "characteristics": "War memorial arch, 42m tall, Amar Jawan Jyoti, Delhi landmark, All India War Memorial",
                "keywords": ["arch", "war memorial", "delhi", "amar jawan", "42m"]
            },
            {
                "name": "Gateway of India",
                "location": "Mumbai, Maharashtra",
                "characteristics": "Arch monument facing Arabian Sea, Indo-Saracenic architecture, Mumbai landmark",
                "keywords": ["gateway", "mumbai", "sea", "arch", "arabian", "indo-saracenic"]
            },
            {
                "name": "Qutub Minar",
                "location": "Delhi",
                "characteristics": "Tallest brick minaret, 73m tall, red sandstone, Indo-Islamic architecture, UNESCO site",
                "keywords": ["tall", "minaret", "qutub", "delhi", "73m", "brick"]
            },
        ]
    },
    
    "Buddhist_and_Jain_Heritage": {
        "monuments": [
            {
                "name": "Ajanta Caves",
                "location": "Aurangabad, Maharashtra",
                "characteristics": "Rock-cut Buddhist caves, ancient paintings, 30 caves, UNESCO site",
                "keywords": ["ajanta", "caves", "buddhist", "paintings", "maharashtra", "rock-cut"]
            },
            {
                "name": "Ellora Caves",
                "location": "Aurangabad, Maharashtra",
                "characteristics": "Rock-cut caves, Kailasa temple, Buddhist-Hindu-Jain, 34 caves, UNESCO site",
                "keywords": ["ellora", "kailasa", "caves", "rock-cut", "maharashtra"]
            },
            {
                "name": "Sanchi Stupa",
                "location": "Sanchi, Madhya Pradesh",
                "characteristics": "Great Stupa, Buddhist monument, Ashoka pillar, hemispherical dome, UNESCO site",
                "keywords": ["sanchi", "stupa", "buddhist", "ashoka", "dome", "madhya pradesh"]
            },
        ]
    },
    
    "Archaeological_Sites": {
        "monuments": [
            {
                "name": "Hampi",
                "location": "Karnataka",
                "characteristics": "Vijayanagara ruins, stone chariot, Vittala Temple, boulder landscape, UNESCO site",
                "keywords": ["hampi", "vijayanagara", "ruins", "chariot", "boulders", "karnataka"]
            },
            {
                "name": "Mahabalipuram",
                "location": "Tamil Nadu",
                "characteristics": "Shore Temple, rock-cut temples, Pancha Rathas, coastal, UNESCO site",
                "keywords": ["mahabalipuram", "shore temple", "rock-cut", "coastal", "tamil nadu", "rathas"]
            },
        ]
    },

    # ── Remaining 23 model classes ────────────────────────────────────────────

    "Delhi": {
        "monuments": [
            {"name": "Red Fort", "location": "Delhi", "characteristics": "Red sandstone Mughal fort, Lahori Gate, Diwan-i-Aam, UNESCO site, Independence Day venue", "keywords": ["red fort", "delhi", "mughal", "lahori gate", "independence"]},
            {"name": "Qutub Minar", "location": "Delhi", "characteristics": "Tallest brick minaret 73m, red sandstone, Indo-Islamic, UNESCO site", "keywords": ["qutub", "minaret", "delhi", "73m", "brick"]},
            {"name": "India Gate", "location": "New Delhi", "characteristics": "War memorial arch 42m, Amar Jawan Jyoti, Rajpath, Delhi landmark", "keywords": ["india gate", "arch", "war memorial", "delhi", "amar jawan"]},
            {"name": "Humayun's Tomb", "location": "Delhi", "characteristics": "Garden tomb, red sandstone and white marble, UNESCO site, Mughal architecture", "keywords": ["humayun", "tomb", "delhi", "garden", "mughal"]},
            {"name": "Lotus Temple", "location": "Delhi", "characteristics": "Bahai House of Worship, lotus-shaped white marble, modern architecture", "keywords": ["lotus", "bahai", "delhi", "white", "modern"]},
        ]
    },

    "Colonial_Heritage": {
        "monuments": [
            {"name": "Victoria Memorial", "location": "Kolkata, West Bengal", "characteristics": "White marble British monument, museum, Maidan, Kolkata landmark", "keywords": ["victoria", "kolkata", "white marble", "british", "museum"]},
            {"name": "Chhatrapati Shivaji Terminus", "location": "Mumbai, Maharashtra", "characteristics": "Victorian Gothic railway station, UNESCO site, Mumbai landmark, ornate facade", "keywords": ["cst", "victoria terminus", "mumbai", "gothic", "railway", "unesco"]},
            {"name": "Rashtrapati Bhavan", "location": "New Delhi", "characteristics": "Presidential palace, Lutyens Delhi, Mughal Gardens, British colonial architecture", "keywords": ["rashtrapati", "presidential", "delhi", "lutyens", "mughal gardens"]},
            {"name": "Gateway of India", "location": "Mumbai, Maharashtra", "characteristics": "Arch monument facing Arabian Sea, Indo-Saracenic, Mumbai landmark, 1924", "keywords": ["gateway", "mumbai", "arch", "arabian sea", "1924"]},
            {"name": "Cellular Jail", "location": "Port Blair, Andaman", "characteristics": "Colonial prison, Kala Pani, freedom fighters, national memorial", "keywords": ["cellular jail", "andaman", "kala pani", "prison", "colonial"]},
        ]
    },

    "Ghats_and_Riverfront": {
        "monuments": [
            {"name": "Dashashwamedh Ghat", "location": "Varanasi, Uttar Pradesh", "characteristics": "Main ghat Varanasi, Ganga Aarti, ancient steps, Hindu pilgrimage", "keywords": ["dashashwamedh", "varanasi", "ganga aarti", "ghat", "steps"]},
            {"name": "Manikarnika Ghat", "location": "Varanasi, Uttar Pradesh", "characteristics": "Burning ghat, cremation site, sacred Hindu site, Varanasi", "keywords": ["manikarnika", "burning ghat", "varanasi", "cremation", "sacred"]},
            {"name": "Har Ki Pauri", "location": "Haridwar, Uttarakhand", "characteristics": "Sacred ghat Haridwar, Ganga Aarti, pilgrimage, footprint of Vishnu", "keywords": ["har ki pauri", "haridwar", "ganga", "aarti", "pilgrimage"]},
            {"name": "Assi Ghat", "location": "Varanasi, Uttar Pradesh", "characteristics": "Southernmost ghat Varanasi, Shiva lingam, sunrise yoga, Ganga", "keywords": ["assi ghat", "varanasi", "shiva", "yoga", "sunrise"]},
        ]
    },

    "Stepwells_and_Water_Heritage": {
        "monuments": [
            {"name": "Rani ki Vav", "location": "Patan, Gujarat", "characteristics": "Inverted temple stepwell, UNESCO site, intricate sculptures, 11th century", "keywords": ["rani ki vav", "patan", "gujarat", "stepwell", "unesco", "sculptures"]},
            {"name": "Chand Baori", "location": "Abhaneri, Rajasthan", "characteristics": "Largest stepwell India, 3500 steps, 13 stories deep, geometric pattern", "keywords": ["chand baori", "abhaneri", "rajasthan", "stepwell", "geometric", "3500 steps"]},
            {"name": "Adalaj Stepwell", "location": "Adalaj, Gujarat", "characteristics": "Five-storey stepwell, Indo-Islamic architecture, intricate carvings, Gujarat", "keywords": ["adalaj", "gujarat", "stepwell", "five storey", "carvings"]},
        ]
    },

    "Museums": {
        "monuments": [
            {"name": "Indian Museum", "location": "Kolkata, West Bengal", "characteristics": "Oldest and largest museum India, 1814, natural history, art, archaeology", "keywords": ["indian museum", "kolkata", "oldest", "1814", "natural history"]},
            {"name": "National Museum", "location": "New Delhi", "characteristics": "National Museum of India, Delhi, Indus Valley artifacts, ancient sculptures", "keywords": ["national museum", "delhi", "indus valley", "artifacts", "sculptures"]},
            {"name": "Salar Jung Museum", "location": "Hyderabad, Telangana", "characteristics": "Third largest museum India, Salar Jung collection, Hyderabad, art objects", "keywords": ["salar jung", "hyderabad", "museum", "collection", "art"]},
            {"name": "Albert Hall Museum", "location": "Jaipur, Rajasthan", "characteristics": "Oldest museum Rajasthan, Indo-Saracenic architecture, Egyptian mummy", "keywords": ["albert hall", "jaipur", "rajasthan", "museum", "indo-saracenic"]},
        ]
    },

    "UNESCO_World_Heritage": {
        "monuments": [
            {"name": "Taj Mahal", "location": "Agra, Uttar Pradesh", "characteristics": "White marble mausoleum, UNESCO, Mughal architecture, Yamuna river, 1632", "keywords": ["taj mahal", "agra", "white marble", "mughal", "unesco", "mausoleum"]},
            {"name": "Ajanta Caves", "location": "Aurangabad, Maharashtra", "characteristics": "Rock-cut Buddhist caves, ancient paintings, 30 caves, UNESCO", "keywords": ["ajanta", "caves", "buddhist", "paintings", "rock-cut"]},
            {"name": "Ellora Caves", "location": "Aurangabad, Maharashtra", "characteristics": "Rock-cut caves, Kailasa temple, Buddhist-Hindu-Jain, 34 caves, UNESCO", "keywords": ["ellora", "kailasa", "caves", "rock-cut"]},
            {"name": "Konark Sun Temple", "location": "Konark, Odisha", "characteristics": "Chariot-shaped temple, 24 wheels, UNESCO, Kalinga architecture, sun god", "keywords": ["konark", "sun temple", "chariot", "wheels", "odisha", "kalinga"]},
            {"name": "Hampi", "location": "Karnataka", "characteristics": "Vijayanagara ruins, stone chariot, Vittala Temple, boulder landscape, UNESCO", "keywords": ["hampi", "vijayanagara", "ruins", "chariot", "boulders"]},
            {"name": "Khajuraho Temples", "location": "Madhya Pradesh", "characteristics": "Erotic sculptures, Nagara-style, sandstone, UNESCO, Chandela dynasty", "keywords": ["khajuraho", "sculptures", "nagara", "chandela", "madhya pradesh"]},
        ]
    },

    "Andaman_and_Nicobar_Islands": {
        "monuments": [
            {"name": "Cellular Jail", "location": "Port Blair, Andaman", "characteristics": "Colonial prison Kala Pani, national memorial, freedom fighters, 1906", "keywords": ["cellular jail", "kala pani", "prison", "freedom fighters", "1906"]},
            {"name": "Ross Island", "location": "Port Blair, Andaman", "characteristics": "Former British administrative headquarters, ruins, deer, peacocks", "keywords": ["ross island", "british", "ruins", "andaman", "headquarters"]},
            {"name": "Baratang Limestone Caves", "location": "Andaman Islands", "characteristics": "Natural limestone caves, mangrove creek, tribal reserve, Andaman", "keywords": ["baratang", "limestone caves", "mangrove", "andaman", "tribal"]},
        ]
    },

    "Arunanchal_Pradesh": {
        "monuments": [
            {"name": "Tawang Monastery", "location": "Tawang, Arunachal Pradesh", "characteristics": "Largest monastery India, 17th century, Tibetan Buddhist, 3048m altitude", "keywords": ["tawang", "monastery", "largest", "tibetan", "buddhist", "altitude"]},
            {"name": "Ziro Valley", "location": "Arunachal Pradesh", "characteristics": "UNESCO tentative list, Apatani tribe, rice fields, scenic valley", "keywords": ["ziro", "apatani", "rice fields", "valley", "arunachal"]},
        ]
    },

    "Chandigarh": {
        "monuments": [
            {"name": "Rock Garden Chandigarh", "location": "Chandigarh", "characteristics": "Nek Chand's Rock Garden, recycled materials, sculptures, 40 acres", "keywords": ["rock garden", "nek chand", "chandigarh", "sculptures", "recycled"]},
            {"name": "Capitol Complex Chandigarh", "location": "Chandigarh", "characteristics": "Le Corbusier design, UNESCO site, High Court, Secretariat, Assembly", "keywords": ["capitol complex", "le corbusier", "chandigarh", "unesco", "high court"]},
            {"name": "Sukhna Lake", "location": "Chandigarh", "characteristics": "Man-made reservoir, Shivalik Hills, boating, migratory birds", "keywords": ["sukhna lake", "chandigarh", "reservoir", "shivalik", "boating"]},
        ]
    },

    "Dadra_and_Nagar_Haveli_and_Daman_and_Diu": {
        "monuments": [
            {"name": "Diu Fort", "location": "Diu", "characteristics": "Portuguese fort, 16th century, sea-facing, lighthouse, Diu island", "keywords": ["diu fort", "portuguese", "16th century", "sea", "lighthouse"]},
            {"name": "Naida Caves", "location": "Diu", "characteristics": "Natural rock caves, Portuguese era, labyrinthine passages, Diu", "keywords": ["naida caves", "diu", "rock caves", "portuguese", "labyrinthine"]},
        ]
    },

    "Haryana": {
        "monuments": [
            {"name": "Kurukshetra", "location": "Kurukshetra, Haryana", "characteristics": "Mahabharata battlefield, Brahma Sarovar, Jyotisar, sacred Hindu site", "keywords": ["kurukshetra", "mahabharata", "brahma sarovar", "jyotisar", "haryana"]},
            {"name": "Pinjore Gardens", "location": "Pinjore, Haryana", "characteristics": "Mughal garden, Yadavindra Gardens, 17th century, terraced layout", "keywords": ["pinjore", "mughal garden", "yadavindra", "haryana", "terraced"]},
        ]
    },

    "Jammu_and_Kashmir": {
        "monuments": [
            {"name": "Vaishno Devi Temple", "location": "Reasi, Jammu & Kashmir", "characteristics": "Hindu pilgrimage cave shrine, Trikuta Mountains, Mata Vaishno Devi", "keywords": ["vaishno devi", "cave shrine", "trikuta", "pilgrimage", "jammu"]},
            {"name": "Shankaracharya Temple", "location": "Srinagar, Kashmir", "characteristics": "Ancient Hindu temple, hilltop, Srinagar, 200 BCE, Jyeshteshwara", "keywords": ["shankaracharya", "srinagar", "hilltop", "ancient", "kashmir"]},
            {"name": "Martand Sun Temple", "location": "Anantnag, Kashmir", "characteristics": "8th century ruined sun temple, Karkota dynasty, Kashmir valley", "keywords": ["martand", "sun temple", "anantnag", "karkota", "kashmir", "ruins"]},
        ]
    },

    "Karnataka": {
        "monuments": [
            {"name": "Hampi", "location": "Bellary, Karnataka", "characteristics": "Vijayanagara ruins, stone chariot, Vittala Temple, UNESCO, boulder landscape", "keywords": ["hampi", "vijayanagara", "vittala", "chariot", "boulders", "karnataka"]},
            {"name": "Mysore Palace", "location": "Mysore, Karnataka", "characteristics": "Indo-Saracenic palace, illuminated at night, Durbar Hall, Wadiyar dynasty", "keywords": ["mysore palace", "indo-saracenic", "illuminated", "durbar", "wadiyar"]},
            {"name": "Badami Cave Temples", "location": "Badami, Karnataka", "characteristics": "Rock-cut cave temples, Chalukya dynasty, 6th century, sandstone", "keywords": ["badami", "cave temples", "chalukya", "6th century", "sandstone"]},
            {"name": "Pattadakal", "location": "Bagalkot, Karnataka", "characteristics": "UNESCO site, Chalukya temples, 8th century, Virupaksha Temple", "keywords": ["pattadakal", "chalukya", "unesco", "virupaksha", "8th century"]},
        ]
    },

    "Kerela": {
        "monuments": [
            {"name": "Padmanabhaswamy Temple", "location": "Thiruvananthapuram, Kerala", "characteristics": "Richest temple world, Vishnu idol, Travancore royal family, Dravidian", "keywords": ["padmanabhaswamy", "richest temple", "vishnu", "travancore", "kerala"]},
            {"name": "Mattancherry Palace", "location": "Kochi, Kerala", "characteristics": "Dutch Palace, Portuguese built, Kerala murals, Ramayana paintings", "keywords": ["mattancherry", "dutch palace", "kochi", "murals", "ramayana", "kerala"]},
            {"name": "Bekal Fort", "location": "Kasaragod, Kerala", "characteristics": "Largest fort Kerala, 17th century, sea-facing, circular bastion", "keywords": ["bekal fort", "kasaragod", "kerala", "largest fort", "sea-facing"]},
        ]
    },

    "Ladakh": {
        "monuments": [
            {"name": "Hemis Monastery", "location": "Leh, Ladakh", "characteristics": "Largest monastery Ladakh, Drukpa Kagyu, annual festival, 17th century", "keywords": ["hemis", "monastery", "ladakh", "drukpa", "festival", "17th century"]},
            {"name": "Thiksey Monastery", "location": "Leh, Ladakh", "characteristics": "12-storey monastery, Maitreya Buddha statue, Tibetan Buddhist, Ladakh", "keywords": ["thiksey", "monastery", "maitreya", "buddha", "ladakh", "12 storey"]},
            {"name": "Leh Palace", "location": "Leh, Ladakh", "characteristics": "17th century palace, Namgyal dynasty, hilltop, Tibetan architecture", "keywords": ["leh palace", "namgyal", "hilltop", "tibetan", "17th century", "ladakh"]},
        ]
    },

    "Madhya_Pradesh": {
        "monuments": [
            {"name": "Khajuraho Temples", "location": "Khajuraho, Madhya Pradesh", "characteristics": "Erotic sculptures, Nagara-style, sandstone, UNESCO, Chandela dynasty", "keywords": ["khajuraho", "sculptures", "nagara", "chandela", "madhya pradesh"]},
            {"name": "Sanchi Stupa", "location": "Sanchi, Madhya Pradesh", "characteristics": "Great Stupa, Buddhist, Ashoka pillar, hemispherical dome, UNESCO", "keywords": ["sanchi", "stupa", "buddhist", "ashoka", "dome"]},
            {"name": "Gwalior Fort", "location": "Gwalior, Madhya Pradesh", "characteristics": "Hilltop fort, Man Singh Palace, blue tiles, Tansen tomb, sandstone", "keywords": ["gwalior fort", "man singh", "blue tiles", "tansen", "madhya pradesh"]},
            {"name": "Orchha Fort", "location": "Orchha, Madhya Pradesh", "characteristics": "Bundela dynasty fort, Jahangir Mahal, Ram Raja Temple, Betwa river", "keywords": ["orchha", "bundela", "jahangir mahal", "ram raja", "betwa"]},
        ]
    },

    "Manipur": {
        "monuments": [
            {"name": "Kangla Fort", "location": "Imphal, Manipur", "characteristics": "Ancient royal capital Manipur, Kangla Sa, sacred site, Imphal river", "keywords": ["kangla fort", "imphal", "manipur", "royal capital", "kangla sa"]},
            {"name": "Shree Govindajee Temple", "location": "Imphal, Manipur", "characteristics": "Vaishnavite temple, twin domes, Manipur royal palace complex", "keywords": ["govindajee", "vaishnavite", "imphal", "manipur", "twin domes"]},
        ]
    },

    "Meghalaya": {
        "monuments": [
            {"name": "Living Root Bridges", "location": "Cherrapunji, Meghalaya", "characteristics": "Natural living bridges, rubber tree roots, Khasi tribe, UNESCO tentative", "keywords": ["root bridges", "cherrapunji", "meghalaya", "khasi", "rubber tree", "living"]},
            {"name": "Nohkalikai Falls", "location": "Cherrapunji, Meghalaya", "characteristics": "Tallest plunge waterfall India, 340m, Meghalaya, turquoise pool", "keywords": ["nohkalikai", "waterfall", "cherrapunji", "meghalaya", "340m", "tallest"]},
        ]
    },

    "Nagaland": {
        "monuments": [
            {"name": "Kohima War Cemetery", "location": "Kohima, Nagaland", "characteristics": "WWII memorial, Battle of Kohima 1944, Commonwealth War Graves", "keywords": ["kohima", "war cemetery", "wwii", "1944", "nagaland", "commonwealth"]},
            {"name": "Dzukou Valley", "location": "Nagaland-Manipur border", "characteristics": "Valley of flowers, seasonal lilies, trekking, Nagaland heritage", "keywords": ["dzukou", "valley", "flowers", "lilies", "nagaland", "trekking"]},
        ]
    },

    "Odisha": {
        "monuments": [
            {"name": "Konark Sun Temple", "location": "Konark, Odisha", "characteristics": "Chariot-shaped temple, 24 wheels, UNESCO, Kalinga architecture, 13th century", "keywords": ["konark", "sun temple", "chariot", "wheels", "kalinga", "odisha"]},
            {"name": "Jagannath Temple", "location": "Puri, Odisha", "characteristics": "Lord Jagannath, Rath Yatra chariot festival, Char Dham, 12th century", "keywords": ["jagannath", "puri", "rath yatra", "char dham", "odisha", "12th century"]},
            {"name": "Lingaraja Temple", "location": "Bhubaneswar, Odisha", "characteristics": "Largest temple Bhubaneswar, Shiva temple, Kalinga architecture, 11th century", "keywords": ["lingaraja", "bhubaneswar", "shiva", "kalinga", "11th century", "odisha"]},
        ]
    },

    "Puducherry": {
        "monuments": [
            {"name": "Auroville", "location": "Puducherry", "characteristics": "Experimental township, Matrimandir golden sphere, Sri Aurobindo, universal town", "keywords": ["auroville", "matrimandir", "golden sphere", "aurobindo", "puducherry"]},
            {"name": "French Quarter Puducherry", "location": "Puducherry", "characteristics": "French colonial architecture, yellow buildings, promenade, Pondicherry", "keywords": ["french quarter", "colonial", "yellow buildings", "promenade", "pondicherry"]},
        ]
    },

    "Punjab": {
        "monuments": [
            {"name": "Golden Temple", "location": "Amritsar, Punjab", "characteristics": "Harmandir Sahib, Sikh holiest shrine, gold-plated, Amrit Sarovar, langar", "keywords": ["golden temple", "harmandir sahib", "amritsar", "sikh", "gold", "amrit sarovar"]},
            {"name": "Jallianwala Bagh", "location": "Amritsar, Punjab", "characteristics": "1919 massacre memorial, bullet marks, eternal flame, Amritsar", "keywords": ["jallianwala bagh", "massacre", "1919", "amritsar", "bullet marks", "memorial"]},
            {"name": "Wagah Border", "location": "Amritsar, Punjab", "characteristics": "India-Pakistan border, flag lowering ceremony, Beating Retreat, patriotic", "keywords": ["wagah border", "india pakistan", "flag ceremony", "beating retreat", "amritsar"]},
        ]
    },

    "Sikkim": {
        "monuments": [
            {"name": "Rumtek Monastery", "location": "Gangtok, Sikkim", "characteristics": "Largest monastery Sikkim, Karma Kagyu, Dharma Chakra Centre, Gangtok", "keywords": ["rumtek", "monastery", "sikkim", "karma kagyu", "gangtok"]},
            {"name": "Pemayangtse Monastery", "location": "Pelling, Sikkim", "characteristics": "One of oldest monasteries Sikkim, Nyingma order, 17th century, Kanchenjunga view", "keywords": ["pemayangtse", "monastery", "sikkim", "nyingma", "kanchenjunga"]},
        ]
    },
}

# ── State-to-monuments mapping — aligned with actual model class names ────────
# Keys MUST match model class names exactly for geographic clue matching
STATE_MONUMENTS = {
    # Direct model class matches
    "Delhi":          ["India Gate", "Red Fort", "Qutub Minar", "Humayun's Tomb", "Lotus Temple"],
    "Madhya_Pradesh": ["Khajuraho Temples", "Sanchi Stupa", "Gwalior Fort", "Orchha Fort"],
    "Karnataka":      ["Hampi", "Mysore Palace", "Badami Cave Temples", "Pattadakal"],
    "Odisha":         ["Konark Sun Temple", "Jagannath Temple", "Lingaraja Temple"],
    "Ladakh":         ["Hemis Monastery", "Thiksey Monastery", "Leh Palace"],
    "Punjab":         ["Golden Temple", "Jallianwala Bagh", "Wagah Border"],
    "Kerela":         ["Padmanabhaswamy Temple", "Mattancherry Palace", "Bekal Fort"],
    "Manipur":        ["Kangla Fort", "Shree Govindajee Temple"],
    "Meghalaya":      ["Living Root Bridges", "Nohkalikai Falls"],
    "Nagaland":       ["Kohima War Cemetery", "Dzukou Valley"],
    "Sikkim":         ["Rumtek Monastery", "Pemayangtse Monastery"],
    "Chandigarh":     ["Rock Garden Chandigarh", "Capitol Complex Chandigarh"],
    "Puducherry":     ["Auroville", "French Quarter Puducherry"],
    "Haryana":        ["Kurukshetra", "Pinjore Gardens"],
    "Jammu_and_Kashmir": ["Vaishno Devi Temple", "Shankaracharya Temple", "Martand Sun Temple"],
    "Arunanchal_Pradesh": ["Tawang Monastery", "Ziro Valley"],
    "Andaman_and_Nicobar_Islands": ["Cellular Jail", "Ross Island", "Baratang Limestone Caves"],
    "Dadra_and_Nagar_Haveli_and_Daman_and_Diu": ["Diu Fort", "Naida Caves"],
    # Broad category classes — map to representative monuments
    "Forts":                      ["Chittorgarh Fort", "Mehrangarh Fort", "Amber Fort", "Red Fort", "Gwalior Fort"],
    "Temples":                    ["Meenakshi Temple", "Brihadeeswarar Temple", "Konark Sun Temple", "Golden Temple"],
    "Palaces":                    ["Mysore Palace", "City Palace Jaipur", "Hawa Mahal", "Leh Palace"],
    "Mughal_Architecture":        ["Taj Mahal", "Red Fort", "Humayun's Tomb", "Fatehpur Sikri"],
    "Monuments_and_Memorials":    ["India Gate", "Gateway of India", "Qutub Minar", "Victoria Memorial"],
    "Buddhist_and_Jain_Heritage": ["Ajanta Caves", "Ellora Caves", "Sanchi Stupa", "Tawang Monastery"],
    "Archaeological_Sites":       ["Hampi", "Mahabalipuram", "Khajuraho Temples", "Pattadakal"],
    "Colonial_Heritage":          ["Victoria Memorial", "Chhatrapati Shivaji Terminus", "Gateway of India"],
    "Ghats_and_Riverfront":       ["Dashashwamedh Ghat", "Har Ki Pauri", "Manikarnika Ghat"],
    "Stepwells_and_Water_Heritage": ["Rani ki Vav", "Chand Baori", "Adalaj Stepwell"],
    "Museums":                    ["Indian Museum", "National Museum", "Salar Jung Museum"],
    "UNESCO_World_Heritage":      ["Taj Mahal", "Ajanta Caves", "Hampi", "Konark Sun Temple"],
}
