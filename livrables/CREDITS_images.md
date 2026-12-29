# Crédits des images — spot « L'atelier de Mputu »

## Photographies réelles (domaine public, CC0), animées par IA

| Plan | Photo source | Auteur | Licence |
|---|---|---|---|
| Ouverture : Gare centrale de Kinshasa | « Place de la gare kinshasa.jpg », Wikimedia Commons | Iyongi | CC0 1.0 (domaine public) |
| Ouverture : immeuble Sozacom, boulevard du 30 Juin | « Immeuble Sozacom en 2024.jpg », Wikimedia Commons | OtikolenoiL | CC0 1.0 (domaine public) |

Les publicités commerciales visibles sur la photo de la gare (panneaux de marques, enseignes) ont été effacées par
retouche (inpainting), afin qu'aucune marque n'apparaisse dans un message institutionnel. Les photos ont été
recadrées en 16:9, agrandies (Real-ESRGAN) puis animées (Wan2.2, image vers vidéo).

## Images générées par IA

- Scènes de Grâce, de l'atelier, de la radio et de la classe : images Canva IA et clips Wan2.2 (texte ou image vers vidéo).
- Aucune personne réelle n'est représentée.

## Images de produits (film « obligations »)

`assets/pedago/prod_*.webp` : générées par IA dans Figma, objets fictifs, puis détourées.

## Logos et portraits officiels (scènes « vision » et « coordination technique »)

| Élément | Source | Traitement |
|---|---|---|
| Sceau de la Présidence de la République | logo publié sur arsp.cd (partenaires) | vectorisé (SVG), anneau et armoiries séparés pour l'animation |
| Sceau du Gouvernement, « La Primature » | fichier fourni par l'ARMP | armoiries et anneau vectorisés ; « LA PRIMATURE » recomposé en Roboto Condensed |
| Ministère de l'Entrepreneuriat et Développement des PME | logo publié sur arsp.cd (partenaires) | recomposé : sceau vectoriel + texte en Roboto Condensed |
| ARMP (sceau et logotype) | charte graphique ARMP (PDF vectoriel) | extrait tel quel en SVG |
| Logo officiel ARMP « République démocratique du Congo · Primature » (carton de fin, scène des régulateurs) | charte graphique ARMP, page « Branding papier en-tête » | vecteurs extraits du PDF ; « PRIMATURE » passé en rouge #e1000d à la demande de l'ARMP (bleu dans la charte) ; PNG transparent dans `livrables/logos_et_carte/` |
| Logo ARMP blanc monochrome (pastille sur fonds foncés) | charte graphique ARMP, page « Application sur les autres fonds », fond bleu | vecteurs extraits tels quels ; version couleur réservée aux fonds clairs, conformément à la charte |
| ARSP | logo officiel publié sur arsp.cd | vectorisé (SVG) |
| Portraits du Chef de l'État et de la Première Ministre | fichiers fournis par l'ARMP | recadrés, non retouchés, non animés par IA |
| Portrait du Ministre de l'Entrepreneuriat et du Développement des PME | fichier fourni par l'ARMP | recadré, non retouché, non animé par IA |

Police Roboto Condensed : licence SIL Open Font License (Google Fonts).

## Visuels imprimés et mises en situation

| Élément | Source | Traitement |
|---|---|---|
| Portraits du Chef de l'État et de la Première Ministre | fichiers fournis par l'ARMP | détourés (fond retiré), ombre portée ajoutée, bas du vêtement et mains légèrement assombris ; visages non retouchés ni agrandis par IA |
| Équipe et fondatrice de startup | images générées par IA (Z-Image-Turbo), personnages fictifs | agrandies (Real-ESRGAN) |
| Mputu (affiche « opportunités ») | image générée par IA, personnage fictif | agrandie (Real-ESRGAN) |
| Décors des mises en situation | générés par IA (Z-Image-Turbo, licence Apache 2.0) | personnes et lieux fictifs ; visuels incrustés en perspective |

## Spot « La course de Paki », version cinéma

Décors, foule et planches de course (`assets/course/plans/`) : illustrations créées par intelligence artificielle dans Figma. Toutes les personnes sont fictives. Le drapeau est redessiné (`build/course/drapeau.js`). Montage en calques : `build/course/cinema.py` ; vue de drone : `build/course/course.html` ; son : `build/course/son.py`.

### Version 3D réaliste

Personnages, chaussure et vues du ciel (`assets/course/plans3d/`) : images de synthèse réalistes créées par intelligence artificielle dans Figma ; personnes fictives. La foulée est calculée articulation par articulation (`build/course/cinema.py`, `STYLE=3d`, `FMT=9x16` pour le téléphone).

- `assets/pedago/prod_ia.webp` : illustration de l’intelligence artificielle, créée par IA (générateur d’images Figma). `kisembo_entier.webp` : personnage fictif, manche et main gauche complétées.
- `livrables/bloc_trois_autorites/` : photos officielles seulement cadrées, sans retouche.
- `assets/pedago/champions_locaux*.jpg` : coupe et lettres 3D avec le drapeau national noué, créées par IA (générateur d’images Figma).
- `assets/pedago/champions_portrait*.jpg`, `champions_paysage*.jpg` : décors avec coupe 3D, créés par IA (générateur d’images Figma). Icônes des secteurs : Lucide (licence ISC).
- `assets/pedago/secteurs_3d*.webp` : 16 icônes dorées 3D créées par IA (générateur d’images Figma). `assets/officiel/*_detoure.webp` : photos officielles détourées, visages non modifiés.
