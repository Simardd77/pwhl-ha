# LPHF / PWHL pour Home Assistant

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/custom_components/pwhl/brand/dark_icon@2x.png">
    <img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/custom_components/pwhl/brand/icon@2x.png" alt="PWHL / LPHF" width="128">
  </picture>
</p>

[![HACS Custom](https://img.shields.io/badge/HACS-Custom-41BDF5.svg?style=for-the-badge)](https://github.com/hacs/integration)
[![Dernière version](https://img.shields.io/github/v/release/Simardd77/pwhl-ha.svg?style=for-the-badge&label=version)](https://github.com/Simardd77/pwhl-ha/releases/latest)
[![Licence MIT](https://img.shields.io/badge/license-MIT-green.svg?style=for-the-badge)](https://github.com/Simardd77/pwhl-ha/blob/HEAD/LICENSE)

[English](https://github.com/Simardd77/pwhl-ha/blob/HEAD/README.md) · **Français**

Intégration Home Assistant qui suit une équipe de la Ligue professionnelle de hockey féminin (LPHF, en anglais PWHL) : pointage en direct, calendrier, classement, statistiques, événements pour vos automatisations et dix cartes de tableau de bord.

## Sommaire

- [Fonctionnalités](#fonctionnalités)
- [Prérequis](#prérequis)
- [Compatibilité](#compatibilité)
- [Installation](#installation)
- [Configuration](#configuration)
- [Entités](#entités)
- [Cartes](#cartes)
- [Ajouter le calendrier à iCloud ou à Google Agenda](#ajouter-le-calendrier-à-icloud-ou-à-google-agenda)
- [Exemple d'automatisation](#exemple-dautomatisation)
- [Dépannage](#dépannage)
- [Source des données et limites](#source-des-données-et-limites)
- [Développement](#développement)
- [Support](#support)
- [Licence](#licence)

## Fonctionnalités

- Un **capteur de match** (à venir, en direct ou terminé) qui porte tous les détails du match dans ses attributs, dans l'esprit de Team Tracker
- **Pointage, période, chronomètre et tirs en direct**, rafraîchis toutes les 15 secondes pendant un match, et seulement à ce moment
- **Événements pour les automatisations** : but de l'équipe, but de l'adversaire, pénalités, début et fin du match
- Classement, **calendriers de l'équipe et de la ligue**, effectif, statistiques de la saison et meneuses de la ligue
- Un **calendrier** avec les matchs de l'équipe, pour la carte calendrier de Home Assistant et pour les automatisations, et un **flux** auquel s'abonner depuis iCloud, Google Agenda ou Outlook
- **Dix cartes de tableau de bord**, chargées automatiquement, en français et en anglais, qui s'adaptent à toutes les largeurs
- Une entrée par équipe : suivez autant d'équipes que vous voulez

## Prérequis

- Home Assistant **2026.3.0** ou plus récent, la version à partir de laquelle Home Assistant lit le logo et l'icône que fournit une intégration. Elle est développée et testée sur 2026.12
- Pour l'installer : le **Marketplace** de Home Assistant (2026.11 ou plus récent) ou [HACS](https://hacs.xyz) (versions antérieures)

L'intégration n'a aucune dépendance Python à installer.

## Compatibilité

Il s'agit d'une **intégration**, pas d'un add-on : elle s'exécute dans le processus de Home Assistant, sur toutes les méthodes d'installation (Home Assistant OS, Container, Core, Supervised). Home Assistant doit pouvoir joindre `lscluster.hockeytech.com`, et votre navigateur charge les logos d'équipe et les photos des joueuses depuis `assets.leaguestat.com`.

## Installation

Le bouton ci-dessous ouvre le dépôt dans le Marketplace sur Home Assistant 2026.11 ou plus récent, dans HACS sur une version antérieure. Le Marketplace conserve les boutons conçus pour HACS.

[![Open in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=Simardd77&category=integration&repository=pwhl-ha)

### Via le Marketplace (Home Assistant 2026.11 ou plus récent)

Le Marketplace est intégré à Home Assistant : HACS y a été absorbé, il n'y a donc rien à télécharger.

1. **Paramètres → Marketplace**
2. Cherchez « PWHL / LPHF », ou utilisez le bouton ci-dessus. S'il n'apparaît pas dans le catalogue, choisissez **Ajouter depuis un lien** (en haut à droite) et saisissez `Simardd77/pwhl-ha`. Cette option demande de connecter un compte GitHub, en lecture seule
3. Installez. L'assistant de configuration s'ouvre sans redémarrage. Une mise à jour, elle, demande un redémarrage

Les mises à jour apparaissent dans **Paramètres → Mises à jour**.

### Via HACS (Home Assistant antérieur à 2026.11)

Même bouton : installez, puis redémarrez Home Assistant. Une installation HACS est migrée d'elle-même vers le Marketplace au passage à la version 2026.11 : les intégrations installées et leurs mises à jour sont conservées.

### Installation manuelle

1. Copiez `custom_components/pwhl` dans le dossier `custom_components` de votre configuration Home Assistant
2. Redémarrez Home Assistant

## Configuration

L'intégration se configure entièrement par l'interface.

1. **Paramètres → Appareils et services → Ajouter une intégration**
2. Cherchez « PWHL / LPHF »
3. Choisissez votre équipe

Pour suivre une autre équipe, ajoutez l'intégration à nouveau : chaque équipe est une entrée distincte.

**Configurer** sur la carte de l'intégration règle l'**intervalle de rafraîchissement en direct**, en secondes (15 par défaut, de 5 à 120). Il ne s'applique que pendant un match.

Les identifiants d'entité sont construits avec le nom de votre équipe et la langue de votre instance au moment où vous ajoutez l'intégration : le capteur de match de Montréal Victoire est par exemple `sensor.montreal_victoire_match` sur une instance en français. Cherchez le vôtre dans **Paramètres → Appareils et services → Entités**. Les exemples ci-dessous utilisent celui-là : remplacez-le par le vôtre.

## Entités

| Plateforme | Entités |
|---|---|
| Capteur | **Match** (`pre`, `in`, `post` ou `not_found`, avec tous les détails du match en cours, du dernier match ou du prochain dans ses attributs), prochain match (horodatage), prochain adversaire, dernier match (par exemple `W 4-2`, `OTL 2-3`), rang dans la ligue, points, matchs joués, victoires, défaites en temps réglementaire, buts pour et contre, séquence, classement, meilleure pointeuse et meilleure gardienne (statistiques complètes dans les attributs), effectif, liste des matchs, liste des matchs de la ligue, statistiques des patineuses et des gardiennes de la ligue |
| Capteurs en direct | Statut, pointage de l'équipe, pointage de l'adversaire, période, chronomètre, tirs de l'équipe, tirs de l'adversaire |
| Capteur binaire | Match en cours, prochain match à domicile |
| Calendrier | Calendrier complet de l'équipe, avec les résultats |
| Événement | `team_goal`, `opponent_goal`, `team_penalty`, `opponent_penalty`, `game_start`, `game_end`, avec la marqueuse, les passes, la période, l'heure et le pointage |

Les noms d'entités sont traduits en français et en anglais. Les capteurs qui ont de gros attributs sont exclus de l'historique, pour ne pas alourdir votre base de données.

## Cartes

L'intégration sert ses cartes et les charge dans tous les tableaux de bord : il n'y a aucune ressource à ajouter. Ajoutez une carte avec *Modifier le tableau de bord > Ajouter une carte*, puis cherchez « PWHL », ou collez le YAML ci-dessous.

Chaque carte prend une `entity` : n'importe quelle entité de votre équipe, par exemple le capteur de match. La carte trouve elle-même le capteur dont elle a besoin sur le même appareil. Toutes les cartes suivent la langue de Home Assistant (français ou anglais) et s'adaptent à leur largeur sans barre de défilement horizontale.

Les captures d'écran utilisent de vraies données du flux de la ligue : la saison 2025-26 pour le classement et les statistiques, et le match Montréal–Hamilton du 5 décembre 2026 pour les cartes de match. La carte en direct est reconstituée à partir de ce match à 15:30 de la 3e période, et la carte « à venir » montre le même match avec son heure de début déplacée dans le futur.

### Carte de match

`custom:pwhl-game-card` : un tableau de pointage dans l'esprit de [Team Tracker](https://github.com/vasqued2/ha-teamtracker-card), pour le match en cours, le dernier match (pendant 12 heures après sa fin) ou le prochain.

**À venir** : heure de début, compte à rebours, lieu, télé, lien des billets, confrontations de la saison et cinq derniers résultats. Après l'heure prévue et avant la mise au jeu, la carte affiche « Début imminent », puis « En attente de la mise au jeu » après 15 minutes de retard.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/match-a-venir.png" width="440" alt="Carte de match, à venir">

**En direct** : pointage, période et chronomètre, tirs, buts et pénalités avec le pointage au moment de l'événement, buts et tirs par période, et barres de statistiques (tirs, avantage numérique, minutes de pénalité, mises en échec, mises en jeu).

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/match-en-direct.png" width="440" alt="Carte de match, en direct">

**Terminé** : pointage final (avec prolongation ou tirs de barrage), les mêmes détails et les trois étoiles.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/match-termine.png" width="440" alt="Carte de match, terminé">

```yaml
type: custom:pwhl-game-card
entity: sensor.montreal_victoire_match
show_penalties: true
outline: true
```

| Option | Défaut | Description |
|---|---|---|
| `card_title` | aucun | Remplace le titre (par défaut « Match - nom de l'équipe », avec le logo de l'équipe) |
| `show_title` | `true` | Affiche le titre avec le logo de l'équipe (`show_league` est l'ancien nom) |
| `show_rank`, `show_record` | `true` | Rang, séquence, fiche et points sous chaque équipe |
| `home_side` | aucun | `left` ou `right` : force l'équipe locale de ce côté. Par défaut, votre équipe est à gauche |
| `outline`, `outline_color` | `false`, `white` | Contour des logos (utile avec les thèmes sombres) |
| `background` | `logo` | Arrière-plan du tableau de pointage : `logo` (les deux logos d'équipe, grands et discrets), `color` (un dégradé des couleurs des équipes) ou `none` |
| `background_opacity` | `0.08` (`0.10` avec les thèmes sombres) | Visibilité des logos en arrière-plan, de `0` à `1` |
| `colors` | couleurs de l'équipe | Deux couleurs CSS : votre équipe, puis l'adversaire |
| `team_url`, `opponent_url` | aucun | URL ouverte en touchant un logo, ou `more-info` |
| `show_details` | `true` | Désactive tout ce qui est sous le tableau de pointage |
| `show_period_table`, `show_stats`, `show_goals`, `show_stars` | `true` | Sections d'un match en cours ou terminé |
| `show_penalties` | `false` | Liste des pénalités |
| `show_series`, `show_form` | `true` | Confrontations de la saison et cinq derniers matchs, avant le match |

Quand la section « Buts » ou « Pénalités » est affichée, la ligne de dernière action sous le lieu est masquée, parce qu'elle répéterait la liste.

### Carte d'événements

`custom:pwhl-events-card` : les buts et les pénalités du match en cours ou du dernier match, période par période, avec les mentions avantage numérique, désavantage numérique, filet désert et but gagnant.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/evenements.png" width="440" alt="Carte d'événements">

```yaml
type: custom:pwhl-events-card
entity: sensor.montreal_victoire_match
title: Événements du match
latest_first: false
```

Options : `show_goals` et `show_penalties` (toutes deux `true`), `latest_first` (`false`), `title`.

### Carte de fiche du match

`custom:pwhl-boxscore-card` : la fiche de chaque patineuse et de chaque gardienne des deux équipes pour le match en cours ou le dernier match, et les officielles. Les colonnes secondaires sont masquées sur les cartes étroites.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/fiche-du-match.png" width="440" alt="Carte de fiche du match">

```yaml
type: custom:pwhl-boxscore-card
entity: sensor.montreal_victoire_match
tabs: [skaters, goalies, info]
```

### Carte de calendrier de l'équipe

`custom:pwhl-schedule-card` : les matchs à venir et les résultats de votre équipe, avec l'adversaire, le lieu et l'heure ou le pointage. Le prochain match est mis en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/calendrier-equipe.png" width="440" alt="Carte de calendrier de l'équipe">

```yaml
type: custom:pwhl-schedule-card
entity: sensor.montreal_victoire_match
title: Calendrier
limit: 8
```

Options : `mode` (`tabs`, `upcoming`, `past` ou `all`), `limit` (8), `title`.

### Carte de calendrier de la ligue

`custom:pwhl-league-schedule-card` : les matchs de toutes les équipes, regroupés par jour. Les matchs de votre équipe sont mis en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/calendrier-ligue.png" width="440" alt="Carte de calendrier de la ligue">

```yaml
type: custom:pwhl-league-schedule-card
entity: sensor.montreal_victoire_match
limit: 8
```

Options : `mode` (`tabs`, `upcoming`, `past` ou `all`), `limit` (12), `team` (un code d'équipe comme `MTL`, pour n'afficher que ses matchs), `highlight` (code d'équipe), `show_names` (`false` : codes d'équipe), `group_by_date` (`true`), `title`.

### Carte de classement

`custom:pwhl-standings-card` : le classement de la ligue ou de l'association, avec votre équipe en évidence. En fin de saison, la lettre de qualification (`x`, `e`…) que la ligue ajoute aux noms d'équipes s'affiche à côté du logo. Sous 560 px, la carte utilise les codes d'équipe ; sous 440 px, elle masque les buts pour et contre ; sous 330 px, elle masque aussi le différentiel et la séquence.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/classement.png" width="440" alt="Carte de classement">

```yaml
type: custom:pwhl-standings-card
entity: sensor.montreal_victoire_match
view: tabs
columns: [gp, w, l, otl, pts, gf, ga, diff, strk]
```

Options : `view` (`tabs`, `league` ou `conference`), `columns`, `highlight` (code d'équipe), `show_name` (`true`), `title`.

### Carte d'effectif

`custom:pwhl-roster-card` : l'effectif regroupé en attaquantes, défenseures et gardiennes, avec la photo, le numéro, l'âge, la ville, la taille, la main et un badge de recrue.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/effectif.png" width="440" alt="Carte d'effectif">

```yaml
type: custom:pwhl-roster-card
entity: sensor.montreal_victoire_match
```

Options : `show_photo`, `show_age`, `show_hometown` (toutes `true`), `title`.

### Carte des patineuses

`custom:pwhl-skaters-card` : les statistiques de la saison des patineuses de votre équipe. Touchez l'en-tête d'une colonne pour trier.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/patineuses.png" width="440" alt="Carte des patineuses">

```yaml
type: custom:pwhl-skaters-card
entity: sensor.montreal_victoire_match
columns: [gp, g, a, pts, pm, pim, sog, shp]
sort: pts
limit: 10
```

Colonnes disponibles : `gp`, `g`, `a`, `pts`, `pm`, `pim`, `sog`, `shp`, `hits`, `blk`, `fo`, `ppg`, `toi`.

### Carte des gardiennes

`custom:pwhl-goalies-card` : les statistiques de la saison des gardiennes de votre équipe. Touchez l'en-tête d'une colonne pour trier.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/gardiennes.png" width="440" alt="Carte des gardiennes">

```yaml
type: custom:pwhl-goalies-card
entity: sensor.montreal_victoire_match
columns: [gp, w, l, otl, svp, gaa, so]
sort: svp
```

Colonnes disponibles : `gp`, `w`, `l`, `otl`, `svp`, `gaa`, `so`, `sa`, `sv`, `ga`, `toi`.

### Carte des meneuses de la ligue

`custom:pwhl-leaders-card` : les meilleures joueuses de la ligue dans plusieurs catégories. Les joueuses de votre équipe sont mises en évidence.

<img src="https://raw.githubusercontent.com/Simardd77/pwhl-ha/HEAD/docs/images/fr/meneuses.png" width="440" alt="Carte des meneuses de la ligue">

```yaml
type: custom:pwhl-leaders-card
entity: sensor.montreal_victoire_match
categories: [points, goals, assists, save_percentage]
limit: 5
```

Catégories : `points`, `goals`, `assists`, `plus_minus`, `penalty_minutes`, `shots`, `hits`, `power_play_goals`, `wins`, `shutouts`, `save_percentage`, `goals_against_average`. Autres options : `limit` (5), `min_games` (1, pour les gardiennes), `highlight` (code d'équipe).

## Ajouter le calendrier à iCloud ou à Google Agenda

Home Assistant n'expose pas ses calendriers sous une forme qu'une application d'agenda sait lire. L'intégration publie donc elle-même un **flux iCalendar**, auquel iCloud, Google Agenda et Outlook peuvent s'abonner. Rien n'est à activer : un secret est créé avec chaque équipe, ce qui rend le flux disponible tout de suite.

### Récupérer l'adresse

**Paramètres → Appareils et services → PWHL / LPHF → Configurer**. L'écran affiche l'adresse complète :

```
https://<votre Home Assistant>/api/pwhl/ics/<id>/<secret>.ics
```

Copiez-la. Elle reste la même après une mise à jour, un redémarrage ou un changement de réglages.

### S'abonner depuis un iPhone ou un iPad

1. Réglages → **Apps** → Calendrier → Comptes *(iOS 17 et antérieur : Réglages → Calendrier → Comptes)*
2. Ajouter un compte → **Autre**
3. **Ajouter un calendrier avec abonnement**
4. Coller l'adresse

Pour que l'abonnement se retrouve sur tous vos appareils Apple au lieu de rester sur ce seul téléphone, ajoutez-le plutôt depuis l'application Calendrier sur macOS, en choisissant l'emplacement **iCloud**.

### S'abonner depuis Google Agenda ou Outlook

Dans Google Agenda : **Autres agendas** → **+** → **À partir de l'URL**. Dans Outlook : **Ajouter un calendrier** → **S'abonner à partir du web**. Google actualise un calendrier abonné à son rythme, souvent toutes les quelques heures seulement : un nouveau résultat peut donc apparaître en retard.

### Trois points à connaître

**L'adresse doit être joignable depuis l'appareil.** Avec une adresse locale, la synchronisation ne fonctionnera qu'à la maison. Pour qu'elle vous suive partout, Home Assistant doit avoir une URL externe dans Paramètres → Système → Réseau : Nabu Casa Cloud, ou un reverse proxy en HTTPS.

**Cette adresse tient lieu de mot de passe.** L'accès n'est pas authentifié, et il ne peut pas l'être : une application d'agenda ne sait pas présenter un jeton Home Assistant. Quiconque possède l'adresse peut consulter le calendrier, en lecture seule. Il contient des matchs et des résultats publics, donc l'enjeu reste modeste, mais traitez-la comme un secret. Si vous l'avez partagée par erreur, cochez **Renouveler le secret** sur ce même écran : les abonnements existants cessent aussitôt de fonctionner, et il faut vous réabonner avec la nouvelle adresse.

**Les heures sont locales.** Elles sont écrites dans le fuseau horaire de Home Assistant, sans fuseau ni « Z », donc Calendrier d'Apple les affiche telles quelles, sans ligne « GMT ». Un abonné situé dans un autre fuseau voit la même heure sur sa montre.

### Ce que contient le flux

Un événement par match de la saison, avec les mêmes titres que le calendrier de Home Assistant : `Équipe vs Adversaire` à domicile et `Équipe @ Adversaire` à l'extérieur, avec le résultat quand le match est terminé. Le lieu est l'aréna et sa ville, et la description contient les notes du match, quand il y en a. Un match dure 3 heures. Les événements sont marqués comme libres : les matchs ne vous font pas paraître occupé.

## Exemple d'automatisation

```yaml
triggers:
  - trigger: state
    entity_id: event.montreal_victoire_evenements_du_match
conditions:
  - condition: template
    value_template: "{{ trigger.to_state.attributes.event_type == 'team_goal' }}"
actions:
  - action: notify.notify
    data:
      message: "BUT ! {{ trigger.to_state.attributes.scorer }} ({{ trigger.to_state.attributes.score }})"
```

## Dépannage

| Symptôme | Que faire |
|---|---|
| Une carte est vide, ou Home Assistant affiche « Custom element doesn't exist » | Rechargez la page en forçant le rafraîchissement (Ctrl+Maj+R, ou Cmd+Maj+R). Le navigateur garde parfois une ancienne copie des cartes après une mise à jour ou un redémarrage |
| « Entité PWHL introuvable » dans une carte | Indiquez `entity` avec n'importe quelle entité de votre équipe, par exemple le capteur de match |
| Le match reste « À venir » après l'heure prévue | Le flux de la ligue déclare un match commencé quand la ligue l'ouvre, ce qui peut être plus tard que l'heure prévue (une cérémonie d'avant-match, par exemple). La carte affiche « Début imminent », puis « En attente de la mise au jeu », et passe d'elle-même à l'affichage en direct |
| Le chronomètre ne bouge pas pendant une minute ou plus | Il vient du flux de la ligue, qui ne le met à jour surtout qu'aux arrêts de jeu. L'intégration lit le flux toutes les 15 secondes |
| Des logos ou des photos manquent | Ils sont chargés depuis `assets.leaguestat.com` par votre navigateur : vérifiez qu'un bloqueur de publicités ou un filtre DNS ne le bloque pas |
| Les données semblent erronées | Activez **Activer la journalisation de débogage** sur la page de l'intégration (**Paramètres → Appareils et services → PWHL / LPHF**), reproduisez le problème, puis téléchargez le journal au même endroit et joignez-le à votre demande |

## Source des données et limites

La LPHF n'a pas d'API publique officielle. Cette intégration lit le flux HockeyTech qui alimente le site de la ligue, avec la clé publique intégrée à ce site. Il n'est pas documenté et peut changer sans préavis.

- Le flux en direct n'est interrogé que de 15 minutes avant un match jusqu'à sa fin, toutes les 15 secondes par défaut (réglable dans les options de l'intégration). Cela représente environ 40 Ko par requête.
- Tout le reste (calendriers de l'équipe et de la ligue, classement, effectif, statistiques) est lu une fois par jour. De 2 heures avant un match de votre équipe jusqu'à 5 heures après son début, les calendriers et le classement sont lus toutes les 5 minutes et l'effectif et les statistiques toutes les heures, avec une dernière lecture complète à la fermeture de cette fenêtre. Les matchs des autres équipes ne mettent donc à jour le calendrier de la ligue et le classement qu'une fois par jour, ou en fin de journée quand votre équipe joue.
- Le chronomètre vient du flux de la ligue, qui ne le met pas à jour en continu : il avance par sauts, surtout aux arrêts de jeu.
- Les événements de but, de pénalité et de match ne sont pas rejoués quand Home Assistant redémarre pendant un match.
- Les couleurs des équipes sont tirées de leurs logos, parce que le flux n'en fournit pas.
- Les statistiques des joueuses restent vides jusqu'au début de la saison.
- Les logos et le nom de la ligue appartiennent à la LPHF et à ses équipes.
- Certains textes viennent tels quels du flux, en anglais, dans les deux langues : noms d'arénas, diffuseurs, notes saisies à la main. Les noms de pénalités courantes sont traduits.

## Développement

Les contributions sont bienvenues : l'organisation du projet, la convention de commit, la façon dont les versions sortent et ce qu'il faut garder synchronisé sont décrits dans [CONTRIBUTING.md](https://github.com/Simardd77/pwhl-ha/blob/HEAD/CONTRIBUTING.md), en anglais.

```
pip install -r requirements.txt
pytest tests/
```

## Support

Ouvrir une [demande (issue)](https://github.com/Simardd77/pwhl-ha/issues) pour :

- Une valeur erronée ou manquante dans les données
- Une carte qui ne s'affiche pas correctement (joignez une capture d'écran et la largeur de votre écran)
- Une traduction manquante

Sinon, voyez si le sujet n'a pas déjà été couvert.

- [Discussions](https://github.com/Simardd77/pwhl-ha/discussions)

## Licence

MIT, voir [LICENSE](https://github.com/Simardd77/pwhl-ha/blob/HEAD/LICENSE). Les logos et les noms de la ligue et des équipes appartiennent à la LPHF et à ses équipes.
