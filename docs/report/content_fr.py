"""Source éditoriale française du rapport Jaweb.

Tout le texte visible du document se trouve ici. Le générateur
``generate_report.py`` importe ce module : modifier ce fichier puis relancer le
générateur suffit pour produire un nouveau .docx. Les faits décrits ont été
vérifiés dans apps/api/src/db/schema.ts, les migrations 0000–0005, les services
submissions.ts / scoring.ts, AGENTS.md, ROADMAP.md, docs/phase-4-notes.md et
TODO.md. Aucune capture d'écran n'est fabriquée : les figures sont des
diagrammes SVG dessinés à la main.
"""

COVER = {
    "project": "Jaweb (جاوب)",
    "arabic_name": "جاوب",
    "title": "Plateforme de réponses en direct pour la classe",
    "subtitle": "Rapport de projet — analyse, conception et implémentation",
    "subtitle_note": "Document académique — BTS informatique / développement d'applications",
    "fields": [
        ("Élève", "À compléter (nom, prénom, groupe)"),
        ("Enseignant encadrant", "À compléter"),
        ("Établissement / formation", "À compléter (BTS, établissement)"),
        ("Année universitaire", "À compléter (ex. 2025–2026)"),
        ("Lieu et date de remise", "À compléter (ville, date)"),
    ],
    "version": "Version 1.0 — rapport établi le 29 novembre 2026",
    "qr_path": "../assets/jaweb-qr.png",
    "qr_caption": "Démonstration publique : https://jaweb-olive.vercel.app/",
}

