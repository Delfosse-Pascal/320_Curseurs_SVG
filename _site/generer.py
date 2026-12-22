# -*- coding: utf-8 -*-
"""Vitralium — générateur du site des 320 vitraux SVG (+ 13 musiques). Prompt v7.

Relance (depuis n'importe où) :  python _site\\generer.py            (tout, inscription comprise)
                                  python _site\\generer.py --sans-inscription
Lit   : Curseurs_SVG/**.svg et musique/*.mp3 — jamais modifiés — via les caches de vitraux.py (tracés, verre, plomb,
        empreintes) et medias.py (sondes, analyses, spectres).
Écrit : index.html, pages/*.html, _site/ambiances.js, _site/donnees.js, _site/spectres/p*.js, _site/verre/b*.js,
        _site/musique.html, puis contrôle le contraste (échec = code de sortie 1) et inscrit le site dans la bibliothèque.
"""
import base64
import bisect
import colorsys
import datetime
import html
import json
import math
import os
import re
import subprocess
import sys
import unicodedata
from urllib.parse import quote

import numpy as np

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

SITE = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SITE)
BUREAU = os.path.normpath(os.path.join(RACINE, ".."))
BIBLIO = os.path.join(BUREAU, "11111111", "_Bibliotheque_Sites")
PAGES = os.path.join(RACINE, "pages")
ID = os.path.basename(RACINE)
AUJOURDHUI = datetime.date.today().isoformat()
PAR_PAGE = 50          # vitraux par baie, au plus
NB_GRAINES = 20
PALETTE = "sunset"     # palette choisie par l'utilisateur (prompt §6.0, réponse du 21-12-2026 : « 🌅 Sunset »)
# Les 10 palettes du prompt (§6.0) : slug, nom, couleurs dominantes (départ, ajustées par ajuster()), fond nuit.
PALETTES = [
    ("inferno", "Inferno", ["#e3261c", "#ff7a1a", "#ffd23f"], "#1a0604"),
    ("volcan", "Volcan", ["#c8141e", "#ff6a13", "#0e0a09"], "#0e0a09"),
    ("neon", "Néon futuriste", ["#8b2cf5", "#ff1fc4", "#ff7ad1"], "#12061f"),
    ("ocean", "Océan", ["#19d3c5", "#00b4f0", "#0b3a7a"], "#03121c"),
    ("nature", "Nature", ["#12b886", "#1f5c3a", "#d9a930"], "#07130c"),
    ("royal", "Royal", ["#4a1782", "#d4af37", "#0b0710"], "#0b0710"),
    ("glacial", "Glacial", ["#f4f9ff", "#b9c3cf", "#7cc6ee"], "#0a141c"),
    ("sunset", "Sunset", ["#ff7b1c", "#ff5e62", "#ff8fb8", "#7a3fa3"], "#1a0a14"),
    ("elegance", "Élégance", ["#c8783a", "#2f3137", "#0c0c0e"], "#0c0c0e"),
    ("galaxie", "Galaxie", ["#2e1d7a", "#7c3aed", "#ff5fd2"], "#07051a"),
]
PLOMB, CREME, SOLEIL = "#1a0a14", "#fff4e6", "#ffd27a"   # couleurs fixes de l'univers (crépuscule, lumière, disque solaire)

sys.path.insert(0, SITE)
import medias  # noqa: E402  (mesures audio et cache)
import vitraux  # noqa: E402  (tracés, verre et plomb des SVG)

MODULES = {
    "galaxie": True, "curseur": True, "dock": True, "roue": True, "inondation": True, "lumiere": True, "aurore": True,
    "revelations": True, "camera": True, "decodage": True, "barre": True, "console": True, "allumage": True, "veille": True,
    "mur": True, "carte": True, "spectacle": True, "spectre": True, "onde": True, "ruban": True, "du_jour": True,
    "narration": False, "png": True, "garde_fou": True,
    "eclate": True, "rosace": True, "verrier": True,
    "forge": False, "croquis": False, "sextuors": False, "carotte": False,
    "eventail": False, "maillage": False, "atelier": False, "laboratoire": False, "synesthesie": False, "pupitre": False,
    "capteurs": False, "ia_locale": False, "sons": False, "hud": False, "verre": True, "inclinaison": False,
}

# Familles et titres français, écrits à la main pour les 295 noms de base (« Gold_Medal » de « Gold_Medal_Svgrepo_Com_2.svg »).
FAMILLES = [("poissons", "Poissons"), ("recompenses", "Trophées et médailles"), ("robots", "Robots et technologies"),
            ("sante", "Santé et soins"), ("fruits", "Fruits et cuisine"), ("ecole", "École et savoir"),
            ("textiles", "Textiles et entretien"), ("reseau", "Réseau, code et données"), ("appareils", "Appareils"),
            ("commerce", "Commerce et argent"), ("maison", "Maison et loisirs"), ("lieux", "Lieux et transports"),
            ("interface", "Interface et commandes")]
TITRES_BRUT = """
[poissons]
Cartoon_Fish_Drawing=Poisson de dessin animé
Curved_Eel_Illustration=Anguille ondulante
Eel_Shape_Fish=Poisson en anguille
Fish_Group_Design=Banc de poissons
Fish_Jumping_Out_Of_Water=Poisson qui saute hors de l’eau
Fish_Outline=Contour de poisson
Fish_Swimming=Poisson qui nage
Fish_With_Eye=Poisson à l’œil
Fish_With_Fins=Poisson à nageoires
Fish_With_Stripes=Poisson rayé
Flat_Fish_Shape=Poisson plat
Long_Fish_Design=Poisson long stylisé
Long_Fish=Poisson long
Outline_Of_A_Fish=Silhouette de poisson
Playful_Fish_Image=Poisson espiègle
Pointed_Fish=Poisson pointu
Round_Fish_Illustration=Poisson rond
Shark_Fin_Illustration=Aileron de requin
Shark_Silhouette=Silhouette de requin
Side_Fish=Poisson de profil
Side_View_Of_A_Fish=Poisson vu de côté
Simple_Fish=Poisson simple
Simplistic_Fish=Poisson minimaliste
Slim_Fish_Silhouette=Poisson effilé
Small_Fish_Outline=Petit poisson en contour
Small_Fish=Petit poisson
Small_Fish_With_Fin=Petit poisson à nageoire
Stylized_Fish_Design=Poisson stylisé
Stylized_Fish=Poisson graphique
Torpedo_Fish=Poisson torpille
Wide_Fish_Profile=Poisson large de profil
[recompenses]
Activity_Badge=Badge d’activité
Another_Award=Autre récompense
Award_And_Badge=Récompense et badge
Award_Certificate_With_Ribbon=Certificat à ruban
Award_Ribbon=Ruban d’honneur
Award=Récompense
Award_Trophy=Trophée
Award_With_Ribbon=Récompense à ruban
Award_With_Shield=Récompense au blason
Award_With_Star=Récompense étoilée
Certificate_Award_With_Ribbon=Diplôme d’honneur à ruban
Crown_Symbol=Couronne
Diploma_Certificate_With_Ribbon=Diplôme à ruban
Globe_Trophy_For_Winners=Trophée au globe
Gold_Medal=Médaille d’or
Gold_Trophy_With_Star=Trophée d’or étoilé
Level=Niveau
Medal_With_Ribbon=Médaille au ruban
Ranking=Classement
Rd_Place_Medal=Médaille de la 3ᵉ place
Second_Place_Medal=Médaille de la 2ᵉ place
St_Place_Medal=Médaille de la 1ʳᵉ place
Star_Medal=Médaille étoile
Throne=Trône
Treasure_Chest=Coffre au trésor
Trophy_With_Star=Trophée à l’étoile
[robots]
Ai_Robot=Robot à IA
Algorithm=Algorithme
Artificial_Intelligence_Concept=Idée d’intelligence artificielle
Artificial_Intelligence=Intelligence artificielle
Autonomous_Vehicle=Véhicule autonome
Cyborg=Cyborg
D_Cutting=Découpe 3D
D_Printer=Imprimante 3D
Deep_Learning_Network=Réseau d’apprentissage profond
Hologram_Display=Écran holographique
Innovation_Light_Bulb=Ampoule de l’innovation
Lifter_Robot=Robot de levage
Robot_Character=Personnage robot
Robot_Dog=Chien robot
Robot_Hand=Main robotique
Robot=Robot
Robotic_Arm=Bras robotique
Robotic_Leg=Jambe robotique
Science_And_Technology=Science et technologie
Voice_Control=Commande vocale
Vr_Glasses=Lunettes de réalité virtuelle
[sante]
Ambulance_Vehicle=Ambulance
Bandage=Pansement
Blood_Transfusion=Transfusion sanguine
Doctor=Médecin
Emergency_Ambulance_Vehicle=Ambulance d’urgence
First_Aid_Kit=Trousse de secours
Head_Profile=Tête de profil
Heart_Rate=Fréquence cardiaque
Heartbeat_Monitor=Moniteur cardiaque
Hospital_Bed=Lit d’hôpital
Hospital_Building=Bâtiment d’hôpital
Hospital=Hôpital
Lungs=Poumons
Medical_Care_Symbol=Symbole des soins
Medical_Certificate=Certificat médical
Medical_Cross=Croix médicale
Medication_Bottle=Flacon de médicament
Nose=Nez
Nurse=Soins infirmiers
Pill_Bottle_With_Pills=Flacon de comprimés
Pill_Variant=Gélule
Pill_With_A_Broken_Circle=Comprimé sécable
Pills=Comprimés
Prescription_Medication_Bottle=Médicament sur ordonnance
Prescription_Pad=Bloc d’ordonnances
Stethoscope=Stéthoscope
Surgeon=Chirurgien
Surgery=Chirurgie
Thermometer=Thermomètre
Vaccine=Vaccin
Virus=Virus
[fruits]
Alcoholic_Beverages=Boissons alcoolisées
Apple=Pomme
Banana=Banane
Beverages=Boissons
Cherry=Cerises
Cuisine=Cuisine
Fresh_Produce=Produits frais
Fruit=Fruit
Fruits=Fruits
Hot_Pot=Fondue chinoise
Kiwi=Kiwi
Lychee=Litchi
Mango=Mangue
Mangosteen=Mangoustan
Melon=Melon
Orange=Orange
Peach=Pêche
Pear=Poire
Pineapple=Ananas
Rice_And_Grains=Riz et céréales
Seafood=Fruits de mer
Snacks=En-cas
Tomato=Tomate
Watermelon=Pastèque
Western_Cuisine=Cuisine occidentale
[ecole]
Brain_Challenge=Défi cérébral
Calculator=Calculatrice
Education_Textbook=Manuel scolaire
Educational_Degree_Plan=Parcours de diplôme
Exam_Preparation=Préparation aux examens
Gre=GRE, test d’admission
Lesson_Plan_Design=Plan de cours
Observation_Record=Carnet d’observation
School=École
Stationery=Papeterie
Teaching_Experiment=Expérience en classe
Teaching_Reflection=Réflexion pédagogique
Teaching_Task=Tâche d’enseignement
Teaching_Training=Formation des enseignants
[textiles]
Anti_Mite=Anti-acariens
Anti_Static=Antistatique
Antimicrobial_Fabric=Tissu antimicrobien
Breathable=Respirant
Class_A_Standard=Norme de classe A
Cloud_Softness=Douceur de nuage
Cotton_Feel_Shine=Toucher coton lustré
Feather_Light=Léger comme une plume
Flat_Drying=Séchage à plat
Formaldehyde=Formaldéhyde
Glossy_Texture=Texture brillante
Graphene=Graphène
Hand_Wash_Only=Lavage à la main uniquement
High_Elastic_Wrap=Maintien très élastique
Machine_Washable=Lavable en machine
Moisture_Wicking=Évacue l’humidité
Not_Machine_Washable=Non lavable en machine
Plant_Fiber=Fibre végétale
Three_Layer_Waterproof=Imperméable trois couches
Waterproof_Fabric=Tissu imperméable
Wrinkle_Resistant=Infroissable
[reseau]
Analyze_Ip_Ranges=Analyse des plages IP
Analyze=Analyser
Arp_Information=Informations ARP
Attached_Devices=Appareils connectés
Binary_Code=Code binaire
Biometric_Security=Sécurité biométrique
Chart=Graphique
Coding=Programmation
Computing=Calcul informatique
Cpu_Chip=Puce de processeur
Custom_Monitoring_Items=Points de surveillance
Dashboard=Tableau de bord
Data=Données
Database=Base de données
Device_Details=Détails de l’appareil
Fingerprint_Scanner=Lecteur d’empreintes
Hot_Spot=Point d’accès Wi-Fi
Ilink_Status=État de la liaison iLink
Ip_Overview=Vue d’ensemble IP
Ipsec=IPsec
Nat_Information=Informations NAT
Runtime_Info=Infos d’exécution
Server=Serveur
Session_Count=Nombre de sessions
Storage=Stockage
Terminal_Overview=Vue du terminal
Traffic_Analysis=Analyse du trafic
[appareils]
Charging_Battery=Batterie en charge
Laptop_Computer=Ordinateur portable
Mobile_Device=Appareil mobile
Mobile_Devices=Appareils mobiles
Phone=Téléphone
Remote_Control=Télécommande
Smartphone=Smartphone
Smartwatch=Montre connectée
[commerce]
Bank_Card=Carte bancaire
Briefcase=Porte-documents
Charity_Sales=Vente solidaire
Convenience_Store=Supérette
Financial_Times=Actualité financière
Gift_Box=Boîte cadeau
Gift=Cadeau
Gift_Voucher=Bon cadeau
Insurance=Assurance
Investment_Strategies=Stratégies d’investissement
Invite_Rewards=Parrainage récompensé
Member=Membre
Newbie_Benefits=Avantages de bienvenue
Pending_Delivery=Livraison en attente
Promotion=Promotion
Recharge_Center=Centre de recharge
Recharge=Recharge
Red_Packet=Enveloppe rouge
Repayment_Date=Date de remboursement
Rise=Hausse
Risk_Assessment=Évaluation des risques
Shopping=Achats
Supermarket=Supermarché
Transfer=Virement
Withdrawal=Retrait
[maison]
Baby_And_Maternity=Bébé et maternité
Beauty_And_Skincare=Beauté et soins de la peau
Flowers_And_Green_Plants=Fleurs et plantes vertes
Furniture_And_Daily_Goods=Meubles et objets du quotidien
Home_Appliances=Électroménager
Household_Items=Articles ménagers
Personal_Care_And_Cleaning=Hygiène et entretien
Pet_Supplies=Animalerie
Volleyball=Volley-ball
[lieux]
Building=Immeuble
Hotel=Hôtel
Localization=Localisation
Location=Position
Movie_Theater=Salle de cinéma
Nearby_Location_Indicator=À proximité
Signpost=Panneau indicateur
Taxi_Service=Taxi
Used_Car=Voiture d’occasion
[interface]
About_Us=À propos de nous
Account_Management=Gestion du compte
Alert=Alerte
Attention=Attention
Calendar=Calendrier
Chat_Bubble=Bulle de discussion
Check_In=Enregistrement
Comment=Commentaire
Customer_Service_Consultation=Service client
Delete=Supprimer
Details=Détails
Dialogue=Dialogue
Edit=Modifier
Emojis=Émojis
Export=Exporter
Eye=Œil
Faqs=Questions fréquentes
Feedback=Avis
File_List=Liste de fichiers
File=Fichier
Filter=Filtre
Flag_Banner=Bannière
Help_Center=Centre d’aide
Hit=Succès
Image_Placeholder=Image en attente
Import=Importer
Information=Information
Lock_Symbol=Cadenas
Me=Moi
Messages=Messages
My_Recommendations=Mes recommandations
Newbie_Guide=Guide du débutant
Notification=Notification
Play=Lecture
Privacy_Policy=Confidentialité
Repair_Gear=Engrenage de réparation
Restart=Redémarrer
Sad_Emotion=Émotion triste
Search=Recherche
Select=Sélectionner
Settings_Gear=Engrenage des réglages
Settings=Réglages
Survey=Enquête
Tap=Toucher
Time=Heure
Tool=Outil
Verified_Document=Document vérifié
Voice=Voix
"""
TITRES, FAM_DE = {}, {}
_fam = None
for _l in TITRES_BRUT.strip().splitlines():
    if _l.startswith("["):
        _fam = [f[0] for f in FAMILLES].index(_l.strip("[]"))
    else:
        _b, _t = _l.split("=", 1)
        assert _b not in TITRES, _b
        TITRES[_b], FAM_DE[_b] = _t, _fam
