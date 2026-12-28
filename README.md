# Spot de sensibilisation sur le Contenu local — ARMP

Sources de production des spots audiovisuels de sensibilisation à la **Loi n° 26/018 du 30 juin 2026 sur le Contenu local** (RDC), réalisés pour l'Autorité de Régulation des Marchés Publics (ARMP) d'après le TDR et la charte graphique ARMP (bleu #1d4d93, rouge #e1000d, ors ; Poppins et Cinzel).

> Projet soumis à la validation juridique, technique et communicationnelle de l'ARMP avant diffusion (TDR § XII). Les personnages de l'histoire « L'atelier de Mputu » sont fictifs et générés par IA. Les portraits du Chef de l'État et de la Première Ministre sont des photos officielles, non modifiées.

## Vidéos finales

Le spot « L’atelier de Mputu » (90 s, ouverture Gare centrale et immeuble Sozacom, scène « Sous la vision du Président de la République, Chef de l’État », puis scène « Sous la coordination technique » du Ministre de l’Entrepreneuriat et du Développement des PME qui présente l’ARMP et l’ARSP, slogan « Pour l’émergence de la classe moyenne, créons des champions locaux », voix d'homme clonée avec l'accord du titulaire (Chatterbox multilingue), musique traditionnelle) est prêt à diffuser dans `livrables/videos_histoire/` :

| Format | Fichier |
|---|---|
| 16:9 (TV, YouTube) | `ARMP_ContenuLocal_histoire_Mputu_16x9.mp4` |
| 9:16 (Stories, TikTok, WhatsApp) | `ARMP_ContenuLocal_histoire_Mputu_9x16.mp4` |
| 1:1 (Facebook, Instagram) | `ARMP_ContenuLocal_histoire_Mputu_1x1.mp4` |

Les spots explicatifs (sans histoire, uniquement l'explication du Contenu local), avec la même voix clonée, les mêmes scènes « vision » et « coordination technique », le logo officiel ARMP « République démocratique du Congo · Primature » (vecteurs extraits de la charte ; logo blanc monochrome sur fonds foncés, couleur sur fonds clairs) et le slogan « Pour l’émergence de la classe moyenne, créons des champions locaux », sont dans `livrables/videos_explicatifs/` :

| Durée | Fichiers (16x9, 9x16, 1x1) |
|---|---|
| 90 s | `ARMP_ContenuLocal_explicatif_main90_<format>.mp4` |
| 30 s (TV) | `ARMP_ContenuLocal_explicatif_tv30_<format>.mp4` |
| 15 s | `ARMP_ContenuLocal_explicatif_caps15_<format>.mp4` |

## Affiches, panneaux et mises en situation

`livrables/visuels/` (vue d'ensemble : `planche_visuels.jpg`). Composition selon la charte ARMP : en-tête officiel, champ bleu avec la « toiture » dorée du logo, portraits détourés et ombrés, une seule rangée de logos.

| Dossier | Contenu |
|---|---|
| `affiches/` | 4 affiches A2 (patronage, opportunités, startups, comprendre) : PDF d'impression et JPG |
| `grand_format/` | panneaux 6 × 3 m (général et startups) et 4 × 3 m, sucette 120 × 176 cm, roll-up 85 × 200 cm, banderole 5 × 1 m, fond de scène 6 × 3 m |
| `reseaux/` | 3 publications 1080 × 1350 et 1 story 1080 × 1920 |
| `mockups/` | 9 mises en situation (décors générés par IA) |

PDF : fond perdu de 5 mm sur chaque bord (à l'échelle du fichier), sans traits de coupe, couleurs RVB. Échelles : affiches 1/1, roll-up 1/2, sucette 1/3, panneaux, banderole et fond de scène 1/10.
Régénération : serveur `python3 -m http.server 8765` à la racine, puis dans `build/visuels/` : `node build.js png`, `node build.js pdf`, `python3 mockups.py <décor> <visuel> <sortie>`, `python3 planche.py`.

Sous-titres : `livrables/sous-titres/histoire_mputu_fr.srt` et `explicatif_<durée>_fr.srt`. Les autres fichiers de ce dossier (`main90_fr…`, `tv30_fr…`, `caps15_fr…`) correspondent à d'anciennes voix remplacées et portent l'ancienne date : ne pas les utiliser. Les noms propres (Mputu, Tshisekedi Tshilombo, ARMP « larèmpé », ARSP) sont contrôlés phrase par phrase par transcription automatique.

## Série pédagogique avec personnages

Chaque film et chaque capsule s'ouvre sur les mentions officielles : vision du Chef de l'État, matérialisation par la Première Ministre, coordination technique du Ministre de l'Entrepreneuriat (`build/pedago/officiel.html`). La voix les dit dans le film français ; elles sont écrites à l'écran, avec la musique, dans les capsules et les langues nationales. Les spots de 30 et 15 secondes existent aussi avec cette ouverture (fichiers `_ouverture`, 36 et 21 secondes) ; les versions courtes d'origine sont gardées.

Dossier `livrables/pedagogie/`, réalisé à partir du document « Contenu local en RDC : ce qu'il faut retenir ».

| Support | Fichiers |
|---|---|
| Film d'environ 5 minutes, organisé par obligations avec les articles de la loi | `videos/film_pedagogique_16x9.mp4`, `_9x16.mp4` et `_tablette_4x3.mp4` |
| 9 capsules téléphone (9:16) | `videos/capsule_definition`, `_plan`, `_achats`, `_marches`, `_entreprise`, `_emploi`, `_technologies`, `_capital`, `_pratique` |
| Film et 9 capsules, tablette (4:3) | `videos/*_tablette_4x3.mp4` |
| 9 capsules, ordinateur (16:9) | `videos/capsule_*_ordinateur_16x9.mp4` |
| Copies légères pour WhatsApp | fichiers `_whatsapp.mp4` |
| 8 affiches A2 (PDF d'impression + JPG) | `affiches/` |
| Présentation PowerPoint par obligations (30 diapositives, notes pour l’orateur, quiz) ; source `build/pedago/ppt_v3.js` | `Contenu_local_presentation_pedagogique.pptx` |

Les personnages sont **fictifs** ; leurs images sont des illustrations créées par intelligence artificielle. Les noms sont choisis dans plusieurs contrées et langues du pays : Kalala (Tshiluba, guide), Mputu (Bandundu, menuisière), Luzolo (Kikongo, marchés publics), Lokwa (Équateur, technicien), Bahati (Swahili, dirigeant), Kavira (Nord-Kivu, cultivatrice), Kasongo (Katanga et Maniema, transporteur), Kisembo (Ituri, laborantine).

Les chiffres et les articles viennent du document fourni ; ils sont à valider par le service juridique de l'ARMP. Plusieurs décrets d'application restent à publier.

Sources dans `build/pedago/` (serveur web à la racine du dépôt, port 8765) : `film.html` + `rendu.js` (vidéos), `voix_film.py` (montage sur la voix, mixage), `affiches.html` + `affiches.js` (affiches), `ppt_images.js` + `ppt.js` (présentation), `figures.js` (jeu des personnages), `levres.js` (lèvres de Kalala calées sur la voix, à partir de `levres_temps.json` et de la planche `assets/pedago/kalala_levres.webp`, construite par `levres_planche.py`). Images dans `assets/pedago/`. Les prises de voix ne sont pas versionnées.

### La même série en langues nationales (projets à valider)

Lingala, Swahili, Kikongo et Tshiluba, dans `livrables/langues/<Langue>/` : `videos_pedagogiques/` (film 16:9 et 9:16, cinq capsules, en copies légères), `affiches/` (huit JPG) et `Contenu_local_presentation_<code>.pptx`. Une mention rouge rappelle qu'il s'agit de versions de travail.

Les traductions ont été écrites par intelligence artificielle et **n'ont pas été relues par des locuteurs natifs**. Le fichier `livrables/langues/Relecture_serie_pedagogique.xlsx` contient chaque phrase, avec une colonne pour l'avis et une pour la correction. Rien ne doit être diffusé ni imprimé avant cette relecture.

Voix de synthèse : Swahili dit avec le timbre du titulaire (accord donné) ; Lingala, Kikongo et Tshiluba lus par [VITS-OpenBible-Lingala](https://huggingface.co/multilingual-tts/VITS-OpenBible-Lingala) (CC BY-SA 4.0), puis portés à ce timbre. L'accent est donc approximatif en Kikongo et en Tshiluba.

Refaire une langue (`LG` = `ln`, `sw`, `kg` ou `lu`) : textes à l'écran dans `build/pedago/langues.json` et `langues_ppt.json` ; `LG=ln node affiches.js <dossier>`, `LG=ln node ppt.js …`, `LG=ln node rendu.js film 16x9 sortie.mp4`, et `LG=ln` devant chaque étape de `voix_film.py`.

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| `build/spot.html` | Moteur d'animation (HTML/SVG piloté image par image) : toutes les scènes, les montages et les trois formats |
| `build/render.js` | Rendu image par image avec Chromium (Playwright) puis encodage ffmpeg |
| `build/i18n/` | Textes par langue (`fr`, `ln`, `sw`, `lu`, `kg`), temps de voix et montages ; `maj_langues.py` aligne les quatre langues nationales sur le français ; `xlsx_io.py` exporte/réimporte le tableau de validation des traductions |
| `build/tts/vo_ln.py` | Voix lingala : assemblage, calage et mixage (projet, à valider par un locuteur natif). Vidéos de travail dans `livrables/langues/Lingala/videos/` ; phrases lues par [VITS-OpenBible-Lingala](https://huggingface.co/multilingual-tts/VITS-OpenBible-Lingala) (CC BY-SA 4.0) |
| `build/tts/` | Voix off de synthèse : `vo2.py` (spots 90/30/15 s), `vo_story.py` (histoire de Mputu), dictionnaire de prononciation dans `speakable()` |
| `build/music*.py` | Musiques originales générées : institutionnelle, rythmée (rumba), traditionnelle (likembe, ngoma) |
| `build/story/img/`, `build/story/clips/` | Photos IA de l'histoire (Canva) et clips animés (Wan2.2 TI2V-5B, Hugging Face Jobs) |
| `build/dossier/` | Générateur du dossier de production PDF : `python3 gen.py && node sb.js` |
| `assets/` | Logo ARMP détouré (depuis la charte) et carte vectorielle de la RDC |
| `livrables/` | Dossier de production PDF, sous-titres `.srt`, textes de voix off, tableau de validation des traductions, kit d'animation Wan2.2 |

Les vidéos rendues, les fichiers audio intermédiaires, les modèles de voix et les paquets npm ne sont pas versionnés (voir `.gitignore`) : ils se régénèrent.

## Prononciation

La voix off passe par une réécriture phonétique vérifiée sur la transcription du moteur (`build/tts/vo2.py`, fonction `speakable`) :
Kinshasa → « Kin-cha-ssa », « Loi n° 26/018 » → « vingt-six barre zéro dix-huit », ARMP / ARSP / RDC épelés lettre par lettre.

## Régénérer

Prérequis : Node 22, Python 3, ffmpeg (avec rubberband), Chromium/Playwright.

```bash
cd build && npm install
pip install kokoro-onnx soundfile piper-tts numpy
# modèles de voix (non versionnés)
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
curl -LO https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
mv kokoro-v1.0.onnx voices-v1.0.bin tts/
```

Puis, depuis la racine du dépôt, servir le projet et lancer un rendu :

```bash
python3 -m http.server 8765 &
cd build && node render.js story90 16x9 sortie.mp4
```

Version téléphone (9:16, textes agrandis, contenu hors des zones couvertes par les boutons des applications) : `SPOT_TEL=1 ./render_lot.sh "main90 9x16"`, mise en page dans `build/tel.css`, vidéos dans `livrables/videos_telephone/` (`_whatsapp` : copie légère 720 × 1280).

Montages : `main90`, `tv30`, `caps15`, `story90` ; formats : `16x9`, `9x16`, `1x1` ; langue : variable `SPOT_LANG` (`fr`, `ln`, `sw`, `lu`, `kg`).
Pour l'histoire de Mputu : `VOIX_CLONE=voix_clone python3 tts/vo_story.py` (voix + musique), puis `./final_story.sh` (ralentis des clips, rendu des trois formats, mixage).
Pour les spots explicatifs avec la voix clonée : `VOIX_CLONE=voix_clone_inst python3 tts/vo2.py main90 tv30 caps15`, puis `./render_explicatifs.sh`. Les prises de voix clonée (`build/tts/voix_clone*/`) ne sont pas versionnées.

## Logo « Contenu local »

Dans `livrables/logo_contenu_local/` : versions horizontale, verticale, blanche, emblème et icône (SVG et PNG), et animation de 5 secondes en 16:9 et 9:16, sans son. Nom en Cinzel, la police à empattements de la charte, en or. Source : `build/logo/logo.py`. Proposition à valider par l’ARMP.

## Régulation : formulation retenue (28 décembre 2026)

D'après les articles 4 (troisième tiret) et 5 (alinéa 2) de la loi : **dans le secteur public**, notamment les marchés publics, les partenariats public-privé, les conventions et tout projet relevant du secteur public, la régulation revient à l'**ARMP** ; **dans le secteur privé**, pour tout ce qui en relève, à l'**ARSP**. Écrire « partenariat public-privé » en toutes lettres. Corrigé dans les films et spots français, le PowerPoint, le dossier de production et l'application. Les versions en langues nationales gardent l'ancienne formule et restent à corriger.

## Vérification au Journal officiel (n° spécial du 8 juillet 2026)

Texte lu sur le site de l'ARMP. Conformes : siège, 51 % du capital, organes de gestion « majoritairement » congolais et personnel « essentiellement » congolais (art. 3, point 16) ; 25 % puis 51 % (art. 38) ; 80 % des emplois qualifiés en 3 ans (art. 15) ; 5 % aux travailleurs (art. 22) ; jusqu'à 2 milliards de francs (art. 36) ; entrée en vigueur six mois après le 30 juin 2026 (art. 40). L'article 5 écrit « Dans le secteur public, en l'occurrence les marchés publics et le partenariat public-privé » ; l'extension aux conventions et aux autres projets publics vient de la relecture juridique, avec l'article 4.

## Film par obligations

Scènes dans `build/pedago/scenes_v3.js`, montage dans `film_v3.json`. Recréer : `FILM=v3 PED=… python3 voix_film.py mots|montage|lettres|mix`, puis `V3=1 node rendu.js film 16x9 sortie.mp4`. Le présentateur s'appelle Paki. Les versions en langues nationales gardent l'ancien plan.