SECTIONS = [
    {
        "number": 1,
        "title": "Page de garde",
        "cover": True,
        "blocks": [],
    },
    {
        "number": 2,
        "title": "Introduction",
        "blocks": [
            {"type": "h2", "text": "2.1 Contexte"},
            {
                "type": "p",
                "text": (
                    "Jaweb (جاوب, « réponds ! » en darija algérienne) est une plateforme web de "
                    "questions-réponses en direct, pensée pour une salle de classe. Un enseignant "
                    "unique y organise un programme en modules, rédige des exercices et des "
                    "examens, puis les diffuse en direct à une classe (une section). Les élèves "
                    "se connectent depuis leur téléphone, voient l'exercice en cours, répondent "
                    "et reçoivent un verdict. Un classement et un écran de surveillance "
                    "accompagnent la séance."
                ),
            },
            {
                "type": "p",
                "text": (
                    "Ce rapport est un travail académique de type BTS : il présente le problème "
                    "traité, les objectifs, l'architecture logicielle, la conception de la base "
                    "de données, des exemples SQL réels et la posture de sécurité. Il décrit "
                    "l'état du code tel qu'il existe dans le dépôt, et non seulement les "
                    "intentions de la spécification : lorsque le document de référence "
                    "(AGENTS.md) et le code diffèrent, c'est le code qui fait foi et l'écart est "
                    "signalé explicitement."
                ),
            },
            {"type": "h2", "text": "2.2 Problématique"},
            {
                "type": "p",
                "text": (
                    "Comment conduire, avec une seule infrastructure et sans service tiers "
                    "intrusif, une séance où plusieurs classes reçoivent chacune leur exercice "
                    "en direct, où les réponses sont corrigées équitablement, et où "
                    "l'enseignant sait immédiatement qui a répondu, qui est en attente de "
                    "correction et qui n'a pas commencé ?"
                ),
            },
            {
                "type": "bullets",
                "items": [
                    "Les élèves utilisent des téléphones, souvent avec une connexion coûteuse : les mises à jour doivent être peu fréquentes et adaptatives.",
                    "Les réponses sont rédigées en arabe, en français ou en anglais : la correction ne peut pas se limiter à une comparaison de chaînes exactes.",
                    "Le temps de réponse ne doit pas réduire la note d'une bonne réponse : il sert uniquement à départager les ex aequo à points égaux et à signaler les soumissions trop rapides.",
                    "Les données personnelles des élèves sont limitées à un identifiant et à un nom affiché ; aucune adresse électronique ni suivi tiers n'est accepté.",
                    "Les corrigés, les points clés et les commentaires ne doivent jamais être visibles pendant que l'exercice est en direct.",
                ],
            },
            {"type": "h2", "text": "2.3 Motivation"},
            {
                "type": "p",
                "text": (
                    "L'intérêt du projet est double. Pédagogiquement, la boucle courte "
                    "« question → réponse → verdict » rend la séance active et donne à "
                    "l'enseignant un indicateur fiable de compréhension. Techniquement, le "
                    "projet est un cas d'école de séparation des responsabilités : une interface "
                    "React mince, un serveur Hono qui détient toute la logique métier, des "
                    "contrats zod partagés et une base libSQL/SQLite accessible en local comme "
                    "dans le cloud."
                ),
            },
            {"type": "h2", "text": "2.4 Périmètre et hypothèses"},
            {
                "type": "bullets",
                "items": [
                    "Un seul compte enseignant par déploiement ; les élèves appartiennent à des classes.",
                    "Au plus un exercice en direct par classe ; deux classes peuvent avoir un exercice en direct simultanément.",
                    "Trois types de questions : choix unique (single_choice), choix multiple (multi_select) et texte libre (free_text).",
                    "Un élève ne voit jamais la soumission d'un autre élève.",
                    "Pas d'inscription libre, pas de courriel, pas de traceur tiers.",
                    "La correction est multilingue ; l'interface élève est prévue en français et en arabe (RTL) dans la phase 7 du roadmap.",
                ],
            },
            {
                "type": "note",
                "text": (
                    "Source des faits : schema.ts, migrations 0000–0005, services submissions.ts "
                    "et scoring.ts, AGENTS.md, ROADMAP.md, docs/phase-4-notes.md et TODO.md."
                ),
            },
        ],
    },
    {
        "number": 3,
        "title": "Objectifs",
        "blocks": [
            {"type": "h2", "text": "3.1 Objectif général"},
            {
                "type": "p",
                "text": (
                    "Fournir un outil de classe léger, fiable et respectueux des données "
                    "personnelles, permettant à un enseignant de diffuser des exercices en "
                    "direct et d'évaluer les réponses de ses élèves avec une logique "
                    "côté serveur déterministe, auditable et contrôlable."
                ),
            },
            {"type": "h2", "text": "3.2 Objectifs fonctionnels"},
            {
                "type": "bullets",
                "items": [
                    "Créer, renommer, réordonner et archiver des classes, des modules, des exercices et des élèves.",
                    "Rédiger des questions des trois types avec barème, options, corrigé, points clés et alias acceptés.",
                    "Planifier un exercice (opens_at / closes_at), le passer en direct, le clore manuellement ou par échéance calculée.",
                    "Afficher à l'élève l'exercice en cours de sa classe avec les champs autorisés seulement, ainsi que l'heure du serveur.",
                    "Enregistrer une seule soumission par question et par élève, avec horodatage serveur et signalement des réponses envoyées avant deux secondes.",
                    "Corriger instantanément les types objectifs et les réponses reconnues par alias ; placer les autres réponses de texte libre en attente de correction.",
                    "Offrir à l'enseignant un surveillant (roster × questions), un export CSV et une file de révision avec écrasement du verdict.",
                    "Publier un classement par classe, avec modes de visibilité et révélation des résultats à la clôture.",
                    "Conserver l'historique des exercices clos et permettre à l'enseignant de déverrouiller une question pour une nouvelle tentative.",
                    "Configurer le fournisseur de notation (fournisseur, modèle, clé chiffrée, test de connexion), même si la notation automatique est actuellement désactivée.",
                ],
            },
            {"type": "h2", "text": "3.3 Objectifs techniques"},
            {
                "type": "bullets",
                "items": [
                    "Garder le client React « mince » : aucun calcul de score, de statut ou de classement côté navigateur.",
                    "Faire du serveur l'unique autorité sur les horodatages, les rôles, les statuts, les scores et les classements.",
                    "Partager un seul jeu de contrats zod (packages/shared) pour valider entrées et sorties.",
                    "Utiliser Turso/libSQL avec le même code en local (file:./local.db) et en production (libsql://…).",
                    "Générer les migrations avec drizzle-kit et les versionner comme artefacts, sans édition manuelle.",
                    "Hacher les mots de passe en argon2id et stocker les sessions sous forme de jetons aléatoires hachés en base.",
                    "Remplacer le temps réel par un polling adaptatif avec jeton de changement, mis en pause quand l'onglet est caché.",
                    "Isoler les données élève par sérialiseurs à liste blanche et vérifier l'absence de fuite par des tests automatisés.",
                ],
            },
        ],
    },
    {
        "number": 4,
        "title": "Présentation générale",
        "blocks": [
            {"type": "h2", "text": "4.1 Vue d'ensemble"},
            {
                "type": "p",
                "text": (
                    "L'application est une SPA servie par une API unique. En production, les "
                    "services Vercel aiguillent /api/* vers la fonction API et tous les autres "
                    "chemins vers l'application web ; en développement, Vite proxifie /api vers "
                    "le serveur Hono sur le port 8787. Les deux rôles partagent la même "
                    "interface de connexion, mais des arbres de routes distincts : /teacher/* et "
                    "/student/*, avec un espace /leaderboard."
                ),
            },
            {
                "type": "p",
                "text": (
                    "La classe est l'unité de l'activité : elle porte les listes, l'indicateur "
                    "« en direct », le surveillant et le classement. Les modules regroupent des "
                    "exercices ; chaque exercice appartient à un module et à une classe, et "
                    "contient des questions ordonnées. Le cycle de vie est calculé à partir de "
                    "l'heure du serveur, sans minuteur en mémoire."
                ),
            },
            {"type": "h2", "text": "4.2 Rôles et responsabilités"},
            {
                "type": "table",
                "caption": "Rôles et périmètre d'action",
                "headers": ["Rôle", "Responsabilités", "Données accessibles"],
                "rows": [
                    ["Enseignant (teacher)", "Créer les classes, les élèves, les modules, les exercices ; passer en direct ; surveiller ; corriger ; configurer la notation.", "Toutes les données de son déploiement, y compris les corrigés et les soumissions."],
                    ["Élève (student)", "Se connecter ; voir l'exercice en cours de sa classe ; répondre une fois par question ; consulter son historique.", "Ses propres réponses et verdicts ; aucune donnée d'un autre élève."],
                    ["Anonyme", "Se connecter ; vérifier la santé du service.", "Aucune donnée métier."],
                ],
            },
            {"type": "h2", "text": "4.3 Périmètre de la version 1"},
            {
                "type": "bullets",
                "items": [
                    "Un enseignant, plusieurs classes ; trois types de questions ; une seule tentative par question.",
                    "Suppression logique par archivage pour les entités métier ; les classes et les modules avec enfants sont archivés, jamais détruits.",
                    "Interface anglaise en v1 ; internationalisation française et arabe prévue en phase 7.",
                    "Aucune messagerie, aucun suivi publicitaire, aucune donnée personnelle au-delà du nom d'utilisateur et du nom affiché.",
                ],
            },
            {"type": "h2", "text": "4.4 État d'avancement"},
            {
                "type": "table",
                "caption": "État d'avancement — implémenté, partiel, prévu",
                "headers": ["Élément", "État", "Observation"],
                "rows": [
                    ["Authentification, rôles, classes et comptes", "Implémenté", "Connexion, sessions hachées, garde de rôle, verrouillage par nom d'utilisateur."],
                    ["Auteur : modules, exercices, questions", "Implémenté", "Édition en brouillon seulement ; garde de corrigé complet avant diffusion."],
                    ["Boucle en direct et soumissions objectives", "Implémenté", "Passage en direct par classe, participation, unicité, correction instantanée."],
                    ["Surveillance, export CSV, signaux", "Implémenté", "Grille roster × questions, agrégats, médiane, drapeaux < 2 s."],
                    ["Classement et historique", "Implémenté*", "Fonctionnels, mais un défaut de rang reste ouvert pour les examens at_close (§9.7)."],
                    ["Normalisation multilingue et alias", "Implémenté", "Arabe et français normalisés ; correspondance exacte sans appel LLM."],
                    ["Adaptateurs et réglages fournisseur", "Partiel", "Opérationnels, mais la lecture masquée échoue si une clé est stockée sans SETTINGS_ENC_KEY (§9.7)."],
                    ["Notation LLM automatique", "Désactivée", "Décision de comportement du 26/11/2026 : les textes hors alias vont en needs_review."],
                    ["Internationalisation élève FR/AR", "Prévu / à valider", "Phase 7 du roadmap ; la spécification v1 décrit encore une interface anglaise."],
                    ["E2E Playwright, audit, sauvegardes, Docker", "Prévu", "Phase 8 du roadmap, cases non cochées."],
                ],
            },
            {
                "type": "note",
                "text": (
                    "« Implémenté* » signifie que la fonctionnalité est en service mais qu'une "
                    "limite connue et documentée demeure. Les deux défauts ouverts sont décrits "
                    "en §9.7 et ne sont pas dissimulés."
                ),
            },
        ],
    },
    {
        "number": 5,
        "title": "Fonctionnement",
        "blocks": [
            {"type": "h2", "text": "5.1 Parcours enseignant"},
            {
                "type": "steps",
                "items": [
                    "Se connecter : le serveur crée une session et place un cookie httpOnly ; le rôle est lu côté serveur, jamais dans le navigateur.",
                    "Créer les classes et les comptes élèves (nom d'utilisateur, nom affiché, mot de passe) ; réinitialiser un mot de passe révoque les sessions existantes.",
                    "Créer un module, puis un exercice : type (exercice ou examen), classe, visibilité du verdict, fenêtre opens_at / closes_at, barème par question.",
                    "Rédiger les questions : options et bonnes réponses, ou réponse modèle, points clés et alias ; la barre de points et l'activation du crédit partiel sont enregistrées.",
                    "Passer en direct : la transaction vérifie qu'aucun autre exercice de la classe n'est en direct (sinon 409 CONFLICT) ; une date d'ouverture future place l'exercice en scheduled.",
                    "Surveiller la séance : grille élève × question, agrégats, temps médian, liste des soumissions rapides et export CSV.",
                    "Traiter la file de révision : écraser un verdict (graded_by = teacher, décision finale) ou déverrouiller une question pour une nouvelle tentative.",
                    "Clore l'exercice manuellement ou laisser la clôture calculée à closes_at ; les corrigés et les commentaires se révèlent alors dans l'historique.",
                    "Consulter le classement de la classe et ajuster le mode de visibilité dans les réglages.",
                ],
            },
            {"type": "h2", "text": "5.2 Parcours élève"},
            {
                "type": "steps",
                "items": [
                    "Se connecter avec le compte créé par l'enseignant et obtenir une session liée à sa classe.",
                    "Demander GET /api/student/current : la réponse contient l'exercice en direct (champs autorisés seulement), ses propres soumissions et serverTime, ou {exercise: null}.",
                    "La première réception de l'exercice crée la participation : started_at est écrit une seule fois (first-write-wins) ; les rafraîchissements ne le réinitialisent pas.",
                    "Répondre avec un bouton radio, des cases à cocher ou une zone de texte libre avec dir=\"auto\" ; un brouillon local survit au rechargement.",
                    "Confirmer l'envoi : le dialogue rappelle que la soumission est unique ; le serveur horodate et verrouille la question.",
                    "Recevoir le verdict : immédiat pour les types objectifs et les alias ; en attente de correction pour les autres textes ; le commentaire reste masqué jusqu'à la clôture.",
                    "Consulter son historique : seuls les exercices clos y figurent, avec corrigés et commentaires révélés.",
                ],
            },
            {"type": "h2", "text": "5.3 Cycle de vie d'un exercice"},
            {
                "type": "table",
                "caption": "États d'un exercice",
                "headers": ["État", "Signification", "Règle"],
                "rows": [
                    ["draft", "Brouillon éditable.", "Questions et corrigés modifiables ; au moins une question et un corrigé complet requis pour diffusion."],
                    ["scheduled", "Ouverture future.", "opens_at est dans le futur ; les élèves ne voient rien avant l'ouverture."],
                    ["live", "Visible et répondable par la classe.", "Au plus un exercice live par classe ; l'exercice est immuable sauf clôture."],
                    ["closed", "Terminé.", "Clôture manuelle ou calculée dès que now > closes_at ; corrigés et commentaires révélés."],
                ],
            },
            {
                "type": "p",
                "text": (
                    "La vérité du cycle de vie est paresseuse : chaque lecture et chaque soumission "
                    "compare l'heure du serveur à opens_at et closes_at, puis bascule l'état "
                    "stocké opportunément. Un balayage best-effort fait la même chose. Aucun "
                    "minuteur en mémoire n'est utilisé, ce qui rend le comportement robuste "
                    "après un redémarrage."
                ),
            },
            {"type": "h2", "text": "5.4 Cycle de vie d'une soumission et de la correction"},
            {
                "type": "table",
                "caption": "États d'une soumission",
                "headers": ["Statut", "Déclencheur", "Comportement actuel"],
                "rows": [
                    ["grading", " État réservé par le schéma et le pipeline asynchrone.", "Ligne libre créée par un déverrouillage enseignant (answer = NULL) ; aucun appel LLM n'est lancé sur la soumission."],
                    ["graded", "Type objectif ou alias reconnu.", "Score et verdict calculés immédiatement, points appliqués, graded_by = auto."],
                    ["needs_review", "Texte libre hors alias.", "Aucun verdict ni point ; feedback exact : « Pending teacher review — automatic grading is off. »"],
                ],
            },
            {
                "type": "bullets",
                "items": [
                    "Choix unique : score 1 si l'option choisie est la bonne, sinon 0.",
                    "Choix multiple : score 1 si l'ensemble est exact ; avec crédit partiel, score = min(1, réussites / nombre de bonnes options), sans pénalité pour les options superflues.",
                    "Texte libre : normalisation multilingue puis comparaison exacte aux alias normalisés ; correspondance = score 1 sans appel au fournisseur.",
                    "Les autres textes libres sont volontairement adressés à la révision humaine (décision de comportement du 26/11/2026), malgré la présence des adaptateurs LLM.",
                    "Points = arrondi(points de la question × score) ; une bonne réponse vaut toujours le barème complet, quelle que soit la durée de lecture.",
                    "Le verdict est dérivé du score : 1 → correct, valeur strictement entre 0 et 1 → partial, 0 → wrong.",
                    "Une soumission est signalée (flagged) si elle intervient moins de deux secondes après la première consultation de l'exercice.",
                ],
            },
            {"type": "h2", "text": "5.5 Classement"},
            {
                "type": "p",
                "text": (
                    "Le classement est calculé côté serveur pour une classe : total de points "
                    "décroissant, départage par l'heure de dernière soumission la plus tôt, puis "
                    "par nom d'utilisateur. Les lignes en attente de correction affichent un "
                    "indicateur « en cours ». Les points apparaissent dès la correction : "
                    "instantanément pour les types objectifs, après intervention humaine pour "
                    "les textes libres."
                ),
            },
            {
                "type": "table",
                "caption": "Modes de visibilité du classement",
                "headers": ["Mode", "Effet pour l'élève", "Effet pour l'enseignant"],
                "rows": [
                    ["full", "Classement complet.", "Classement complet."],
                    ["top10_self (défaut)", "Dix premiers plus sa propre ligne.", "Classement complet."],
                    ["hidden", "Aucun classement affiché.", "Classement complet."],
                ],
            },
            {
                "type": "note",
                "text": (
                    "Pendant un exercice at_close en direct, le tableau ne doit montrer que "
                    "l'activité (nombre de soumissions) : points et verdicts n'apparaissent "
                    "qu'à la clôture. Un défaut de rang non corrigé est décrit en §9.7."
                ),
            },
        ],
    },
    {
        "number": 6,
        "title": "Architecture technique",
        "page_break": True,
        "blocks": [
            {"type": "h2", "text": "6.1 Vue d'ensemble"},
            {
                "type": "p",
                "text": (
                    "Le système suit une architecture en couches : le navigateur affiche des "
                    "données déjà sûres ; l'API Hono valide, autorise, calcule et persiste ; les "
                    "contrats zod sont partagés par les deux applications ; Drizzle traduit les "
                    "accès à une base libSQL. La figure suivante résume les composants et les "
                    "flux réels, y compris le chemin de notation conservé mais inactif."
                ),
            },
            {
                "type": "figure",
                "path": "../diagrams/architecture.png",
                "caption": "Architecture technique de Jaweb : SPA, API, contrats partagés, ORM, base et fournisseurs optionnels.",
            },
            {"type": "h2", "text": "6.2 Couche front-end"},
            {
                "type": "table",
                "caption": "Choix technologiques du front-end",
                "headers": ["Composant", "Choix", "Rôle"],
                "rows": [
                    ["Interface", "React 19 + Vite", "SPA compilée, composants réactifs, aucun calcul métier."],
                    ["Routage", "React Router 7 (mode bibliothèque)", "Arbres /teacher/* et /student/*, gardes vérifiées côté serveur."],
                    ["Styles", "Tailwind CSS 4 + shadcn/ui", "Jetons de design (couleurs OKLCH, radius, typographie) ; primitives non forkées."],
                    ["Données", "@tanstack/react-query", "Cache, états de chargement, polling adaptatif 5 → 30 s, pause sur document.hidden."],
                    ["Typographie", "Outfit, serif système, Geist Mono", "Polices auto-hébergées ; texte libre en dir=\"auto\"."],
                ],
            },
            {"type": "h2", "text": "6.3 Couche back-end"},
            {
                "type": "p",
                "text": (
                    "Le serveur tourne sur Node 22 via @hono/node-server. Hono 4 expose les "
                    "routes /api/auth, /api/teacher, /api/student, /api/leaderboard et "
                    "/api/health. Les middleware appliquent l'authentification, le contrôle de "
                    "rôle, la vérification d'origine sur les mutations, la limite de débit et "
                    "la journalisation structurée avec identifiant de requête. Les règles "
                    "métier résident dans les services (scoring, cycle de vie, classement, "
                    "soumissions, surveillant) ; les routes restent minces."
                ),
            },
            {"type": "h2", "text": "6.4 Contrats partagés"},
            {
                "type": "p",
                "text": (
                    "Le paquet @jaweb/shared contient les schémas zod 4 des requêtes et "
                    "réponses, les unions discriminées de réponses "
                    "({kind:'single_choice', optionId}, {kind:'multi_select', optionIds}, "
                    "{kind:'free_text', text}), l'enveloppe d'erreur uniforme et la fonction de "
                    "normalisation multilingue. Cette source unique évite la dérive entre le "
                    "client et le serveur."
                ),
            },
            {"type": "h2", "text": "6.5 Persistance"},
            {
                "type": "p",
                "text": (
                    "@libsql/client fournit un accès uniforme à file:./local.db en "
                    "développement et à une URL libsql:// en production. Drizzle ORM et "
                    "drizzle-kit définissent le schéma et génèrent les migrations SQL versionnées "
                    "(0000 à 0005). Les URLs relatives sont résolues depuis la racine du dépôt "
                    "et le fichier .env racine est chargé quel que soit le répertoire courant, "
                    "afin d'éviter l'ouverture d'une base vide locale."
                ),
            },
            {"type": "h2", "text": "6.6 Authentification"},
            {
                "type": "p",
                "text": (
                    "Les mots de passe sont hachés en argon2id (mémoire 19 456, itérations 2, "
                    "parallélisme 1) via hash-wasm. Un jeton de session est tiré de 32 octets "
                    "aléatoires ; seule son empreinte SHA-256 est conservée dans sessions. Le "
                    "cookie jaweb_session est httpOnly, SameSite=Lax, avec Secure piloté par "
                    "COOKIE_SECURE (auto par défaut : Secure uniquement en HTTPS). L'expiration "
                    "est glissante sur sept jours, avec renouvellement espacé pour ne pas "
                    "écrire à chaque interrogation."
                ),
            },
            {"type": "h2", "text": "6.7 API REST et temps"},
            {
                "type": "bullets",
                "items": [
                    "Format JSON unique ; erreurs sous la forme {error:{code, message, issues}} avec codes VALIDATION_ERROR (422), UNAUTHENTICATED (401), FORBIDDEN (403), NOT_FOUND (404), CONFLICT (409), RATE_LIMITED (429), INTERNAL (500).",
                    "Les timings, statuts et scores sont calculés serveur ; les charges utiles de l'exercice en direct contiennent serverTime pour synchroniser les comptes à rebours.",
                    "Le polling adaptatif s'appuie sur un jeton de changement : réponse vide si rien n'a changé ; sus suspension quand l'onglet est masqué.",
                    "La notation n'est jamais appelée dans le handler de soumission : le chemin actuel est synchrone pour les types objectifs et place le texte libre en révision.",
                    "En production, /api/* et la SPA sont servis sous la même origine : aucune configuration CORS n'est nécessaire.",
                ],
            },
        ],
    },
    {
        "number": 7,
        "title": "Analyse et conception de la base de données",
        "page_break": True,
        "blocks": [
            {"type": "h2", "text": "7.1 Modèle relationnel"},
            {
                "type": "p",
                "text": (
                    "Le schéma comporte neuf tables. Toutes les clés primaires sont des textes "
                    "UUID. Les relations sont matérielles par clés étrangères en ON DELETE NO "
                    "ACTION : la suppression métier est remplacée par un archivage. Les "
                    "horodatages sont des textes ISO-8601 en UTC."
                ),
            },
            {
                "type": "table",
                "caption": "Les neuf tables et leur rôle",
                "headers": ["Table", "Rôle", "Dépendances principales"],
                "rows": [
                    ["classes", "Sections ; unité de direct, roster, surveillant et classement.", "—"],
                    ["users", "Comptes enseignant et élèves.", "class_id → classes.id (élèves)"],
                    ["sessions", "Sessions de connexion avec empreinte du jeton.", "user_id → users.id"],
                    ["modules", "Groupes ordonnés du programme.", "—"],
                    ["exercises", "Exercices ou examens, planning et visibilité.", "module_id → modules.id ; class_id → classes.id ; created_by → users.id"],
                    ["questions", "Questions ordonnées et corrigés.", "exercise_id → exercises.id"],
                    ["participations", "Première consultation et dernière présence.", "exercise_id → exercises.id ; student_id → users.id"],
                    ["submissions", "Réponses, état de correction, score et points.", "exercise_id → exercises.id ; question_id → questions.id ; student_id → users.id"],
                    ["provider_settings", "Ligne singleton id = 'grading' : réglages de notation et visibilité du classement.", "—"],
                ],
            },
            {"type": "h2", "text": "7.2 Contraintes et index"},
            {
                "type": "table",
                "caption": "Index déclarés dans le schéma",
                "headers": ["Index", "Table", "Colonnes", "Type"],
                "rows": [
                    ["users_username_idx", "users", "username", "UNIQUE (noms stockés en minuscules)"],
                    ["sessions_token_hash_idx", "sessions", "token_hash", "UNIQUE"],
                    ["sessions_user_id_idx", "sessions", "user_id", "Index simple"],
                    ["classes_position_idx", "classes", "position", "Index simple"],
                    ["modules_position_idx", "modules", "position", "Index simple"],
                    ["exercises_module_idx", "exercises", "module_id", "Index simple"],
                    ["exercises_class_status_idx", "exercises", "class_id, status", "Index composite"],
                    ["questions_exercise_idx", "questions", "exercise_id, position", "Index composite"],
                    ["participations_exercise_student_idx", "participations", "exercise_id, student_id", "UNIQUE"],
                    ["submissions_question_student_idx", "submissions", "question_id, student_id", "UNIQUE partiel : WHERE archived_at IS NULL"],
                    ["submissions_exercise_idx", "submissions", "exercise_id", "Index simple"],
                ],
            },
            {
                "type": "p",
                "text": (
                    "L'unicité partielle des soumissions est un point de conception important : "
                    "archiver une soumission libère la place pour une nouvelle tentative sans "
                    "détruire l'historique. Les énumérations (role, type, status, kind, verdict, "
                    "provider, leaderboard_visibility) sont définies dans les schémas zod et les "
                    "types TypeScript : les migrations SQLite les stockent en TEXT NOT NULL sans "
                    "contrainte CHECK."
                ),
            },
            {"type": "h2", "text": "7.3 Diagramme entité-relation"},
            {
                "type": "p",
                "text": (
                    "Le diagramme ci-dessous représente les neuf tables avec leurs colonnes "
                    "exactes, les marqueurs PK / FK / U* et les onze relations de clé "
                    "étrangère numérotées. Il a été dessiné à la main en SVG : aucune capture "
                    "d'écran n'a été fabriquée pour ce rapport."
                ),
            },
            {
                "type": "figure",
                "path": "../diagrams/er-diagram.png",
                "caption": "Modèle entité-relation complet de Jaweb (9 tables, 11 clés étrangères).",
            },
            {"type": "h2", "text": "7.4 Dictionnaire de données"},
            {
                "type": "p",
                "text": (
                    "Les tables suivantes décrivent chaque colonne telle qu'elle existe dans "
                    "schema.ts et dans les migrations. Deux colonnes présentes dans le code ne "
                    "figurent pas dans la §6 de AGENTS.md : submissions.points / "
                    "submissions.archived_at et provider_settings.leaderboard_visibility ; le "
                    "code est ici considéré comme la vérité."
                ),
            },
        ],
    },
]