TOUTES_FAMILLES = FAMILLES
STRATES = []   # les 7 baies (slug, nom), remplies par main() ; nom gardé du socle (caméléon, console, carte)

NOMS_COULEURS = [
    ("bleu nuit", "#191970"), ("bleu marine", "#1b2a5c"), ("bleu roi", "#2b4fd8"), ("bleu outremer", "#3f51b5"),
    ("bleu azur", "#2f9bff"), ("bleu ciel", "#87ceeb"), ("bleu pervenche", "#a8b4f0"), ("bleu glacier", "#cfe3f5"),
    ("bleu pétrole", "#155a72"), ("bleu acier", "#4682b4"), ("bleu ardoise", "#3e5068"), ("bleu cobalt", "#004e92"),
    ("turquoise", "#30d5c8"), ("cyan", "#00c8e0"), ("aigue-marine", "#7fe0d0"), ("vert d’eau", "#9fe2c8"), ("bleu sarcelle", "#0f7c80"),
    ("vert émeraude", "#16a37a"), ("vert menthe", "#4ccb9a"), ("vert jade", "#2f9e83"), ("vert sapin", "#0d4a3c"), ("vert forêt", "#245c3a"),
    ("vert sauge", "#86b08a"), ("vert pomme", "#6cc644"), ("vert anis", "#b8e65a"), ("vert tilleul", "#d4f07a"), ("vert olive", "#6b7a2a"),
    ("jaune citron", "#f5e52a"), ("jaune soleil", "#ffd200"), ("jaune paille", "#ede08a"), ("jaune moutarde", "#d9a521"),
    ("or", "#e6b422"), ("miel", "#e8a33d"), ("orange", "#f7931e"), ("mandarine", "#ff8a3d"), ("abricot", "#fbb48a"),
    ("pêche", "#ffd2b0"), ("saumon", "#fa8f78"), ("corail", "#ff6f61"), ("vermillon", "#e8371c"), ("rouge vif", "#e81e2c"),
    ("rouge framboise", "#d6254d"), ("carmin", "#b01030"), ("bordeaux", "#6a1530"), ("lie-de-vin", "#7a2e4d"),
    ("prune", "#5e2750"), ("aubergine", "#3b1c3a"), ("rose bonbon", "#f45db0"), ("rose fuchsia", "#ff0090"),
    ("rose framboise", "#e0457b"), ("rose poudré", "#f2c4ce"), ("vieux rose", "#c48a8f"), ("magenta", "#e100c8"),
    ("orchidée", "#c060c0"), ("mauve", "#b48ccf"), ("lavande", "#c6b8f2"), ("lilas", "#dcc6f5"), ("violet", "#7f00ff"),
    ("améthyste", "#9b59d0"), ("pourpre", "#6a2c91"), ("indigo", "#3a0ca3"), ("violet nuit", "#2a1f5c"),
    ("blanc", "#f7f7f7"), ("gris perle", "#dcdde2"), ("gris tourterelle", "#a59f97"), ("gris", "#808080"), ("gris ardoise", "#4a4e57"),
    ("anthracite", "#333333"), ("noir", "#0c0c0c"),
    ("sable", "#d4a574"), ("caramel", "#c2864f"), ("havane", "#a67c52"), ("chocolat", "#5a3420"), ("braise", "#c8431f"),
    ("ambre", "#e0901a"), ("cuivre", "#b86b3a"), ("bronze", "#9a7a3a"), ("céladon", "#9ec9a8"), ("glycine", "#9f8fd8"),
]