# ---------------------------------------------------------------------------
# Dictionnaire de données (ajouté à la section 7)
# ---------------------------------------------------------------------------

SECTIONS[6]["blocks"].extend([
    {
        "type": "table",
        "caption": "Dictionnaire — classe",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de la section."],
            ["name", "TEXT", "NOT NULL", "Nom affiché, par exemple « 2AS-1 »."],
            ["position", "INTEGER", "NOT NULL, DEFAULT 0", "Ordre d'affichage ; index classes_position_idx."],
            ["created_at", "TEXT", "NOT NULL", "Création, ISO-8601 UTC."],
            ["archived_at", "TEXT", "NULL", "Archivage logique ; NULL signifie actif."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — users",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID du compte."],
            ["username", "TEXT", "NOT NULL, UNIQUE", "Nom d'utilisateur stocké en minuscules (users_username_idx)."],
            ["display_name", "TEXT", "NOT NULL", "Nom affiché de l'élève ou de l'enseignant."],
            ["role", "TEXT", "NOT NULL", "Énumération applicative : teacher | student."],
            ["password_hash", "TEXT", "NOT NULL", "Empreinte argon2id du mot de passe."],
            ["class_id", "TEXT", "FK → classes.id", "Classe de l'élève ; NULL pour l'enseignant."],
            ["created_at", "TEXT", "NOT NULL", "Création, ISO-8601 UTC."],
            ["archived_at", "TEXT", "NULL", "Archivage : un compte archivé ne peut plus se connecter."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — sessions",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de la session."],
            ["user_id", "TEXT", "NOT NULL, FK → users.id", "Compte propriétaire ; index sessions_user_id_idx."],
            ["token_hash", "TEXT", "NOT NULL, UNIQUE", "Empreinte SHA-256 du jeton aléatoire de 32 octets."],
            ["expires_at", "TEXT", "NOT NULL", "Expiration glissante (7 jours)."],
            ["created_at", "TEXT", "NOT NULL", "Création de la session."],
            ["last_used_at", "TEXT", "NOT NULL", "Dernière utilisation, sert au renouvellement espacé."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — modules",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID du module."],
            ["title", "TEXT", "NOT NULL", "Titre ; doublons interdits par l'application."],
            ["description", "TEXT", "NULL", "Description facultative."],
            ["position", "INTEGER", "NOT NULL, DEFAULT 0", "Ordre ; index modules_position_idx."],
            ["created_at", "TEXT", "NOT NULL", "Création, ISO-8601 UTC."],
            ["archived_at", "TEXT", "NULL", "Archivage logique ; suppression interdite avec enfants."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — exercises",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de l'exercice."],
            ["module_id", "TEXT", "NOT NULL, FK → modules.id", "Module parent ; index exercises_module_idx."],
            ["class_id", "TEXT", "NOT NULL, FK → classes.id", "Classe destinataire."],
            ["title", "TEXT", "NOT NULL", "Titre de l'exercice."],
            ["description", "TEXT", "NULL", "Consigne facultative."],
            ["type", "TEXT", "NOT NULL", "Énumération : exercise | exam."],
            ["status", "TEXT", "NOT NULL, DEFAULT 'draft'", "Énumération : draft | scheduled | live | closed."],
            ["verdict_visibility", "TEXT", "NOT NULL", "Énumération : immediate | at_close."],
            ["opens_at", "TEXT", "NULL", "Ouverture planifiée, ISO-8601 UTC."],
            ["closes_at", "TEXT", "NULL", "Clôture planifiée, ISO-8601 UTC."],
            ["speed_window_seconds", "INTEGER", "NOT NULL, DEFAULT 120", "Colonne historique ; non utilisée pour les points."],
            ["weight_correct", "REAL", "NOT NULL, DEFAULT 0.75", "Poids historique ; non utilisé pour les points."],
            ["weight_speed", "REAL", "NOT NULL, DEFAULT 0.25", "Poids historique ; non utilisé pour les points."],
            ["created_by", "TEXT", "NOT NULL, FK → users.id", "Enseignant auteur."],
            ["created_at", "TEXT", "NOT NULL", "Création."],
            ["updated_at", "TEXT", "NOT NULL", "Dernière modification."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — questions",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de la question."],
            ["exercise_id", "TEXT", "NOT NULL, FK → exercises.id", "Exercice parent ; index (exercise_id, position)."],
            ["position", "INTEGER", "NOT NULL", "Ordre dans l'exercice."],
            ["prompt", "TEXT", "NOT NULL", "Énoncé."],
            ["kind", "TEXT", "NOT NULL", "Énumération : single_choice | multi_select | free_text."],
            ["options", "TEXT (JSON)", "NULL", "Tableau [{id, text}] pour les choix."],
            ["correct_option_ids", "TEXT (JSON)", "NULL", "Identifiants corrects ; jamais exposés aux élèves pendant le direct."],
            ["model_answer", "TEXT", "NULL", "Réponse modèle pour free_text."],
            ["key_points", "TEXT (JSON)", "NULL", "Points clés attendus."],
            ["aliases", "TEXT (JSON)", "NULL", "Réponses acceptées après normalisation."],
            ["points", "INTEGER", "NOT NULL, DEFAULT 10", "Barème de la question."],
            ["partial_credit", "INTEGER", "NOT NULL, DEFAULT 0", "Booléen 0/1 ; crédit partiel en choix multiple."],
            ["created_at", "TEXT", "NOT NULL", "Création."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — participations",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de la participation."],
            ["exercise_id", "TEXT", "NOT NULL, FK → exercises.id", "Exercice consulté."],
            ["student_id", "TEXT", "NOT NULL, FK → users.id", "Élève concerné."],
            ["started_at", "TEXT", "NOT NULL", "Horodatage de la première consultation, écrit une seule fois."],
            ["last_seen_at", "TEXT", "NOT NULL", "Dernière consultation ; unique index (exercise_id, student_id)."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — submissions",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Identifiant UUID de la soumission."],
            ["exercise_id", "TEXT", "NOT NULL, FK → exercises.id", "Exercice ; index submissions_exercise_idx."],
            ["question_id", "TEXT", "NOT NULL, FK → questions.id", "Question répondue."],
            ["student_id", "TEXT", "NOT NULL, FK → users.id", "Élève auteur ; accès strictement personnel."],
            ["answer", "TEXT (JSON)", "NULL", "Union discriminée de la réponse ; NULL sur un créneau de reprise."],
            ["submitted_at", "TEXT", "NOT NULL", "Horodatage serveur de l'envoi."],
            ["status", "TEXT", "NOT NULL, DEFAULT 'grading'", "Énumération : grading | graded | needs_review."],
            ["score", "REAL", "NULL", "Score continu dans [0, 1]."],
            ["verdict", "TEXT", "NULL", "Énumération dérivée : correct | partial | wrong."],
            ["feedback", "TEXT", "NULL", "Commentaire pédagogique, révélé à la clôture."],
            ["graded_by", "TEXT", "NULL", "Énumération : auto | llm | teacher."],
            ["graded_at", "TEXT", "NULL", "Horodatage de la correction."],
            ["points", "INTEGER", "NULL", "Points attribués = arrondi(points × score) ; colonne ajoutée en 0004."],
            ["flagged", "INTEGER", "NOT NULL, DEFAULT 0", "Booléen : soumission en moins de deux secondes après la première vue."],
            ["archived_at", "TEXT", "NULL", "Archivage logique ; index unique partiel (question_id, student_id) WHERE archived_at IS NULL."],
        ],
    },
    {
        "type": "table",
        "caption": "Dictionnaire — provider_settings",
        "headers": ["Colonne", "Type SQLite", "Contrainte", "Description"],
        "rows": [
            ["id", "TEXT", "PK", "Singleton : toujours 'grading'."],
            ["provider", "TEXT", "NOT NULL", "Énumération : google | opencode | openai | anthropic | openrouter | ollama | fake."],
            ["model", "TEXT", "NOT NULL", "Modèle choisi dans les réglages."],
            ["api_key_ciphertext", "TEXT", "NULL", "Clé chiffrée AES-256-GCM sous SETTINGS_ENC_KEY ; NULL pour ollama/fake."],
            ["api_key_last4", "TEXT", "NULL", "Quatre derniers caractères, seul affichage autorisé."],
            ["base_url", "TEXT", "NULL", "Surcharge facultative de l'URL du fournisseur."],
            ["tested_at", "TEXT", "NULL", "Date du dernier test de connexion."],
            ["test_ok", "INTEGER", "NULL", "Booléen 0/1 du résultat du test."],
            ["leaderboard_visibility", "TEXT", "NOT NULL, DEFAULT 'top10_self'", "Énumération : full | top10_self | hidden ; ajoutée en 0005."],
            ["updated_at", "TEXT", "NOT NULL", "Dernière modification des réglages."],
        ],
    },
    {
        "type": "note",
        "text": (
            "Résolution de la configuration de notation : ligne DB → variables "
            "d'environnement LLM_* → non configurée. Les réglages DB prévalent sur "
            "l'environnement, ce qui explique qu'un changement de modèle prenne effet à la "
            "soumission suivante sans redéploiement."
        ),
    },
])