# ------------------------------------------------------------------------------------------------ couleurs
def hx(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def lum(c):
    r, g, b = (lin(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def mix(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def oklab(c):
    r, g, b = (lin(x) for x in c)
    l_ = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m_ = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s_ = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (x ** (1 / 3) for x in (l_, m_, s_))
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def chroma(c):
    _, a, b = oklab(c)
    return math.hypot(a, b)


def oklch_rgb(L, C, h):
    """OKLCH → sRGB 0–255, chroma réduite jusqu'à entrer dans la gamme."""
    for _ in range(40):
        a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
        l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
        m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
        s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
        rgb = (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
               -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
               -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)
        if all(-1e-4 <= v <= 1.0001 for v in rgb):
            return tuple(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055) for v in (max(0, min(1, x)) for x in rgb))
        C *= 0.9
    return (L * 255,) * 3


def dist(a, b):
    return math.dist(oklab(a), oklab(b))


def hls(h, l, s):
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return hx(hexa((r * 255, g * 255, b * 255)))


def vers_hls(c):
    return colorsys.rgb_to_hls(*(x / 255 for x in c))


assert abs(ratio((255, 255, 255), (0, 0, 0)) - 21) < 1e-6 and hexa(hx("#13547a")) == "#13547a"
assert dist(oklch_rgb(0.7, 0.1, 140), oklch_rgb(0.7, 0.1, 140)) == 0 and hexa(oklch_rgb(1, 0, 0)) == "#ffffff"
NC_LAB = [(n, oklab(hx(h))) for n, h in NOMS_COULEURS]


def nom_couleur(c):
    o = oklab(c)
    return min(NC_LAB, key=lambda n: math.dist(o, n[1]))[0]


def de(nom):
    return ("de l’" if nom[0].lower() in "aeiouyéèh" else "du ") + nom


def le(nom):
    return ("l’" if nom[0].lower() in "aeiouyéèh" else "le ") + nom


assert de("or") == "de l’or" and le("ambre") == "l’ambre" and le("bleu ciel") == "le bleu ciel"


def nombre(x, d=1):
    s = f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",")
    return s[:-2] if d == 1 and s.endswith(",0") else s


def duree_fr(s):
    if s < 60:
        return f"{nombre(s, 1 if s < 10 else 0)} s"
    if s < 3600:
        return f"{int(s // 60)} min {int(round(s % 60)):02d} s"
    return f"{int(s // 3600)} h {int(s % 3600 // 60):02d} min"


def mmss(s):
    s = int(round(s))
    return f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}" if s >= 3600 else f"{s // 60}:{s % 60:02d}"


assert duree_fr(4.24) == "4,2 s" and duree_fr(131) == "2 min 11 s" and nombre(1771, 0) == "1\u202f771" and mmss(4596) == "1:16:36"


# ------------------------------------------------------------------------------------------------ vitraux
RE_D = re.compile(r"[MmLlHhVvCcSsQqTtAaZz0-9eE.,\s+-]+")


def base_de(fichier):
    """« Gold_Medal_Svgrepo_Com_2.svg » → (« Gold_Medal », « 2 »)."""
    m = re.fullmatch(r"(.+?)_Svgrepo_Com(?:_(\d+))?\.svg", fichier)
    return (m.group(1), m.group(2) or "") if m else (os.path.splitext(fichier)[0], "")


def nom_icone(fichier):
    b, v = base_de(fichier)
    return TITRES.get(b, b.replace("_", " ")) + (f" ({v})" if v else "")


assert nom_icone("Gold_Medal_Svgrepo_Com_2.svg") == "Médaille d’or (2)" and nom_icone("Fish_Svgrepo_Com.svg") == "Fish"


def teinte(c):
    L, a, b = oklab(c)
    return math.degrees(math.atan2(b, a)) % 360


def lire_icones():
    chemin = os.path.join(SITE, "cache", "vitraux.json")
    subprocess.run([sys.executable, os.path.join(SITE, "vitraux.py")], check=True)   # il garde son cache tant que les SVG et les mesures n'ont pas changé
    cache = json.load(open(chemin, encoding="utf-8"))
    manque = sorted({base_de(r.rsplit("/", 1)[1])[0] for r in cache} - set(TITRES))
    assert not manque, f"titres manquants dans TITRES_BRUT : {manque}"
    ics = []
    for rel, m in cache.items():
        dossier, fichier = rel.rsplit("/", 1)
        for d, f in m["pieces"]:   # tracés injectés tels quels dans du JS : seulement des chiffres et des commandes de chemin
            assert vitraux.RE_HEX.match(f) and RE_D.fullmatch(d), rel
        plombs = [f for _, f in m["pieces"] if vitraux.plomb(f)]
        dom = [hx(c) for c, _ in m["verres"]]
        if not dom:   # grisaille : tout est plomb, on garde ses vraies couleurs (les plus fréquentes)
            dom = [hx(f) for f in sorted(set(plombs), key=lambda f: -plombs.count(f))]
        while len(dom) < 3:   # moins de 3 couleurs : variantes plus claire / plus sombre de la première
            dom.append(hx(hexa(mix(dom[0], (255, 255, 255) if len(dom) == 1 else (0, 0, 0), 0.35))))
        vif = max(dom, key=chroma)
        autre = max((c for c in dom if c is not vif), key=lambda c: dist(c, vif) * min(1.0, chroma(c) / 0.05))
        if chroma(autre) < 0.05 and chroma(vif) >= 0.05:   # seconde couleur grise : teinte voisine de la vive (thèmes moins ternes)
            Lv, av, bv = oklab(vif)
            autre = hx(hexa(oklch_rgb(Lv, math.hypot(av, bv) * 0.85, math.degrees(math.atan2(bv, av)) + 50)))
        ics.append({"rel": rel, "dossier": dossier, "fichier": fichier, "nom": nom_icone(fichier), "famille": FAM_DE[base_de(fichier)[0]],
                    "c": [hexa(c) for c in dom[:3]], "vif": hexa(vif), "autre": hexa(autre), "w": 128, "h": 128, "planche": False, "logo": False,
                    "ov": m["cadre"], "cov": m["cov"], "L": m["L"], "C": m["C"], "forme": m["forme"], "ent": m["ent"], "plomb": m["plomb"],
                    "vb": " ".join(f"{x:g}" for x in m["vb"]), "pieces": m["pieces"], "n": len(m["pieces"]), "np": len(plombs),
                    "nv": len(m["verres"])})
    ics.sort(key=lambda i: i["rel"].lower())
    for k, i in enumerate(ics):
        i["k"], i["num"], i["id"] = k, k + 1, f"i{k + 1}"
    return ics


def carte(ics):
    """ACP de l'empreinte de chaque vitrail → 2 axes ; 3 cousins = plus proches voisins sur 24 axes.
    Empreinte : couverture et clarté sur 8 × 8 (128), couleurs du verre en OKLab (9), part du plomb, nombre de pièces, entropie."""
    X = []
    for i in ics:
        lab = [x * 2.0 for c in i["c"] for x in oklab(hx(c))]
        X.append(list(i["forme"]) + lab + [i["plomb"] * 2, math.log1p(i["n"]) / math.log(72) * 2, i["ent"] / 4])
    X = np.array(X, dtype=np.float32)
    X -= X.mean(0)
    U, sv, Vt = np.linalg.svd(X, full_matrices=False)
    P = X @ Vt[:24].T
    xy = P[:, :2] / np.abs(P[:, :2]).max(0)
    var = sv ** 2 / (sv ** 2).sum()
    # légende des axes : le trait lisible le plus corrélé à chaque composante (signe compris)
    traits = {("verre sombre", "verre clair"): [i["L"] for i in ics], ("verre gris", "verre vif"): [i["C"] for i in ics],
              ("verre bleu", "verre doré"): [oklab(hx(i["vif"]))[2] for i in ics], ("peu de plomb", "beaucoup de plomb"): [i["plomb"] for i in ics],
              ("peu de pièces", "beaucoup de pièces"): [i["n"] for i in ics], ("dessin léger", "dessin plein"): [i["cov"] for i in ics]}
    carte.axes = []
    for ax in (0, 1):
        r = {k: float(np.corrcoef(xy[:, ax], v)[0, 1]) for k, v in traits.items()}
        k = max(r, key=lambda k: abs(r[k]))
        carte.axes.append(k if r[k] > 0 else k[::-1])
    n2 = (P ** 2).sum(1)
    D = n2[:, None] + n2[None, :] - 2 * P @ P.T
    np.fill_diagonal(D, np.inf)
    for k, i in enumerate(ics):
        v = np.argpartition(D[k], 3)[:3]
        i["cousins"] = [int(j) for j in v[np.argsort(D[k, v])]]
        i["x"], i["y"] = int(round((xy[k, 0] + 1) * 500)), int(round((xy[k, 1] + 1) * 500))
    return float(var[0] + var[1])


ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]


def baies(ics):
    """7 baies de ≤ 50 vitraux : 6 baies rangées par la teinte du verre dominant (coupées au plus grand vide du cercle
    des teintes, pour ne jamais séparer une même couleur), puis la grisaille (verre absent ou presque gris)."""
    gris = sorted((i for i in ics if chroma(hx(i["vif"])) < 0.045), key=lambda i: chroma(hx(i["vif"])))[:PAR_PAGE]
    ids_gris = {i["k"] for i in gris}
    vifs = [i for i in ics if i["k"] not in ids_gris]
    assert len(vifs) <= 6 * PAR_PAGE, "trop de vitraux colorés pour 6 baies"
    h = sorted(teinte(hx(i["vif"])) for i in vifs)
    ecarts = [((h[(j + 1) % len(h)] - h[j]) % 360, h[(j + 1) % len(h)]) for j in range(len(h))]
    depart = max(ecarts)[1]
    vifs.sort(key=lambda i: ((teinte(hx(i["vif"])) - depart) % 360, -oklab(hx(i["vif"]))[0]))
    lots = [vifs[round(j * len(vifs) / 6):round((j + 1) * len(vifs) / 6)] for j in range(6)] + [sorted(gris, key=lambda i: -oklab(hx(i["c"][0]))[0])]
    res = []
    for b, lot in enumerate(lots):
        if b < 6:
            hs = sorted((teinte(hx(i["vif"])) - depart) % 360 for i in lot)   # teinte médiane, nommée en couleur pure
            nom = nom_couleur(oklch_rgb(0.68, 0.16, (hs[len(hs) // 2] + depart) % 360))
        else:
            nom = "grisaille et plomb"
        for i in lot:
            i["strate"] = i["galerie"] = b
        res.append({"slug": f"baie-{b + 1}", "nom": f"Baie {ROMAINS[b]} — {nom}", "court": nom, "lot": lot, "fichier": f"baie-{b + 1}.html"})
    assert sum(len(r["lot"]) for r in res) == len(ics) and all(len(r["lot"]) <= PAR_PAGE for r in res)
    return res


def paquets_verre(ics, nb):
    """Tracés réels (plomb et verre) de chaque baie : _site/verre/bN.js, chargés à la demande (éclaté, atelier)."""
    dossier = os.path.join(SITE, "verre")
    os.makedirs(dossier, exist_ok=True)
    actuels, total = set(), 0
    for b in range(nb):
        lignes = [f"window.VERRES[{i['k']}]=" + json.dumps([i["vb"], [[d, f, int(vitraux.plomb(f))] for d, f in i["pieces"]]], separators=(",", ":")) + ";"
                  for i in ics if i["strate"] == b]
        nom = f"b{b + 1}.js"
        ecrire(os.path.join(dossier, nom), "/* Généré par generer.py — tracés des vitraux de la baie (viewBox, [chemin, couleur, plomb ?]). Chargé à la demande. */\n"
               "window.VERRES=window.VERRES||{};\n" + "\n".join(lignes) + "\n")
        actuels.add(nom)
        total += os.path.getsize(os.path.join(dossier, nom))
    for f in os.listdir(dossier):
        if f.endswith(".js") and f not in actuels:
            os.remove(os.path.join(dossier, f))
    return len(actuels), total


# ------------------------------------------------------------------------------------------------ musiques
def nom_musique(rel):
    b = os.path.splitext(os.path.basename(rel))[0]
    b = re.sub(r"^0\s+", "", b)                     # « 0 A les mots » : le 0 ne sert qu'au classement
    return re.sub(r"\s*\(\d+kbit_\w+\)$", "", b).strip()


def lire_sons():
    if not os.path.isfile(os.path.join(medias.CACHE, "analyses.json")):
        medias.sondes()
        medias.analyses()
    sondes = medias.lire_json("sondes.json", {})
    analyses = medias.lire_json("analyses.json", {})
    assert sondes and len(analyses) == len(sondes), "cache incomplet : lancer python _site/medias.py sondes puis analyses"
    sons = []
    for rel, s in sorted(sondes.items(), key=lambda x: nom_musique(x[0]).lower()):
        a = analyses[rel]
        e = a["empreinte"]
        b = np.array(e["bandes"])
        t = s["tags"]
        artiste = re.sub(r"\s*-\s*Topic$", "", t.get("artist") or "").strip() or None
        titre = "".join(ch for ch in (t.get("title") or "") if ord(ch) < 0x1F000).strip()
        sons.append({"id": f"m{len(sons) + 1}", "cache": s["id"], "rel": rel, "nom": nom_musique(rel), "artiste": artiste,
                     "titre": titre if titre and titre.lower() != nom_musique(rel).lower() else None,
                     "duree": e["duree"] or s["duree"], "poids": s["poids"], "bandes": b, "reg": float((b * np.arange(16)).sum()),
                     "pic": int(b.argmax()), "plat": e["platitude"], "rms": e["rms_db"], "pics": a["pics"]})
    for s in sons:   # couleur spectrale : teinte = registre, chroma = tonalité, clarté = intensité
        teinte = lambda idx: 25 + max(0.0, min(1.0, (idx - 2) / 12)) * 285
        ton = max(0.0, min(1.0, 1 - math.sqrt(max(s["plat"], 0)) / 0.6))
        L = 0.6 + 0.2 * max(0.0, min(1.0, (s["rms"] + 40) / 30))
        C = 0.05 + 0.13 * ton
        h1, h2 = teinte(s["reg"]), teinte(s["pic"])
        if abs(h1 - h2) < 30:
            h2 = h1 + (60 if h1 < 200 else -60)
        s["c1"], s["c2"] = hexa(oklch_rgb(L, C, h1)), hexa(oklch_rgb(L - 0.08, C * 0.9, h2))
        s["flocon"] = [round(float(x), 3) for x in np.sqrt(s["bandes"] / (s["bandes"].max() + 1e-9))]
    return sons


# ------------------------------------------------------------------------------------------------ ambiances (thèmes)
AURORE = 0.16    # voile du moteur de lumière / de l'aurore au fond de page
VERRE = 0.12     # transparence des panneaux de verre


def lum_np(rgb):
    v = rgb / 255
    v = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return v @ np.array([0.2126, 0.7152, 0.0722])


def lums(fonds, T=None):
    """Luminances triées (dédoublonnées) des fonds fixes + des voiles de lumière et de verre teintés par chaque couleur de T."""
    L = [lum(f) for f in fonds]
    if T is not None:
        f, c = np.array(fonds[0], float), np.array(fonds[1], float)
        L += lum_np(f * (1 - AURORE) + T * AURORE).tolist() + lum_np(c * (1 - VERRE) + T * VERRE).tolist()
    return sorted(set(round(x, 7) for x in L))


def pire(c, L):
    """Ratio minimal de c contre une liste triée de luminances de fond (le pire fond est celui de luminance la plus proche)."""
    lc = lum(c)
    i = bisect.bisect(L, lc)
    return min((max(lc, l) + 0.05) / (min(lc, l) + 0.05) for l in L[max(0, i - 1):i + 1])


def ajuster(c, L, cible, sens):
    h, l, s = vers_hls(c)
    for _ in range(120):
        col = hls(h, l, s)
        if pire(col, L) >= cible:
            return col
        l = min(1.0, max(0.0, l + 0.01 * sens))
    col = (255, 255, 255) if sens > 0 else (0, 0, 0)
    assert pire(col, L) >= cible, (hexa(c), cible)
    return col


def ambiance(c1, c2, T, fond_nuit=None):
    if chroma(c2) > chroma(c1):
        c1, c2 = c2, c1
    h0, _, s0 = vers_hls(c1)
    res = {}
    for mode in ("jour", "nuit"):
        if mode == "nuit":   # nef au crépuscule (fond imposé par une palette : son « fond nuit »)
            fond, carte_, sens = hls(h0, 0.065, min(s0, 0.55)), hls(h0, 0.12, min(s0, 0.45)), +1
            if fond_nuit:
                fond = hx(fond_nuit)
                carte_ = mix(mix(fond, (255, 255, 255), 0.06), c1, 0.08)
            texte0, bord0 = hls(h0, 0.93, 0.35), hls(h0, 0.5, 0.3)
        else:                # verrière en plein jour
            fond, carte_, sens = hls(h0, 0.95, min(s0, 0.55)), hls(h0, 0.985, 0.5), -1
            texte0, bord0 = hls(h0, 0.13, 0.5), hls(h0, 0.5, 0.3)
        L = lums([fond, carte_], T)
        texte = ajuster(texte0, L, 7.0, sens)
        a1 = ajuster(c1, L, 4.8, sens)
        a2 = ajuster(c2, L, 3.3, sens)
        Lb = lums([fond, carte_])
        bord = ajuster(bord0, Lb, 3.0, sens)
        res[mode] = [hexa(x) for x in (fond, carte_, texte, a1, a2, bord)]
        res[mode + "_min"] = {"texte": pire(texte, L), "accent1": pire(a1, L), "accent2": pire(a2, L),
                              "bordure": pire(bord, Lb), "fond/accent1": ratio(fond, a1)}
    return res


def graines(ics):
    """≤ 40 graines tirées des couleurs vives des icônes (point le plus éloigné en OKLab), rangées par teinte."""
    cand = [i for i in ics if 0.08 <= chroma(hx(i["vif"])) and 0.35 <= oklab(hx(i["vif"]))[0] <= 0.88 and i["cov"] > 0.08 and not i["planche"]
            and len(i["nom"]) >= 4 and not i["nom"][0].isdigit()]
    pts = np.array([oklab(hx(i["vif"])) + tuple(0.5 * x for x in oklab(hx(i["autre"]))) for i in cand])
    depart = int(np.argmax([chroma(hx(i["vif"])) for i in cand]))   # la plus vive : aucune couleur imposée
    choix, d = [depart], np.full(len(cand), np.inf)
    while len(choix) < min(NB_GRAINES, len(cand)):
        d = np.minimum(d, np.linalg.norm(pts - pts[choix[-1]], axis=1))
        choix.append(int(d.argmax()))
    g = [cand[k] for k in choix]
    g.sort(key=lambda i: (vers_hls(hx(i["vif"]))[0] * 360 - 20) % 360)
    return g


def palettes(T):
    res = {}
    for slug, nom, cs, fn in PALETTES:
        tri = sorted(cs, key=lambda c: -chroma(hx(c)))
        res[slug] = {"n": f"Palette {nom}", "g": cs, "a": ambiance(hx(tri[0]), hx(tri[1]), T, fn), "p": 1}
    return res


def nom_graine(i):
    nom = i["nom"] if len(i["nom"]) <= 30 else i["nom"][:29].rstrip() + "…"
    return f"{nom_couleur(hx(i['vif'])).capitalize()} · {nom}"


def strates_graines(ics, grs):
    """Chaque icône vive vote pour sa graine la plus proche ; la baie prend la graine la plus votée (caméléon)."""
    G = np.array([oklab(hx(g["vif"])) for g in grs])
    votes = {}
    for i in ics:
        if chroma(hx(i["vif"])) < 0.06:
            continue
        k = int(np.argmin(np.linalg.norm(G - np.array(oklab(hx(i["vif"]))), axis=1)))
        votes.setdefault(i["strate"], {}).setdefault(k, 0)
        votes[i["strate"]][k] += 1
    total = {}
    for v in votes.values():
        for k, c in v.items():
            total[k] = total.get(k, 0) + c
    N = sum(total.values())
    res = []
    for s in range(len(STRATES)):   # score = votes × sur-représentation : la graine caractéristique de la strate, pas la plus banale
        n_s = sum(votes.get(s, {}).values()) or 1
        v = sorted(votes.get(s, {0: 1}).items(), key=lambda x: -(x[1] * x[1] * N / (n_s * total.get(x[0], 1)) if x[1] >= 5 else 0))
        res.append([grs[k]["id"] for k, _ in v[:3]])
    return res


# ------------------------------------------------------------------------------------------------ spectres (paquets chargés à la demande)
def paquets(sons):
    dossier = os.path.join(SITE, "spectres")
    os.makedirs(dossier, exist_ok=True)
    actuels = set()
    for k, s in enumerate(sons):   # un paquet par morceau (le plus long fait 1 h 16)
        sp = open(os.path.join(medias.CACHE, "spectres", s["cache"] + ".b64"), encoding="ascii").read()
        pics = base64.b64encode(bytes(min(255, round(v * 255)) for v in s["pics"])).decode("ascii")
        nom = f"p{k:03d}.js"
        ecrire(os.path.join(dossier, nom), "/* Généré par generer.py — spectre (20 trames/s × 16 bandes, base64) et onde. Chargé à la demande par <script>. */\n"
               f'(window.SPECTRES=window.SPECTRES||{{}});window.SPECTRES["{s["id"]}"]={{"i":20,"b":16,"d":"{sp}","p":"{pics}"}};\n')
        s["pack"] = k
        actuels.add(nom)
    for f in os.listdir(dossier):          # paquets d'une génération précédente devenus inutiles
        if f.endswith(".js") and f not in actuels:
            os.remove(os.path.join(dossier, f))
    return len(actuels), sum(os.path.getsize(os.path.join(dossier, f)) for f in actuels)


# ------------------------------------------------------------------------------------------------ HTML commun
E = html.escape
EXT = """<link rel="canonical" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.png" type="image/png">
<link rel="icon" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/favicondepascal.ico" type="image/x-icon">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/style.css">
<link rel="stylesheet" href="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/basedusite.css">
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/script.js" defer></script>
<script src="https://filedn.eu/llN3kr5vmyEBPIWCwFj3O6h/Site_Web/menu.js" defer></script>"""
SOCIAL = """<nav class="social-menu" aria-label="Réseaux sociaux">
  <ul>
    <li><a href="https://fr.pinterest.com/pascal509/mes-tableaux-tous-genre/" target="_blank" rel="noopener">Pinterest</a></li>
    <li><a href="https://www.flickr.com/photos/delfossepascal" target="_blank" rel="noopener">Flickr</a></li>
    <li><a href="https://www.tumblr.com/lestoilesdepascal" target="_blank" rel="noopener">Tumblr</a></li>
    <li><a href="https://x.com/PascalDelfossee" target="_blank" rel="noopener">X</a></li>
    <li><a href="https://www.youtube.com/c/DelfossePascal" target="_blank" rel="noopener">YouTube</a></li>
  </ul>
</nav>"""


def bouton_dock(ident, glyphe, lib, extra=""):
    return (f'<button id="{ident}" class="dock-btn" type="button"{extra}><span class="dock-ico" aria-hidden="true">'
            f'<span class="glyphe">{glyphe}</span></span><span class="dock-lib">{lib}</span></button>')


def dock(R):
    """Barre de commandes fixée en haut ; ordre imposé (prompt §8-D) : Accueil, Police, Thèmes, Musique, puis Console, Hasard, Spectacle."""
    b = [f'<a id="btn-accueil" class="dock-btn" href="{R}index.html" aria-label="Accueil"><span class="dock-ico" aria-hidden="true"><span class="glyphe">⌂</span></span><span class="dock-lib">Accueil</span></a>',
         '<button id="btn-police" class="dock-btn" type="button" aria-label="Changer de police"><span class="dock-ico" aria-hidden="true"><span class="glyphe glyphe-police">Aa</span></span><span class="dock-lib">Calligraphie</span></button>',
         bouton_dock("btn-ambiances", "◐", "Thèmes", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Thèmes : ouvrir la roue des thèmes"'),
         '<button id="btn-musique" class="dock-btn" type="button" aria-label="Musique : ouvrir le lecteur en fenêtre"><span class="dock-ico" aria-hidden="true"><i class="eq"><b></b><b></b><b></b></i><span class="glyphe">♫</span></span><span class="dock-lib">Musique</span></button>',
         bouton_dock("btn-console", "⌘", "Console", ' aria-haspopup="dialog" aria-expanded="false" aria-label="Console de bord (Ctrl+K)" aria-keyshortcuts="Control+K /"'),
         bouton_dock("btn-hasard", "⚄", "Hasard", ' aria-label="Un vitrail au hasard"'),
         bouton_dock("btn-spectacle", "✺", "Spectacle", ' aria-haspopup="dialog" aria-label="Spectacle : les vitraux en plein écran"')]
    return '<div class="dock" role="toolbar" aria-label="Outils du site">\n  ' + "\n  ".join(b) + "\n</div>"


def page(titre, desc, R, B, corps, attrs="", lecteur=False, classe="", scripts=""):
    corps = corps.replace("« ", "«\u00a0").replace(" »", "\u00a0»").replace(" · ", " ·\u00a0")  # jamais de « ou de · orphelin en bout de ligne
    tete = f"""<!DOCTYPE html>
<html lang="fr" data-racine="{R}" data-bureau="{B}"{attrs}{' data-lecteur' if lecteur else ''}>
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(titre)}</title>
<meta name="description" content="{E(desc)}">
{EXT}
<!-- Nos fichiers APRÈS les externes : ils ont le dernier mot. capacites.js et ambiances.js sont synchrones (radar, anti-flash) -->
<script src="{R}_site/capacites.js"></script>
<script src="{R}_site/ambiances.js"></script>
<link rel="stylesheet" href="{R}_site/site.css">
<script src="{B}11111111/_Bibliotheque_Sites/sites.js" defer></script>
<script src="{R}_site/donnees.js" defer></script>
<script src="{R}_site/site.js" defer></script>"""
    if lecteur:
        return tete + f'\n</head>\n<body class="{classe}">\n{corps}\n</body>\n</html>\n'
    return tete + f"""
<script src="{R}_site/effets.js" defer></script>
<script src="{R}_site/lumiere.js" defer></script>{scripts}
</head>
<body class="{classe}">
<a class="saut" href="#contenu">Aller au contenu</a>
{dock(R)}
{SOCIAL}
<header class="ancre-menu"></header>
<canvas id="lumiere" aria-hidden="true"></canvas>
<div id="aurore" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
<div id="barre-lecture" aria-hidden="true"></div>
<svg class="filtres" width="0" height="0" aria-hidden="true" focusable="false"><filter id="chaleur"><feTurbulence type="fractalNoise" baseFrequency=".02 .06" numOctaves="2" seed="3"><animate attributeName="baseFrequency" dur="7s" values=".02 .06;.026 .09;.02 .06" repeatCount="indefinite"/></feTurbulence><feDisplacementMap in="SourceGraphic" scale="1.5"/></filter><filter id="verre" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".008 .013" numOctaves="2" seed="7"/><feDisplacementMap in="SourceGraphic" scale="22" xChannelSelector="R" yChannelSelector="G"/></filter></svg>
{corps}
<footer class="ruban" aria-label="Ruban de lumière : tous les vitraux"></footer>
</body>
</html>
"""


def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)


GLYPHES = "◆◇◈❖✦✧◊▲△"   # éclats de verre taillé du décodage des titres


def graphemes(texte):
    out = []
    for ch in texte:
        if out and unicodedata.category(ch).startswith("M"):
            out[-1] += ch
        else:
            out.append(ch)
    return out


def titre_cinetique(texte, balise="h1", ident="titre-site"):
    """Lettres groupées par mot (la ligne ne se coupe qu'entre deux mots) ; data-g = éclat de verre (calque ::before)."""
    i, mots = 0, []
    for mot in texte.split(" "):
        g = graphemes(mot)
        mots.append('<span class="mot">' + "".join(
            f'<span class="l" style="--i:{i + k}" data-g="{GLYPHES[(i + k) * 7 % len(GLYPHES)]}">{E(ch)}</span>' for k, ch in enumerate(g)) + "</span>")
        i += len(g) + 1
    return f'<{balise} id="{ident}" class="titre-cinetique" aria-label="{E(texte)}"><span aria-hidden="true">{" ".join(mots)}</span></{balise}>'


def src(i, R):
    return R + quote(i["rel"])


def pieces_fr(i):
    return f"{i['n']} pièce{'s' if i['n'] > 1 else ''}"


def carte_icone(i, R, k):
    c1, c2, c3 = i["c"]
    return f"""<article class="icone revele" id="{i['id']}" data-i="{i['k']}" style="--c1:{c1};--c2:{c2};--c3:{c3};--i:{k % 10}">
  <button type="button" class="icone-fig" data-ouvrir="{i['k']}" aria-label="Ouvrir « {E(i['nom'])} »"><img src="{src(i, R)}" alt="" width="128" height="128" loading="lazy" decoding="async" style="object-view-box:inset({i['ov']})"></button>
  <h3 class="icone-nom"><a href="#{i['id']}" data-ouvrir="{i['k']}">{E(i['nom'])}</a></h3>
  <p class="icone-meta"><span>n°\u00a0{i['num']}</span> ·\u00a0<span>{pieces_fr(i)}</span> ·\u00a0<span>{E(TOUTES_FAMILLES[i['famille']][1])}</span></p>
</article>"""


def fil(R, *etapes):
    t = f'<nav class="fil" aria-label="Fil d’Ariane"><a href="{R}index.html">Accueil</a>'
    for nom, lien in etapes:
        t += '<span aria-hidden="true"> › </span>' + (f'<a href="{lien}">{E(nom)}</a>' if lien else f'<span aria-current="page">{E(nom)}</span>')
    return t + "</nav>"


def secteur(r0, r1, t0, t1):
    """Chemin SVG d'un secteur d'anneau (angles en radians, 0 = midi, sens horaire)."""
    p = lambda r, t: f"{r * math.sin(t):.1f} {-r * math.cos(t):.1f}"
    g = 1 if t1 - t0 > math.pi else 0
    return f"M{p(r0, t0)}L{p(r1, t0)}A{r1} {r1} 0 {g} 1 {p(r1, t1)}L{p(r0, t1)}A{r0} {r0} 0 {g} 0 {p(r0, t0)}Z"


def verre_nuit(i):
    """Vitre de la rosace : un verre sombre ou gris (plomb dominant) se lirait comme un trou ; il devient verre de nuit (son verre vif, ou prune)."""
    c = i["c"][0]
    if oklab(hx(c))[0] >= 0.42 and chroma(hx(c)) >= 0.03:
        return c
    v = i["vif"]
    return v if oklab(hx(v))[0] >= 0.42 and chroma(hx(v)) >= 0.045 else hexa(mix(hx(c), hx("#7a3fa3"), 0.6))


def rosace(ics, bs, R):
    """Rosace sonore : les 320 vitres en 6 anneaux (8, 16, 32, 56, 80, 128) ; anneau = clarté du verre (clair au cœur),
    angle = teinte. 16 secteurs de lumière par-dessus, allumés par les 16 bandes du spectre (effets.js)."""
    anneaux, rayons = [8, 16, 32, 56, 80, 128], [120, 178, 236, 296, 356, 420, 492]
    assert sum(anneaux) == len(ics), "la rosace attend 320 vitres"
    tri = sorted(ics, key=lambda i: -oklab(hx(i["c"][0]))[0])
    vitres, d = [], 0
    for a, n in enumerate(anneaux):
        lot = sorted(tri[d:d + n], key=lambda i: (teinte(hx(i["vif"])) - 30) % 360 if chroma(hx(i["vif"])) >= 0.045 else 400 + oklab(hx(i["vif"]))[0])
        d += n
        dec = math.pi / n * (a % 2)   # anneaux en quinconce, comme les pierres d'un remplage
        for j, i in enumerate(lot):
            t0, t1 = 2 * math.pi * j / n + dec, 2 * math.pi * (j + 1) / n + dec
            vitres.append(f'<a href="{R}pages/{bs[i["strate"]]["fichier"]}#{i["id"]}" data-ouvrir="{i["k"]}" data-v="{i["k"]}" tabindex="-1" aria-label="{E(i["nom"])}">'
                          f'<path d="{secteur(rayons[a], rayons[a + 1], t0, t1)}" fill="{verre_nuit(i)}"/></a>')
    secteurs = "".join(f'<path class="rs-secteur" style="--s:{k}" d="{secteur(rayons[0], rayons[-1], 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16)}"/>' for k in range(16))
    meneaux = "".join(f'<line x1="{rayons[0] * math.sin(t):.1f}" y1="{-rayons[0] * math.cos(t):.1f}" x2="{rayons[-1] * math.sin(t):.1f}" y2="{-rayons[-1] * math.cos(t):.1f}"/>'
                      for t in (2 * math.pi * k / 16 for k in range(16)))
    cercles = "".join(f'<circle r="{r}"/>' for r in rayons)
    return f"""<div class="rosace-cadre">
  <svg class="rosace-svg" viewBox="-500 -500 1000 1000" role="group" aria-label="Rosace des {len(ics)} vitres ; flèches pour parcourir, Entrée pour ouvrir">
    <defs><radialGradient id="rs-lueur"><stop offset="0" stop-color="{CREME}" stop-opacity=".95"/><stop offset=".55" stop-color="{SOLEIL}" stop-opacity=".55"/><stop offset="1" stop-color="#ff7b1c" stop-opacity="0"/></radialGradient></defs>
    <g class="rs-vitres">{''.join(vitres)}</g>
    <g class="rs-lumiere" aria-hidden="true">{secteurs}</g>
    <g class="rs-plomb" aria-hidden="true">{cercles}{meneaux}</g>
  </svg>
  <div class="oculus" aria-hidden="true"><img id="oculus-img" alt="" src="" width="128" height="128" hidden><span id="oculus-nom"></span></div>
</div>"""


def page_accueil(ics, bs, sons, titre):
    R, B = "", "../"
    nb_p = sum(i["n"] for i in ics)
    nb_pl = sum(i["np"] for i in ics)
    portes = "".join(f'<li><a class="porte porte-baie" href="pages/{b["fichier"]}" style="--g1:{b["lot"][0]["c"][0]};--g2:{b["lot"][len(b["lot"]) // 2]["c"][0]};--g3:{b["lot"][-1]["c"][0]}">'
                     f'<span class="porte-ico" aria-hidden="true"><b>{ROMAINS[k]}</b></span><span class="porte-nom">{E(b["nom"])}</span>'
                     f'<span class="porte-desc">{len(b["lot"])} vitraux · {sum(i["n"] for i in b["lot"])} pièces</span></a></li>' for k, b in enumerate(bs))
    salles = [("carte.html", "✦", "La carte des empreintes", f"{len(ics)} vitraux rangés par ressemblance"),
              ("verrier.html", "◈", "L’atelier du maître verrier", "composer une verrière et l’exporter"),
              ("ecoute.html", "◎", "La salle d’écoute", f"{len(sons)} musiques et leur rosace spectrale")]
    salles_h = "".join(f'<li><a class="porte" href="pages/{f}"><span class="porte-ico" aria-hidden="true">{g}</span><span class="porte-nom">{E(n)}</span><span class="porte-desc">{E(d)}</span></a></li>' for f, g, n, d in salles)
    corps = f"""<main id="contenu" class="accueil">
<section class="hero" aria-labelledby="titre-site">
  <p class="sur-titre">L’an MMLXXVI, dans la nef des verrières photoniques</p>
  {titre_cinetique("Vitralium")}
  <div class="triplet">
    <ul class="chiffres" aria-label="La collection en chiffres">
      <li><b data-compte="{len(ics)}">{len(ics)}</b><span>vitraux</span></li>
      <li><b data-compte="{nb_p}">{nombre(nb_p, 0)}</b><span>pièces</span></li>
    </ul>
    <div class="hero-bloc" aria-hidden="true">
      <div class="lancette" id="zone-plaque"><img id="hero-icone" alt="" src="" width="128" height="128" hidden><svg class="lancette-remplage" viewBox="0 0 300 500" preserveAspectRatio="none" aria-hidden="true" focusable="false"><g fill="none" stroke="#1a0a14" stroke-width="12"><path d="M0 500V260A300 300 0 0 1 150 0A300 300 0 0 1 300 260V500Z" stroke-width="34"/><path d="M0 345H300M0 425H300M150 425V500M75 345V425M225 345V425"/></g></svg><span class="bloc-reflet"></span></div>
      <span class="bloc-etiquette"></span>
    </div>
    <ul class="chiffres" aria-label="La nef en chiffres">
      <li><b data-compte="{len(bs)}">{len(bs)}</b><span>baies</span></li>
      <li><b data-compte="{len(sons)}">{len(sons)}</b><span>musiques</span></li>
    </ul>
  </div>
  <div class="faisceaux" aria-hidden="true"><i></i><i></i><i></i></div>
  <p class="sous-titre"><strong>{len(ics)} vitraux</strong> soufflés dans le verre photonique : chaque icône de l’ère des écrans
  garde son plomb (ses traits sombres) et son verre (ses couleurs). Le jour, la nef avale le couchant ; la nuit, elle le rejoue.</p>
  <div class="actions">
    <a class="bouton bouton-plein" href="#mur">Entrer dans la nef</a>
    <a class="bouton" href="pages/verrier.html">◈ L’atelier du verrier</a>
  </div>
</section>

<section class="presentation panneau revele" aria-labelledby="t-presentation">
  <h2 id="t-presentation" class="titre-section">Lire un vitrail en trois leçons</h2>
  <ol class="lecons">
    <li><h3>Le plomb et le verre</h3><p>Les {nombre(nb_pl, 0)} tracés sombres des {len(ics)} icônes SVG sont le <strong>plomb</strong> ; les {nombre(nb_p - nb_pl, 0)} autres
    sont le <strong>verre</strong>, dont on a mesuré l’aire réellement allumée. Dans une fiche, l’onglet « Éclaté » démonte le vitrail pièce par pièce.</p></li>
    <li><h3>Les sept baies</h3><p>Les vitraux sont rangés en <strong>{len(bs)} baies</strong> par la couleur de leur verre ; leurs noms, traduits en français,
    viennent des fichiers d’origine. La roue des thèmes ajoute neuf palettes à Sunset et vingt couleurs tirées du verre.</p></li>
    <li><h3>L’arcade de commandes</h3><p>Toujours en haut : ⌂ accueil, Aa police, ◐ thèmes, ♫ lecteur en fenêtre, ⌘ console
    (<kbd>Ctrl</kbd>+<kbd>K</kbd> ou <kbd>/</kbd>), ⚄ un vitrail au hasard, ✺ spectacle plein écran.</p></li>
  </ol>
</section>

<section class="rosace-section panneau revele" aria-labelledby="t-rosace">
  <h2 id="t-rosace" class="titre-section">La rosace sonore</h2>
  <p class="intro">Les {len(ics)} vitres en six anneaux : le verre le plus clair au cœur, la teinte qui tourne avec l’angle.
  Lancez une musique : ses seize bandes de fréquence allument les seize secteurs en temps réel. En silence, c’est votre pointeur qui fait le soleil.</p>
  {rosace(ics, bs, R)}
</section>

<section class="du-jour panneau revele" aria-labelledby="t-jour">
  <h2 id="t-jour" class="titre-section">Le vitrail du jour</h2>
  <div id="icone-du-jour" class="jour-carte"></div>
</section>

<section class="salles panneau revele" aria-labelledby="t-portes">
  <h2 id="t-portes" class="titre-section">Les baies et les salles</h2>
  <ul class="portes nef-baies">{portes}</ul>
  <ul class="portes">{salles_h}</ul>
</section>

<section id="mur" class="mur-section" aria-labelledby="t-mur">
  <h2 id="t-mur" class="titre-section">La nef des vitraux</h2>
  <div class="mur-outils panneau">
    <div class="filtres" role="group" aria-label="Familles"></div>
    <div class="mur-champs">
      <label class="champ">Rechercher <input id="mur-recherche" type="search" autocomplete="off" placeholder="nom, n° ou #couleur"></label>
      <label class="champ">Baie <select id="mur-strate"><option value="-1">toutes</option>{''.join(f'<option value="{k}">{E(b["nom"])}</option>' for k, b in enumerate(bs))}</select></label>
      <label class="champ">Trier <select id="mur-tri">
        <option value="num">par numéro</option><option value="nom">par nom</option><option value="clair">du plus clair</option>
        <option value="sombre">du plus sombre</option><option value="vif">du plus vif</option><option value="couleur">par couleur proche</option>
        <option value="pieces">du plus de pièces</option><option value="plein">du plus plein</option>
      </select></label>
      <label class="champ champ-couleur">Couleur <input id="mur-couleur" type="color" value="#ff7b1c"></label>
      <button type="button" class="mini" id="mur-pipette" hidden>⌖ Prélever à l’écran</button>
    </div>
  </div>
  <p class="mur-compte" aria-live="polite"></p>
  <div class="mur" id="mur-grille"></div>
  <p class="mur-plus"><button type="button" class="bouton" id="mur-plus">Allumer 120 vitraux de plus</button></p>
</section>
</main>"""
    ecrire(os.path.join(RACINE, "index.html"),
           page(titre, f"{len(ics)} icônes SVG devenues vitraux de verre et de plomb, et {len(sons)} musiques, dans une nef du futur.", R, B, corps,
                ' data-page="accueil"', classe="page-accueil"))


def page_baie(b, bs):
    R, B = "../", "../../"
    x = bs[b]
    lot = x["lot"]
    fams = {}
    for i in lot:
        fams[i["famille"]] = fams.get(i["famille"], 0) + 1
    top = ", ".join(f"{TOUTES_FAMILLES[f][1].lower()} ({c})" for f, c in sorted(fams.items(), key=lambda y: -y[1])[:3])
    nb_p = sum(i["n"] for i in lot)
    if b < 6:
        intro = (f"Les vitraux dont le verre dominant tire vers le {E(x['court'])}, rangés par teinte, de « {E(lot[0]['nom'])} » à « {E(lot[-1]['nom'])} ». "
                 f"{len(lot)} vitraux, {nombre(nb_p, 0)} pièces. Ici surtout : {E(top)}.")
    else:
        intro = (f"Les vitraux sans verre coloré : tout y est plomb, noir ou gris, comme la grisaille que les verriers peignaient sur le verre clair. "
                 f"{len(lot)} vitraux, {nombre(nb_p, 0)} pièces. Ici surtout : {E(top)}.")
    nav = "".join(f'<li><a class="mini" href="{y["fichier"]}"' + (' aria-current="page"' if k == b else "") + f' style="--g1:{y["lot"][len(y["lot"]) // 2]["c"][0]}">{ROMAINS[k]} · {E(y["court"])}</a></li>' for k, y in enumerate(bs))
    prec, suiv = bs[(b - 1) % len(bs)], bs[(b + 1) % len(bs)]
    corps = f"""<main id="contenu" class="strate">
{fil(R, (x["nom"], None))}
<section class="strate-tete panneau tete" aria-labelledby="titre-strate">
  {titre_cinetique(x["nom"], "h1", "titre-strate")}
  <p class="intro">{intro}</p>
  <nav class="autres-strates" aria-label="Les sept baies"><ul>{nav}</ul></nav>
</section>
<section class="strate-icones" aria-label="{E(x['nom'])}">
<div class="mur mur-statique">
{chr(10).join(carte_icone(i, R, k) for k, i in enumerate(lot))}
</div>
</section>
<nav class="baies-voisines" aria-label="Baies voisines"><a class="bouton" href="{prec['fichier']}">← {E(prec['nom'])}</a><a class="bouton" href="{suiv['fichier']}">{E(suiv['nom'])} →</a></nav>
</main>"""
    c = lot[len(lot) // 2]
    ecrire(os.path.join(PAGES, x["fichier"]),
           page(f"{x['nom']} · Vitralium", f"{x['nom']} du Vitralium : {len(lot)} vitraux SVG.", R, B, corps,
                f' data-page="strate" data-famille="{x["slug"]}" data-icone-page="{c["k"]}"', classe="page-strate"))


def page_carte(ics, variance):
    R, B = "../", "../../"
    corps = f"""<main id="contenu" class="page-carte-main">
{fil(R, ("La carte des empreintes", None))}
<section class="carte-tete panneau tete" aria-labelledby="titre-carte">
  {titre_cinetique("La carte des empreintes", "h1", "titre-carte")}
  <p class="intro">Les {len(ics)} vitraux placés selon leur ressemblance. L’empreinte de chacun réunit sa forme (couverture et clarté sur une grille de 8 × 8),
  les trois couleurs de son verre, sa part de plomb et son nombre de pièces ; une analyse en composantes principales la réduit à deux axes
  ({nombre(variance * 100, 0)} % de l’information gardée). Deux voisins se ressemblent.
  Molette ou pincement pour zoomer : de près, les points s’allument en vitraux. Glisser pour voyager, clic pour ouvrir.</p>
</section>
<div class="carte-cadre">
  <canvas id="carte" tabindex="0" role="img" aria-label="Constellation des {len(ics)} vitraux ; la liste plus bas donne les mêmes vitraux au clavier"></canvas>
  <div class="carte-outils"><button type="button" class="mini" id="carte-zoom-plus" aria-label="Zoomer">+</button><button type="button" class="mini" id="carte-zoom-moins" aria-label="Dézoomer">−</button><button type="button" class="mini" id="carte-recentrer">Recentrer</button></div>
  <p class="carte-info" aria-live="polite"></p>
  <p class="carte-axe y" aria-hidden="true">↑ {carte.axes[1][0]} · ↓ {carte.axes[1][1]}</p><p class="carte-axe x" aria-hidden="true">← {carte.axes[0][0]} · {carte.axes[0][1]} →</p>
</div>
<details class="carte-liste" id="carte-liste-boite">
  <summary>La carte au clavier : les vitraux rangés de gauche à droite, par famille</summary>
  <div id="carte-liste"></div>
</details>
</main>"""
    ecrire(os.path.join(PAGES, "carte.html"), page("La carte des empreintes · Vitralium", "Constellation des vitraux rangés par ressemblance.", R, B, corps,
                                                   ' data-page="carte"', classe="page-carte"))


def page_verrier():
    R, B = "../", "../../"
    corps = f"""<main id="contenu" class="verrier-main">
{fil(R, ("L’atelier du maître verrier", None))}
<section class="verrier-tete panneau tete" aria-labelledby="titre-verrier">
  {titre_cinetique("L’atelier du maître verrier", "h1", "titre-verrier")}
  <p class="intro">Composez une verrière : choisissez un gabarit, une baie de la verrière (clic ou flèches), puis un vitrail dans la liste.
  Le dessin est refait à partir des vrais tracés de chaque icône, plomb et verre ; la lumière du couchant suit votre pointeur derrière le verre.
  L’export produit une image PNG de 1920 × 1080.</p>
</section>
<div class="verrier">
  <section class="verrier-choix panneau" aria-labelledby="t-vchoix">
    <h2 id="t-vchoix" class="titre-section">1. Les vitraux</h2>
    <label class="champ">Chercher <input id="vr-recherche" type="search" autocomplete="off" placeholder="poisson, #ff7b1c…"></label>
    <p><button type="button" class="mini" id="vr-hasard">⚄ Remplir au hasard</button></p>
    <div class="vr-resultats" id="vr-resultats" role="listbox" aria-label="Vitraux trouvés"></div>
  </section>
  <section class="verrier-etabli panneau" aria-labelledby="t-vetabli">
    <h2 id="t-vetabli" class="titre-section">2. La verrière</h2>
    <div class="segment" role="group" aria-label="Gabarit"><button type="button" data-gabarit="lancette" aria-pressed="true">Lancette</button><button type="button" data-gabarit="triplet" aria-pressed="false">Triplet</button><button type="button" data-gabarit="quadrilobe" aria-pressed="false">Quadrilobe</button></div>
    <canvas id="vr-toile" width="960" height="540" tabindex="0" role="img" aria-label="Verrière en cours ; flèches pour choisir une baie, Suppr pour la vider"></canvas>
    <p class="vr-etat" id="vr-etat" aria-live="polite">Chargement des tracés…</p>
    <p class="actions"><button type="button" class="bouton bouton-plein" id="vr-png">⇩ Exporter en PNG 1920 × 1080</button><button type="button" class="bouton" id="vr-vider">✕ Vider la verrière</button></p>
  </section>
</div>
</main>"""
    ecrire(os.path.join(PAGES, "verrier.html"), page("L’atelier du maître verrier · Vitralium", "Composez une verrière avec les vitraux et exportez-la en PNG.", R, B, corps,
                                                     ' data-page="verrier"', classe="page-verrier"))


def page_ecoute(sons, ics):
    R, B = "../", "../../"
    total = sum(m["duree"] for m in sons)
    cartes = ""
    for i, m in enumerate(sons):
        v = ics[m["vitre"]]
        pics = "".join("0123456789abcdefghijklmnopqrstuvwxyz"[min(35, round(x * 35))] for x in m["pics"])
        meta = f'<span class="duree">{mmss(m["duree"])}</span> · {nombre(m["poids"] / 1e6)} Mo' + (f" · {E(m['artiste'])}" if m["artiste"] else "")
        orig = f'<p class="piste-orig">Titre d’origine : « {E(m["titre"])} »</p>' if m["titre"] else ""
        cartes += f"""<article class="piste revele" id="{m['id']}" data-son="{m['id']}" style="--i:{i};--c1:{m['c1']};--c2:{m['c2']}">
  <div class="disque" aria-hidden="true"><canvas width="160" height="160" data-flocon="{','.join(map(str, m['flocon']))}" data-verre="{','.join(v['c'])}"></canvas><span class="disque-etiquette"></span></div>
  <div class="piste-corps">
    <h2 class="piste-titre">{E(m['nom'])}</h2>
    <p class="piste-meta">{meta}</p>{orig}
    <p class="piste-vitre">Vitre accordée : <a href="{R}pages/baie-{v['strate'] + 1}.html#{v['id']}" data-ouvrir="{v['k']}">{E(v['nom'])}</a></p>
    <div class="onde onde-cliquable" data-pics="{pics}" role="slider" tabindex="0" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-label="Position dans « {E(m['nom'])} » : cliquez sur l’onde ou flèches ← →"></div>
    <div class="piste-commandes"><button type="button" class="son-jouer piste-jouer" aria-label="Écouter « {E(m['nom'])} »"><span aria-hidden="true">▶</span></button><span class="piste-temps">0:00 / {mmss(m["duree"])}</span></div>
    <audio preload="none" data-son="{m['id']}" src="{R}{quote(m['rel'])}"></audio>
  </div>
</article>"""
    corps = f"""<main id="contenu" class="ecoute">
{fil(R, ("La salle d’écoute", None))}
<section class="ecoute-tete panneau tete" aria-labelledby="titre-ecoute">
  {titre_cinetique("La salle d’écoute", "h1", "titre-ecoute")}
  <p class="intro">{len(sons)} morceaux ({duree_fr(total)}). Chaque disque est une <strong>rosace spectrale</strong> : seize pétales dont la longueur suit
  les 16 bandes de fréquence mesurées sur le morceau, peints avec le verre de la vitre la plus proche de sa couleur. L’onde est calculée sur le vrai son ;
  un clic dessus vous place dans le morceau. Pendant la lecture, la rosace de l’accueil et la lumière du fond vibrent sur le spectre.
  Pour écouter en naviguant : <button type="button" class="bouton" id="btn-musique-page">♫ Lecteur en fenêtre</button></p>
</section>
<section class="pistes">{cartes}</section>
</main>"""
    ecrire(os.path.join(PAGES, "ecoute.html"), page("La salle d’écoute · Vitralium", f"{len(sons)} morceaux avec onde et spectre réels.", R, B, corps, ' data-page="ecoute"', classe="page-ecoute"))


def lecteur(sons, ics):
    R, B = "../", "../../"
    pl = [{"t": m["nom"], "s": "../" + quote(m["rel"]), "o": round(m["duree"], 2), "z": mmss(m["duree"]), "pics": [round(v, 2) for v in m["pics"][::2]],
           "g": [m["c1"], m["c2"]], "f": m["flocon"], "v": ics[m["vitre"]]["c"], "sp": m["id"], "pk": m["pack"]} for m in sons]
    corps = f"""<main class="lecteur platine" aria-label="Lecteur de musique">
  <h1 class="platine-titre">♫ Platine du Vitralium</h1>
  <div class="platine-scene" aria-hidden="true">
    <svg class="platine-onde" viewBox="-160 -160 320 320"><g id="onde-anneau"></g><circle class="platine-progres" r="152" pathLength="1000"></circle></svg>
    <div class="platine-disque"><canvas id="platine-figure" width="220" height="220" aria-hidden="true"></canvas><span class="disque-etiquette"></span></div>
  </div>
  <p id="titre-piste" class="titre-piste" aria-live="polite">—</p>
  <div class="temps"><span id="temps-ecoule">0:00</span><input id="progression" type="range" min="0" max="1000" value="0" aria-label="Position dans le morceau"><span id="temps-total">0:00</span></div>
  <div class="commandes">
    <button type="button" id="btn-alea" aria-pressed="false" aria-label="Aléatoire">⤮</button>
    <button type="button" id="btn-prec" aria-label="Précédent">⏮&#xFE0E;</button>
    <button type="button" id="btn-lecture" class="btn-lecture" aria-label="Lecture">▶</button>
    <button type="button" id="btn-suiv" aria-label="Suivant">⏭&#xFE0E;</button>
    <button type="button" id="btn-repet" aria-pressed="false" aria-label="Répéter la liste">↻</button>
  </div>
  <label class="volume">Volume <input id="volume" type="range" min="0" max="1" step="0.01" value="1"><span id="volume-val">100 %</span></label>
  <p id="vide" class="vide" hidden>Aucune musique dans ce dossier.</p>
  <ol id="liste" class="liste-pistes"></ol>
  <audio id="audio" preload="metadata"></audio>
</main>
<script>window.PLAYLIST = {json.dumps(pl, ensure_ascii=False)};</script>
<script src="lecteur.js" defer></script>
<script src="platine.js" defer></script>"""
    ecrire(os.path.join(SITE, "musique.html"), page("♫ Platine du Vitralium", "Lecteur de musique en fenêtre.", R, B, corps, lecteur=True, classe="page-lecteur"))


# ------------------------------------------------------------------------------------------------ données JS
POLICES = [["Calligraphie", "'Segoe Script','Brush Script MT',cursive"], ["Georgia", "Georgia,'Times New Roman',serif"],
           ["Segoe UI", "'Segoe UI',system-ui,sans-serif"], ["Cambria", "Cambria,Georgia,serif"],
           ["Palatino", "'Palatino Linotype','Book Antiqua',Palatino,serif"], ["Trebuchet", "'Trebuchet MS',sans-serif"],
           ["Garamond", "Garamond,'EB Garamond',serif"], ["Verdana", "Verdana,Geneva,sans-serif"], ["Consolas", "Consolas,'Courier New',monospace"]]


def donnees(ics, sons, grs, pals, ambs, bs, titre):
    l = {k: {"n": v["n"], "g": v["g"], "p": 1, "j": v["a"]["jour"], "s": v["a"]["nuit"]} for k, v in pals.items()}
    l.update({g["id"]: {"n": nom_graine(g), "g": [g["vif"], g["autre"]], "i": g["k"], "j": ambs[g["id"]]["jour"], "s": ambs[g["id"]]["nuit"]} for g in grs})
    amb = {"defaut": PALETTE, "ordre": list(pals) + [g["id"] for g in grs], "l": l, "familles": {b["slug"]: b["graines"][0] for b in bs}}
    js = f"""/* Généré par generer.py — les 10 palettes du prompt (défaut : {PALETTE}) + {len(grs)} graines tirées du verre des vitraux, × jour/nuit (contraste vérifié), et polices.
   SYNCHRONE : anti-flash. */
window.AMBIANCES = {json.dumps(amb, ensure_ascii=False, separators=(",", ":"))};
window.POLICES = {json.dumps(POLICES, ensure_ascii=False)};
(function () {{
  "use strict";
  var H = document.documentElement, A = window.AMBIANCES;
  function lire(k) {{ try {{ return localStorage.getItem(k); }} catch (e) {{ return null; }} }}
  var NOMS = ["--fond", "--fond-carte", "--texte", "--accent1", "--accent2", "--bordure"];
  var auto = window.matchMedia ? matchMedia("(prefers-color-scheme: dark)") : null;
  /* Applique une ambiance : 6 couleurs de thème + 2 couleurs de la graine (moteur de lumière, titres) sur <html>. */
  window.appliquerAmbiance = function (slug, mode) {{
    if (!A.l[slug]) slug = A.defaut;
    var a = A.l[slug], choisi = mode === "jour" || mode === "nuit" || mode === "auto" ? mode : "auto";
    var reel = choisi === "auto" ? (auto && auto.matches ? "nuit" : "jour") : choisi;
    var v = reel === "jour" ? a.j : a.s, g = a.g;
    for (var i = 0; i < 6; i++) H.style.setProperty(NOMS[i], v[i]);
    H.style.setProperty("--g1", g[0]); H.style.setProperty("--g2", g[1]); H.style.setProperty("--g3", v[3]);
    H.style.setProperty("--ambiance", "linear-gradient(135deg," + g[0] + "," + g[1] + ")");
    H.setAttribute("data-ambiance", slug); H.setAttribute("data-mode", reel); H.setAttribute("data-mode-choisi", choisi);
  }};
  window.ambianceVoulue = function () {{
    var mode = lire("mode");
    if (mode !== "jour" && mode !== "nuit" && mode !== "auto") mode = "nuit"; // une nef au crépuscule : la nuit par défaut
    var slug = lire("ambiance") || A.defaut, fam = H.getAttribute("data-famille");
    if (fam && A.familles[fam] && lire("cameleon") === "1") slug = A.familles[fam]; // caméléon (coupé par défaut) : chaque baie prend la graine qui y domine
    return [slug, mode];
  }};
  var v = window.ambianceVoulue();
  window.appliquerAmbiance(v[0], v[1]);
  if (auto && auto.addEventListener) auto.addEventListener("change", function () {{ var w = [H.getAttribute("data-ambiance"), H.getAttribute("data-mode-choisi")]; if (w[1] === "auto") {{ window.appliquerAmbiance(w[0], w[1]); document.dispatchEvent(new CustomEvent("ambiance")); }} }});
  var p = lire("police"), P = window.POLICES, k = 0;
  for (var j = 0; j < P.length; j++) if (P[j][0] === p) k = j;
  H.style.setProperty("--police", P[k][1]);
}})();
"""
    ecrire(os.path.join(SITE, "ambiances.js"), js)
    dossiers = sorted({i["dossier"] for i in ics})
    di = {d: k for k, d in enumerate(dossiers)}
    I = [[di[i["dossier"]], i["fichier"][:-4], i["famille"], i["c"][0][1:], i["c"][1][1:], i["c"][2][1:], i["x"], i["y"], i["cousins"], i["strate"],
          round(i["cov"] * 100), round(i["L"] * 100), round(i["C"] * 1000), i["n"], i["np"], i["nv"], i["nom"], i["ov"]] for i in ics]
    remarquables = [i["k"] for i in sorted((i for i in ics if i["nv"] and i["cov"] > 0.1), key=lambda i: -i["C"])[:120]]
    info = {"id": ID, "titre": titre, "icones": len(ics), "musiques": len(sons), "pieces": sum(i["n"] for i in ics)}
    musiques = [{"id": m["id"], "nom": m["nom"], "d": round(m["duree"], 2), "g": [m["c1"], m["c2"]], "f": m["flocon"], "v": m["vitre"], "pk": m["pack"], "rel": m["rel"]} for m in sons]
    js2 = f"""/* Généré par generer.py — données du site (aucun fetch : lisible en file://).
   ICONES[k] = [dossier, fichier (sans .svg), famille, c1, c2, c3, x 0–1000, y 0–1000, cousins, baie, couverture %, clarté %, chroma ‰,
                pièces, plombs, couleurs de verre, titre français] */
window.ICONES = {json.dumps(I, ensure_ascii=False, separators=(",", ":"))};
window.DOSSIERS = {json.dumps(dossiers, ensure_ascii=False)};
window.FAMILLES = {json.dumps([[f[0], f[1]] for f in TOUTES_FAMILLES], ensure_ascii=False)};
window.STRATES = {json.dumps([[b["slug"], b["nom"], b["fichier"]] for b in bs], ensure_ascii=False)};
window.GALERIES = {json.dumps([[k, 1, b["fichier"]] for k, b in enumerate(bs)], ensure_ascii=False)};
window.REMARQUABLES = {json.dumps(remarquables)};
window.MUSIQUES = {json.dumps(musiques, ensure_ascii=False, separators=(",", ":"))};
window.NOMS_COULEURS = {json.dumps([[n, h[1:]] for n, h in NOMS_COULEURS], ensure_ascii=False, separators=(",", ":"))};
window.MODULES = {json.dumps(MODULES)};
window.SITE_INFO = {json.dumps(info, ensure_ascii=False)};
"""
    ecrire(os.path.join(SITE, "donnees.js"), js2)
    return len(js2.encode("utf-8"))


# ------------------------------------------------------------------------------------------------ contrôle du contraste
def controle(ambs):
    echecs, lignes = [], []
    seuils = {"texte": 7.0, "accent1": 4.5, "accent2": 3.0, "bordure": 3.0, "fond/accent1": 4.5}
    for gid, a in ambs.items():
        for mode in ("jour", "nuit"):
            m = a[mode + "_min"]
            for k, s in seuils.items():
                if m[k] < s:
                    echecs.append(f"{gid}/{mode} {k} {m[k]:.2f} < {s}")
            lignes.append((gid, mode, m))
    voile = hexa(mix((255, 255, 255), hx(PLOMB), 0.78))   # crépuscule à 78 % posé sur le blanc le plus fort
    fixes = [("Accueil pastels / encre #1f1020", ["#fbc2eb", "#a6c1ee", "#d4fc79", "#ffecd2", "#89f7fe", "#e0c3fc", "#ffd56b"], "#1f1020", 4.5),
             ("Musique miel / brun #2a1410", ["#f6c3cf", "#f3d9a0", "#f0cd72"], "#2a1410", 4.5),
             (f"Toast, allumage, loupe : crème {CREME} sur crépuscule {PLOMB}", [PLOMB], CREME, 4.5),
             (f"Curseur : étiquette {PLOMB} sur crème {CREME}", [CREME], PLOMB, 4.5),
             (f"Curseur : soleil {SOLEIL} cerné de plomb {PLOMB} (élément d'interface)", [PLOMB], SOLEIL, 3.0),
             (f"Oculus et vitres : nom {PLOMB} sur lumière {CREME} et or pâle", [CREME, hexa(mix(hx(CREME), hx(SOLEIL), 0.5))], PLOMB, 4.5),
             (f"Légende du spectacle {CREME} sur voile crépuscule 78 % au-dessus du blanc", [voile], CREME, 4.5),
             (f"Carte : info {CREME} sur crépuscule 90 % au-dessus du blanc", [hexa(mix((255, 255, 255), hx(PLOMB), 0.9))], CREME, 4.5)]
    for nom, fonds, txt, s in fixes:
        r = min(ratio(hx(txt), hx(f)) for f in fonds)
        lignes.append((nom, "fixe", {"ratio": r}))
        if r < s:
            echecs.append(f"{nom} {r:.2f} < {s}")
    for k in seuils:
        p = min((l for l in lignes if l[1] != "fixe"), key=lambda l: l[2][k])
        print(f"  {k:<13} pire {p[2][k]:5.2f}:1  ({p[0]} / {p[1]})")
    for l in lignes:
        if l[1] == "fixe":
            print(f"  {l[0]:<72} {l[2]['ratio']:5.2f}:1")
    return echecs


# ------------------------------------------------------------------------------------------------ inscription
CURSEUR = {
    "forme": "lancette gothique (arc brisé) de 30 px faite de 3 vitres sous plomb, qui s'incline selon la vitesse",
    "centre": "disque solaire de 6 px or #ffd27a cerclé de plomb #1a0a14 puis de crème #fff4e6, exactement sur le point visé",
    "couleur": "les 3 vitres prennent les vraies couleurs de verre de l'icône survolée (par aire mesurée) ; ailleurs, la lumière du couchant à la hauteur du pointeur (or → corail → violet)",
    "trainee": "lumière portée : taches elliptiques colorées posées tous les 18 px, étirées à l'opposé du soleil, qui pâlissent (canvas, 160 max)",
    "survol": "sertissage : un plomb se dessine autour de la carte visée + reflet du couchant + télémétrie « ◈ Contempler · nom · n pièces · #couleur »",
    "clic": "éclat de soleil : anneau de lumière dans le shader + 8 à 14 losanges de verre colorés qui montent en tournoyant comme des braises",
}


def inscrire(ics, sons, titre):
    man = {"id": ID, "titre": titre, "date": AUJOURDHUI, "medias": len(ics) + len(sons), "types": ["icônes", "svg", "images", "audio", "musique"],
           "apercu": "_site/apercu.jpg", "curseur": CURSEUR}
    ecrire(os.path.join(SITE, "site.json"), json.dumps(man, ensure_ascii=False, indent=1))
    reg = os.path.join(BIBLIO, "curseurs.json")
    if os.path.isfile(reg):
        r = json.load(open(reg, encoding="utf-8"))
        champs = ("forme", "centre", "couleur", "trainee", "survol", "clic")
        mini = len(champs)
        for c in r["curseurs"]:
            if c["site"] != ID:
                diff = [k for k in champs if c.get(k) != CURSEUR[k]]
                assert len(diff) >= 3, f"curseur trop proche de {c['site']}"
                mini = min(mini, len(diff))
        r["curseurs"] = [c for c in r["curseurs"] if c["site"] != ID] + [dict(site=ID, date=AUJOURDHUI, univers="Vitralium : nef de verrières photoniques (2076), icônes SVG lues comme vitraux de plomb et de verre, couchant à travers la verrière", reference="_site/univers.md du site", **CURSEUR)]
        ecrire(reg, json.dumps(r, ensure_ascii=False, indent=2))
        print(f"Curseur inscrit dans curseurs.json ({len(r['curseurs'])} curseurs, au moins {mini} champs sur 6 différents de chaque autre).")


def apercu():
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome):
        return print("Chrome introuvable : apercu.jpg non produit")
    png = os.path.join(SITE, "apercu.png")
    url = "file:///" + os.path.join(RACINE, "index.html").replace("\\", "/")
    subprocess.run([chrome, "--headless=new", "--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--hide-scrollbars", "--window-size=1280,800",
                    "--virtual-time-budget=8000", "--host-resolver-rules=MAP * ~NOTFOUND", "--force-prefers-reduced-motion", f"--screenshot={png}", url],
                   capture_output=True, timeout=120)  # mouvement réduit : état final, sans entrée animée
    if os.path.exists(png):
        from PIL import Image
        im = Image.open(png).convert("RGB")
        im.thumbnail((640, 640))
        im.save(os.path.join(SITE, "apercu.jpg"), quality=86)
        os.remove(png)
        print("Aperçu : _site/apercu.jpg")


# ------------------------------------------------------------------------------------------------ principal
def main():
    ics = lire_icones()
    sons = lire_sons()
    titre = f"Vitralium — {len(ics)} vitraux du couchant"
    variance = carte(ics)
    bs = baies(ics)
    STRATES[:] = [(b["slug"], b["nom"]) for b in bs]
    for m in sons:   # la vitre accordée : le verre le plus proche de la couleur spectrale du morceau (disques, platine)
        m["vitre"] = min((i for i in ics if i["nv"]), key=lambda i: dist(hx(i["vif"]), hx(m["c1"])))["k"]
    # thèmes
    grs = graines(ics)
    T = np.array([hx(c) for i in ics for c in i["c"]] + [hx(m[k]) for m in sons for k in ("c1", "c2")], dtype=float)
    T = np.unique(T, axis=0)
    ambs = {g["id"]: ambiance(hx(g["vif"]), hx(g["autre"]), T) for g in grs}
    pals = palettes(T)
    for b, ids in zip(bs, strates_graines(ics, grs)):
        b["graines"] = ids
    nb_paquets, poids_sp = paquets(sons)
    nb_verre, poids_v = paquets_verre(ics, len(bs))
    print(f"Profil : {len(ics)} vitraux SVG, {sum(i['n'] for i in ics)} pièces dont {sum(i['np'] for i in ics)} plombs, "
          f"{sum(1 for i in ics if not i['nv'])} en grisaille ; {len(sons)} musiques ({duree_fr(sum(m['duree'] for m in sons))})")
    print("Familles : " + ", ".join(f"{f[1]} {sum(1 for i in ics if i['famille'] == k)}" for k, f in enumerate(TOUTES_FAMILLES)))
    print("Baies : " + ", ".join(f"{b['nom']} {len(b['lot'])}" for b in bs))
    print(f"Carte : {len(ics)} points, variance expliquée {variance * 100:.1f} % (empreinte de 140 dimensions)")
    print(f"Spectres : {nb_paquets} paquets, {poids_sp / 1e6:.1f} Mo ; tracés : {nb_verre} paquets, {poids_v / 1e6:.2f} Mo")
    print(f"donnees.js : {donnees(ics, sons, grs, pals, ambs, bs, titre) / 1e6:.2f} Mo")
    page_accueil(ics, bs, sons, titre)
    for b in range(len(bs)):
        page_baie(b, bs)
    page_carte(ics, variance)
    page_verrier()
    page_ecoute(sons, ics)
    lecteur(sons, ics)
    print(f"Pages : index.html · pages/ ({len(bs)} baies + carte + atelier + écoute) · _site/musique.html ({len(sons)} pistes)")
    print("Modules : " + ", ".join(k for k, v in MODULES.items() if v))
    print("Écartés : " + ", ".join(k for k, v in MODULES.items() if not v))
    print(f"Palette choisie : {PALETTE} ; thèmes : 10 palettes + {len(grs)} graines × jour/nuit")
    for k, v in pals.items():
        print(f"  {v['n']:<26} nuit {' '.join(v['a']['nuit'])}")
    print(f"Contraste (pire cas lumière {AURORE:.0%} / verre {VERRE:.0%} sur les {len(T)} couleurs distinctes de la collection) :")
    echecs = controle({**ambs, **{k: v["a"] for k, v in pals.items()}})
    if echecs:
        print("ÉCHECS :\n  " + "\n  ".join(echecs))
        sys.exit(1)
    print("Contraste : 0 échec")
    if "--sans-inscription" not in sys.argv:
        inscrire(ics, sons, titre)
        apercu()
        a = os.path.join(BIBLIO, "actualiser_sites.py")
        if os.path.isfile(a):
            subprocess.run([sys.executable, a])


if __name__ == "__main__":
    main()