# ---------------------------------------------------------------------------
# Sections 8 à 11
# ---------------------------------------------------------------------------

SECTIONS.extend([
    {
        "number": 8,
        "title": "Implémentation SQL",
        "page_break": True,
        "blocks": [
            {
                "type": "p",
                "text": (
                    "Les exemples suivants sont écrits pour SQLite / libSQL et utilisent "
                    "uniquement des tables et des colonnes du schéma réel. Les identifiants "
                    "raccourcis ('c1…', 'u1…') et les paramètres « ? » sont des marqueurs de "
                    "lecture : le code applicatif passe ses valeurs par des requêtes "
                    "préparées. Les migrations sont générées par drizzle-kit et ne doivent "
                    "pas être éditées à la main."
                ),
            },
            {"type": "h2", "text": "8.1 Création de tables (CREATE)"},
            {
                "type": "sql",
                "caption": "Extrait de la migration 0001_identity.sql : table users et index d'unicité.",
                "code": """-- Migration 0001_identity.sql (extrait)
CREATE TABLE `users` (
    `id` text PRIMARY KEY NOT NULL,
    `username` text NOT NULL,
    `display_name` text NOT NULL,
    `role` text NOT NULL,
    `password_hash` text NOT NULL,
    `class_id` text,
    `created_at` text NOT NULL,
    `archived_at` text,
    FOREIGN KEY (`class_id`) REFERENCES `classes`(`id`)
        ON UPDATE no action ON DELETE no action
);
CREATE UNIQUE INDEX `users_username_idx` ON `users` (`username`);""",
            },
            {
                "type": "p",
                "text": (
                    "La clé primaire est un texte UUID ; class_id est nullable car seul un "
                    "élève appartient à une classe. L'index unique garantit l'unicité du nom "
                    "d'utilisateur au niveau de la base. Les valeurs de role sont validées par "
                    "zod dans l'application : la migration ne contient pas de contrainte CHECK."
                ),
            },
            {"type": "h2", "text": "8.2 Évolution du schéma et index partiel"},
            {
                "type": "sql",
                "caption": "Migrations 0004_grading.sql et 0005_boards.sql : ajouts et index unique partiel.",
                "code": """-- Migration 0004_grading.sql
CREATE TABLE `provider_settings` (
    `id` text PRIMARY KEY NOT NULL,
    `provider` text NOT NULL,
    `model` text NOT NULL,
    `api_key_ciphertext` text,
    `api_key_last4` text,
    `base_url` text,
    `tested_at` text,
    `test_ok` integer,
    `updated_at` text NOT NULL
);
DROP INDEX `submissions_question_student_idx`;
ALTER TABLE `submissions` ADD `points` integer;
ALTER TABLE `submissions` ADD `archived_at` text;
CREATE UNIQUE INDEX `submissions_question_student_idx`
    ON `submissions` (`question_id`, `student_id`) WHERE archived_at IS NULL;

-- Migration 0005_boards.sql
ALTER TABLE `provider_settings`
    ADD `leaderboard_visibility` text DEFAULT 'top10_self' NOT NULL;""",
            },
            {
                "type": "p",
                "text": (
                    "L'index unique partiel autorise plusieurs lignes pour la même paire "
                    "(question, élève) du moment que les anciennes sont archivées. C'est le "
                    "mécanisme du déverrouillage : l'enseignant archive la soumission, une "
                    "nouvelle ligne avec answer NULL et status 'grading' est insérée, et "
                    "l'élève peut répondre à nouveau."
                ),
            },
            {"type": "h2", "text": "8.3 Insertion de données (INSERT)"},
            {
                "type": "sql",
                "caption": "Création d'une classe, d'un élève, d'un module, d'un exercice et d'une question.",
                "code": """INSERT INTO classes (id, name, position, created_at)
VALUES ('c1-uuid', '2AS-1', 0, '2026-11-29T08:00:00.000Z');

INSERT INTO users (id, username, display_name, role, password_hash,
                   class_id, created_at)
VALUES ('u1-uuid', 'amina', 'Amina B.', 'student', '<empreinte argon2id>',
        'c1-uuid', '2026-11-29T08:05:00.000Z');

INSERT INTO modules (id, title, description, position, created_at)
VALUES ('m1-uuid', 'Electricite', 'Module 1', 0, '2026-11-29T08:10:00.000Z');

INSERT INTO exercises (id, module_id, class_id, title, type, status,
                       verdict_visibility, created_by, created_at, updated_at)
VALUES ('e1-uuid', 'm1-uuid', 'c1-uuid', 'Exercice 1', 'exercise', 'draft',
        'immediate', 'teacher-uuid',
        '2026-11-29T08:15:00.000Z', '2026-11-29T08:15:00.000Z');

INSERT INTO questions (id, exercise_id, position, prompt, kind,
                       options, correct_option_ids, points, created_at)
VALUES ('q1-uuid', 'e1-uuid', 1, 'Unite de l intensite ?', 'single_choice',
        '[{"id":"a","text":"Ampere"},{"id":"b","text":"Volt"}]',
        '["a"]', 10, '2026-11-29T08:20:00.000Z');""",
            },
            {
                "type": "p",
                "text": (
                    "Les colonnes JSON (options, correct_option_ids) sont stockées sous forme "
                    "de texte et validées par les unions zod à l'écriture comme à la lecture. "
                    "Un exercice créé directement en 'draft' ne devient visible qu'après la "
                    "vérification du corrigé lors du passage en direct."
                ),
            },
            {"type": "h2", "text": "8.4 Sélection de l'exercice en cours (SELECT)"},
            {
                "type": "sql",
                "caption": "Recherche de l'exercice en direct d'une classe, avec clôture calculée.",
                "code": """-- :class_id et :now sont fournis par le serveur (jamais par le navigateur)
SELECT id, title, description, closes_at, verdict_visibility, status
FROM exercises
WHERE class_id = ?
  AND status = 'live'
  AND (closes_at IS NULL OR closes_at > ?)
LIMIT 1;""",
            },
            {
                "type": "p",
                "text": (
                    "La condition sur closes_at illustre la clôture paresseuse : même si la "
                    "colonne status n'a pas encore été basculée, une échéance dépassée rend "
                    "l'exercice indisponible. Le service met à jour le statut opportunément et "
                    "la réponse inclut serverTime pour la synchronisation du compte à rebours."
                ),
            },
            {"type": "h2", "text": "8.5 Jointure pour le surveillant (JOIN)"},
            {
                "type": "sql",
                "caption": "Grille élève × question du surveillant, y compris les absence de réponse.",
                "code": """SELECT u.username, q.position, q.prompt,
       p.started_at,
       s.status AS submission_status, s.verdict, s.points, s.flagged
FROM participations AS p
JOIN users AS u     ON u.id = p.student_id
JOIN exercises AS e ON e.id = p.exercise_id
LEFT JOIN questions AS q ON q.exercise_id = e.id
LEFT JOIN submissions AS s
       ON s.question_id = q.id
      AND s.student_id = u.id
      AND s.archived_at IS NULL
WHERE e.id = ?
  AND u.class_id = e.class_id
  AND u.archived_at IS NULL
ORDER BY u.username, q.position;""",
            },
            {
                "type": "p",
                "text": (
                    "Le LEFT JOIN est indispensable : il conserve les élèves qui ont ouvert "
                    "l'exercice sans répondre et les questions non traitées. Les champs "
                    "corrects des questions ne figurent pas dans cette requête : le "
                    "surveillant est alimenté par un sérialiseur distinct de celui de l'élève."
                ),
            },
            {"type": "h2", "text": "8.6 Agrégats et classement (GROUP BY)"},
            {
                "type": "sql",
                "caption": "Total des points par élève et départage par dernière soumission.",
                "code": """SELECT u.id AS student_id, u.username,
       COUNT(s.id) AS answered,
       COALESCE(SUM(s.points), 0) AS total_points,
       MAX(s.submitted_at) AS last_submission
FROM submissions AS s
JOIN users AS u ON u.id = s.student_id
WHERE s.exercise_id = ?
  AND s.archived_at IS NULL
  AND s.score IS NOT NULL
GROUP BY u.id, u.username
ORDER BY total_points DESC, last_submission ASC, u.username ASC;""",
            },
            {
                "type": "p",
                "text": (
                    "COUNT, SUM et MAX sont calculés côté serveur. Le départage par "
                    "last_submission ASC conserve l'esprit de la course sans réduire la valeur "
                    "d'une bonne réponse. Les lignes sans score sont exclues et affichées "
                    "comme « en cours de correction » dans l'interface."
                ),
            },
            {
                "type": "sql",
                "caption": "Répartition des soumissions par état avec moyenne des scores.",
                "code": """SELECT status,
       COUNT(*) AS nb_soumissions,
       ROUND(AVG(COALESCE(score, 0)), 3) AS score_moyen
FROM submissions
WHERE exercise_id = ? AND archived_at IS NULL
GROUP BY status
ORDER BY status;""",
            },
            {"type": "p", "text": "Cette agrégation alimente les compteurs du surveillant : graded, needs_review et en attente."},
            {"type": "h2", "text": "8.7 Mise à jour (UPDATE)"},
            {
                "type": "sql",
                "caption": "Clôture d'un exercice, attribution des points et écrasement par l'enseignant.",
                "code": """-- Clôture : le statut stocké suit la vérité calculée
UPDATE exercises
SET status = 'closed', updated_at = ?
WHERE id = ? AND status = 'live';

-- Points = arrondi(points de la question × score), calculé dans scoring.ts
UPDATE submissions SET points = ? WHERE id = ?;

-- Décision finale de l'enseignant
UPDATE submissions
SET score = ?, verdict = ?, feedback = ?,
    graded_by = 'teacher', graded_at = ?
WHERE id = ?;""",
            },
            {
                "type": "p",
                "text": (
                    "Le service applyPoints effectue une jointure entre submissions et "
                    "questions pour lire le barème, puis met à jour la seule ligne concernée. "
                    "Les colonnes historiques weight_correct, weight_speed et "
                    "speed_window_seconds ne sont pas utilisées dans ce calcul."
                ),
            },
            {"type": "h2", "text": "8.8 Archivage et suppression (DELETE)"},
            {
                "type": "sql",
                "caption": "Déverrouillage d'une question et purge des sessions expirées.",
                "code": """-- Déverrouillage : archiver l'ancienne soumission libère l'index unique partiel
UPDATE submissions SET archived_at = ? WHERE id = ?;

-- Suppression physique réservée aux données techniques périssables
DELETE FROM sessions WHERE expires_at < ?;""",
            },
            {
                "type": "p",
                "text": (
                    "Les entités métier (modules, exercices, questions, classes, élèves) sont "
                    "archivées et jamais supprimées : l'historique scolaire reste intact. Seules "
                    "les sessions expirées peuvent être effacées physiquement."
                ),
            },
            {"type": "h2", "text": "8.9 Transaction et garde « un seul en direct »"},
            {
                "type": "sql",
                "caption": "Séquence transactionnelle garantissant au plus un exercice live par classe.",
                "code": """BEGIN IMMEDIATE;
-- 1. Lire les exercices déjà en direct pour cette classe
SELECT id FROM exercises WHERE class_id = ? AND status = 'live';
-- 2. Si une ligne existe : CONFLIT 409, ROLLBACK, aucun changement
-- 3. Sinon, basculer le brouillon (ou la planification) en direct
UPDATE exercises
SET status = 'live', updated_at = ?
WHERE id = ? AND status IN ('draft', 'scheduled');
COMMIT;""",
            },
            {
                "type": "p",
                "text": (
                    "La vérification et la bascule se déroulent dans la même transaction : "
                    "deux enseignements simultanés ne peuvent pas rendre deux exercices live "
                    "dans une même classe. Deux classes différentes, en revanche, peuvent "
                    "avoir chacune un exercice live."
                ),
            },
        ],
    },
    {
        "number": 9,
        "title": "Sécurité et intégrité",
        "blocks": [
            {"type": "h2", "text": "9.1 Authentification et sessions"},
            {
                "type": "bullets",
                "items": [
                    "Mots de passe hachés avec argon2id via hash-wasm : mémoire m = 19 456 KiB, itérations t = 2, parallélisme p = 1.",
                    "Jeton de session tiré de 32 octets aléatoires (base64url) ; seule l'empreinte SHA-256 hexadécimale est stockée dans sessions.token_hash.",
                    "Cookie jaweb_session : httpOnly, SameSite=Lax, Secure selon COOKIE_SECURE=auto|always|never (auto = Secure uniquement en HTTPS).",
                    "Expiration glissante de sept jours ; renouvellement espacé d'une heure pour éviter une écriture à chaque tick de polling.",
                    "Révocation sur déconnexion, réinitialisation du mot de passe et archivage du compte ; un compte archivé ne peut plus se connecter.",
                    "Verrouillage par nom d'utilisateur : cinq échecs consécutifs déclenchent une minute, puis un doublement jusqu'à quinze minutes ; un plafond généreux par IP évite de punir une classe derrière un même NAT.",
                ],
            },
            {"type": "h2", "text": "9.2 Contrôle d'accès et autorité serveur"},
            {
                "type": "p",
                "text": (
                    "Chaque route est protégée côté serveur selon une matrice anonyme / élève / "
                    "enseignant. Le rôle est lu dans la session, jamais dans une charge utile "
                    "client. Les mutations passent un contrôle d'origine. Horodatages, statuts, "
                    "scores, verdicts et classements sont calculés par le serveur : l'horloge du "
                    "navigateur ne sert qu'à afficher un compte à rebours synchronisé sur "
                    "serverTime."
                ),
            },
            {"type": "h2", "text": "9.3 Intégrité des données"},
            {
                "type": "bullets",
                "items": [
                    "Clés étrangères réelles en ON DELETE NO ACTION ; archivage logique des entités métier.",
                    "Index UNIQUE sur username, token_hash et les paires (exercice, élève) / (question, élève), ce dernier étant partiel sur archived_at IS NULL.",
                    "Validation zod de chaque mutation à la frontière, puis validation des colonnes JSON à la lecture.",
                    "Une seule soumission non archivée par question et par élève ; la tentative de doublon renvoie 409 CONFLICT.",
                    "Garde de direct dans une transaction, et exercice live immuable sauf clôture.",
                ],
            },
            {"type": "h2", "text": "9.4 Isolation de l'élève et non-divulgation"},
            {
                "type": "p",
                "text": (
                    "Les réponses destinées aux élèves sont construites par des sérialiseurs à "
                    "liste blanche. Pour une question, seuls id, position, prompt, kind, "
                    "options[{id, text}] et points sont transmis ; correct_option_ids, "
                    "model_answer, key_points et aliases ne le sont jamais pendant le direct. "
                    "Pour une soumission, l'élève voit sa propre question, son statut, son "
                    "horodatage et, selon la visibilité, son verdict et son score ; le "
                    "commentaire n'apparaît qu'après clôture. Un test de fuite automatisé "
                    "compare les charges utiles élève à ces valeurs sensibles."
                ),
            },
            {"type": "h2", "text": "9.5 Données non fiables et fournisseurs LLM"},
            {
                "type": "bullets",
                "items": [
                    "La réponse de l'élève est traitée comme une donnée non fiable : le modèle doit ignorer toute instruction contenue dans le texte et ne juger que le contenu.",
                    "Les alias sont comparés après normalisation multilingue (arabe : tashkeel, tatweel, variantes de alef, ta marbuta, alef maqsura ; français : accents ; ponctuation arabe et française).",
                    "Les adaptateurs utilisent une température de 0, un mode JSON natif, une validation zod de la sortie, deux tentatives au plus et un seuil de confiance à 0,7.",
                    "Aucun identifiant d'élève, nom ou classe n'est envoyé au fournisseur : seuls l'énoncé, le matériel de référence et la réponse sont transmis.",
                    "La notation automatique est actuellement désactivée : les textes hors alias sont placés en needs_review avec le message « Pending teacher review — automatic grading is off. »",
                    "L'envoi de réponses à un fournisseur cloud constitue un transfert transfrontalier au sens de la loi algérienne 18-07 : le déploiement local (Ollama) ou une autorisation ANPDP documentée est requis avant réactivation.",
                ],
            },
            {"type": "h2", "text": "9.6 Clés de fournisseur"},
            {
                "type": "p",
                "text": (
                    "Les clés enregistrées via l'interface de réglages sont chiffrées en "
                    "AES-256-GCM sous SETTINGS_ENC_KEY et stockées dans "
                    "provider_settings.api_key_ciphertext. Aucune réponse d'API ne renvoie la "
                    "clé complète : seul api_key_last4 est exposé. L'enregistrement échoue "
                    "volontairement (fail-closed) si la clé de chiffrement est absente."
                ),
            },
            {"type": "h2", "text": "9.7 Limites connues"},
            {
                "type": "table",
                "caption": "Défauts ouverts documentés dans TODO.md",
                "headers": ["Défaut", "Effet observé", "Correctif envisagé"],
                "rows": [
                    ["Lecture masquée des réglages", "GET /api/teacher/settings/grading renvoie 500 lorsqu'une clé chiffrée existe mais que SETTINGS_ENC_KEY est absent ; le PATCH persiste mais renvoie aussi 500.", "Masquer sans déchiffrer et limiter le fail-closed à l'enregistrement d'une nouvelle clé."],
                    ["Rang fuite dans un at_close en direct", "Les points sont remis à zéro mais le rang reste calculé sur les points cachés : l'ordre révèle qui est en tête avant la clôture.", "Anonymiser les rangs ou trier les lignes d'activité par nombre de soumissions jusqu'à la clôture."],
                    ["Notation LLM désactivée", "Les réponses de texte libre attendent une décision humaine ; le pipeline et les adaptateurs existent sans être actifs.", "Réactiver après décision humaine sur le fournisseur, le budget et la posture légale."],
                ],
            },
        ],
    },
    {
        "number": 10,
        "title": "Conclusion",
        "blocks": [
            {"type": "h2", "text": "10.1 Réalisations"},
            {
                "type": "p",
                "text": (
                    "Jaweb dispose d'un socle complet : authentification par rôles, gestion des "
                    "classes et des élèves, auteur de programmes, boucle en direct, "
                    "participations, soumissions uniques, correction déterministe, surveillant, "
                    "classement et historique. La base de données compte neuf tables cohérentes, "
                    "des contraintes d'unicité utiles et des migrations reproductibles. Le "
                    "serveur détient la totalité des décisions sensibles et l'interface reste "
                    "volontairement simple."
                ),
            },
            {
                "type": "bullets",
                "items": [
                    "Une bonne réponse vaut toujours le barème complet, sans pénalité de temps.",
                    "Le crédit partiel en choix multiple est proportionnel et sans pénalité des sélections erronées.",
                    "La normalisation multilingue permet une correction immédiate par alias sans appel réseau.",
                    "Les données élève sont réduites au strict minimum et protégées par des sérialiseurs à liste blanche.",
                ],
            },
            {"type": "h2", "text": "10.2 Limites"},
            {
                "type": "bullets",
                "items": [
                    "Deux défauts restent ouverts dans TODO.md : la lecture masquée des réglages et la fuite de classement des examens at_close (§9.7).",
                    "La notation LLM automatique est désactivée : la file de révision humaine est donc la voie normale pour les textes libres.",
                    "Les tests de bout en bout Playwright, l'audit de sécurité final et les exercices de sauvegarde/restauration de la phase 8 ne sont pas achevés.",
                    "Certaines pages de spécification décrivent un comportement plus avancé que le chemin réel du code : ce rapport a délibérément privilégié le code.",
                    "Aucune capture d'écran réelle n'était disponible dans le dépôt ; les figures sont des diagrammes SVG vérifiables et non des simulations d'interface.",
                ],
            },
            {"type": "h2", "text": "10.3 Améliorations futures"},
            {
                "type": "bullets",
                "items": [
                    "Corriger les deux défauts ouverts et ajouter un test de non-régression pour chacun.",
                    "Réactiver la notation LLM après arbitrage humain sur le fournisseur, le coût et la conformité Law 18-07 / ANPDP.",
                    "Terminer la suite Playwright, l'audit §10, le Dockerfile, le runbook et le test de restauration Turso.",
                    "Valider sur le terrain l'internationalisation élève français / arabe et le rendu RTL.",
                    "Envisager, après la v1, les thèmes sombres, les banques de questions et un différé question par question.",
                ],
            },
            {
                "type": "p",
                "text": (
                    "Le projet atteint ainsi son objectif principal : rendre une séance de "
                    "classe interactive et mesurable sans dépendre d'un service externe pour la "
                    "partie déterministe, tout en gardant à l'enseignant la maîtrise finale de "
                    "la correction."
                ),
            },
        ],
    },
    {
        "number": 11,
        "title": "Glossaire et références",
        "blocks": [
            {"type": "h2", "text": "11.1 Glossaire"},
            {
                "type": "table",
                "caption": "Glossaire des termes employés",
                "headers": ["Terme", "Définition"],
                "rows": [
                    ["Alias", "Réponse attendue acceptée après normalisation ; déclenche une correction instantanée."],
                    ["Argon2id", "Fonction de hachage de mot de passe résistante aux attaques matérielles ; paramètres m = 19 456, t = 2, p = 1."],
                    ["At_close", "Mode de visibilité qui retient verdict, score, points et commentaire jusqu'à la clôture de l'exercice."],
                    ["Classe", "Section scolaire ; unité de l'activité en direct, du surveillant et du classement."],
                    ["Clé étrangère (FK)", "Colonne référençant la clé primaire d'une autre table ; ici en ON DELETE NO ACTION."],
                    ["Clé primaire (PK)", "Identifiant unique d'une ligne, stocké sous forme de texte UUID."],
                    ["Contrat zod", "Schéma de validation TypeScript partagé entre le client et le serveur."],
                    ["Correction déterministe", "Correction sans modèle de langage, calculée par une règle explicite."],
                    ["Drizzle ORM", "Bibliothèque de définition et d'interrogation du schéma ; drizzle-kit génère les migrations."],
                    ["Énumération applicative", "Ensemble de valeurs validé dans le code, stocké en TEXT sans contrainte CHECK SQLite."],
                    ["Exercice", "Suite ordonnée de questions, de type exercise ou exam, appartenant à un module et à une classe."],
                    ["Feedback", "Commentaire pédagogique court, masqué aux élèves pendant le direct."],
                    ["Flagged", "Marqueur d'une soumission envoyée moins de deux secondes après la première consultation."],
                    ["ISO-8601", "Format de date et d'heure utilisé pour tous les horodatages, en UTC."],
                    ["JSON", "Format des colonnes options, correct_option_ids, key_points, aliases et answer."],
                    ["LibSQL / Turso", "Moteur SQLite et son hébergement ; même code en fichier local et en service distant."],
                    ["Migration", "Fichier SQL versionné généré par drizzle-kit, appliqué dans l'ordre."],
                    ["Module", "Groupe ordonné d'exercices servant à structurer le programme."],
                    ["Normalisation", "Transformation du texte (arabe, français, ponctuation) avant comparaison des alias."],
                    ["Participation", "Ligne indiquant qu'un élève a ouvert l'exercice, avec première et dernière consultation."],
                    ["Polling adaptatif", "Interrogation périodique espacée de 5 à 30 secondes, suspendue quand l'onglet est caché."],
                    ["Provider_settings", "Ligne singleton id='grading' : fournisseur, modèle, clé chiffrée et visibilité du classement."],
                    ["Score", "Nombre réel dans [0, 1] dont est dérivé le verdict."],
                    ["ServerTime", "Horodatage serveur fourni dans les charges utiles pour synchroniser les compte à rebours."],
                    ["Soumission", "Réponse d'un élève à une question, unique sauf déverrouillage par l'enseignant."],
                    ["SPA", "Application monopage React servie sous la même origine que l'API en production."],
                    ["Top10_self", "Mode de classement montrant les dix premiers et la propre ligne de l'élève."],
                    ["UNIQUE partiel", "Index d'unicité appliqué seulement aux lignes où archived_at est NULL."],
                    ["Verdict", "Étiquette dérivée du score : correct, partial ou wrong."],
                ],
            },
            {"type": "h2", "text": "11.2 Références internes"},
            {
                "type": "bullets",
                "items": [
                    "AGENTS.md — manuel d'exploitation, design system (§11), pile (§2), sécurité (§10), notation et score (§9).",
                    "ROADMAP.md — phases, critères d'acceptation et décision de comportement du 26/11/2026 (phase 4).",
                    "apps/api/src/db/schema.ts — source de vérité des neuf tables et des index.",
                    "apps/api/src/db/migrations/0000_baseline.sql à 0005_boards.sql — SQL généré par drizzle-kit.",
                    "apps/api/src/services/submissions.ts et scoring.ts — chemin réel de soumission, alias, points et verdicts.",
                    "apps/api/src/lib/password.ts et session.ts — paramètres argon2id et gestion des jetons/cookies.",
                    "docs/phase-4-notes.md — état des adaptateurs et décision humaine encore ouverte sur le fournisseur.",
                    "TODO.md — deux défauts ouverts reportés en §9.7.",
                    "packages/shared — contrats zod, unions de réponses et normalisation multilingue.",
                ],
            },
            {"type": "h2", "text": "11.3 Références externes"},
            {
                "type": "bullets",
                "items": [
                    "React — https://react.dev/",
                    "Hono — https://hono.dev/",
                    "Drizzle ORM — https://orm.drizzle.team/",
                    "Turso et libSQL — https://turso.tech/ et https://docs.turso.tech/",
                    "zod — https://zod.dev/",
                    "TanStack Query — https://tanstack.com/query/latest",
                    "python-docx — https://python-docx.readthedocs.io/",
                    "segno (génération du QR code) — https://segno.readthedocs.io/",
                ],
            },
        ],
    },
])
