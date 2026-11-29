import { useEffect, useState } from "react";

export type ShowcaseLocale = "en" | "fr";

/**
 * The showcase is public: it never uses the authenticated app's i18n provider
 * (and never calls the API). This dictionary is deliberately self-contained.
 */
export interface ShowcaseCopy {
  skipToContent: string;
  language: {
    label: string;
    english: string;
    french: string;
  };
  header: {
    logIn: string;
    openDashboard: string;
    navigation: string;
  };
  hero: {
    arabicName: string;
    kicker: string;
    description: string;
    explore: string;
    documentation: string;
    scanLabel: string;
    qrAlt: string;
    qrCaption: string;
  };
  overview: {
    eyebrow: string;
    title: string;
    intro: string;
    problemTitle: string;
    problem: string;
    objectivesTitle: string;
    objectives: string[];
    usersTitle: string;
    users: string[];
    capabilitiesTitle: string;
    capabilities: string[];
    statusTitle: string;
    status: string;
  };
  howItWorks: {
    eyebrow: string;
    title: string;
    intro: string;
    teacherTitle: string;
    teacherSteps: string[];
    studentTitle: string;
    studentSteps: string[];
  };
  architecture: {
    eyebrow: string;
    title: string;
    intro: string;
    stack: Array<{ label: string; detail: string }>;
    diagramAlt: string;
    diagramCaption: string;
  };
  database: {
    eyebrow: string;
    title: string;
    intro: string;
    diagramAlt: string;
    diagramCaption: string;
    tablesTitle: string;
    tables: Array<{ name: string; description: string }>;
    keysTitle: string;
    keys: string[];
    relationshipsTitle: string;
    relationships: string[];
  };
  documentation: {
    eyebrow: string;
    title: string;
    intro: string;
    files: Array<{
      href: string;
      label: string;
      detail: string;
      meta: string;
      download: boolean;
    }>;
    note: string;
  };
  footer: {
    tagline: string;
    infoTitle: string;
    info: string;
    exploreTitle: string;
    documentation: string;
    studentArea: string;
    placeholder: string;
  };
}

export const LIVE_URL = "https://jaweb-olive.vercel.app/";

const COPY: Record<ShowcaseLocale, ShowcaseCopy> = {
  en: {
    skipToContent: "Skip to content",
    language: {
      label: "Showcase language",
      english: "EN",
      french: "FR",
    },
    header: {
      logIn: "Log in",
      openDashboard: "Open dashboard",
      navigation: "Public navigation",
    },
    hero: {
      arabicName: "جاوب",
      kicker: "Live classroom answers",
      description:
        "Jaweb is a classroom platform for one teacher and their students. Build a curriculum, push an exercise live, and follow every answer as it comes in.",
      explore: "Explore the project",
      documentation: "View documentation",
      scanLabel: "Scan to open the project",
      qrAlt: "QR code linking to the Jaweb project showcase at jaweb-olive.vercel.app",
      qrCaption: "Open the project on your phone",
    },
    overview: {
      eyebrow: "01 / Project",
      title: "A quieter way to run a live class",
      intro:
        "Jaweb keeps the whole loop in one place: authoring, answering, grading, and review. It is built for a single teacher working with classes of students, on the devices they already have.",
      problemTitle: "The problem",
      problem:
        "Getting a room full of students to answer at the same time usually means a noisy show of hands, a spreadsheet, or a tool that exposes everyone's answers. Jaweb keeps each student's work private and gives the teacher one clear view of the room.",
      objectivesTitle: "Objectives",
      objectives: [
        "Let one teacher organise a curriculum and run it live, class by class.",
        "Give students one simple screen: the exercise that is live for their class.",
        "Grade objective answers instantly and keep ambiguous answers for a teacher decision.",
        "Keep data minimal — a username and a display name, nothing more.",
      ],
      usersTitle: "Who it is for",
      users: [
        "One teacher per deployment, responsible for classes, modules and exercises.",
        "Students grouped into classes; a class is the unit of liveness and ranking.",
      ],
      capabilitiesTitle: "Key capabilities",
      capabilities: [
        "Modules with ordered exercises and exams of three question kinds.",
        "One live exercise per class, opened and closed from the teacher console.",
        "Instant grades for choice questions and alias matches; teacher review for the rest.",
        "Live monitor and a class leaderboard with configurable visibility.",
      ],
      statusTitle: "Current status",
      status:
        "Automatic LLM grading is currently disabled in this deployment. Free-text answers go to teacher review unless they match an alias the teacher has prepared; choice questions and alias matches still grade instantly.",
    },
    howItWorks: {
      eyebrow: "02 / How it works",
      title: "Two workflows, one live loop",
      intro:
        "The server owns time, status and scores. The browser only shows what the server has decided.",
      teacherTitle: "Teacher",
      teacherSteps: [
        "Create a class, then add modules and exercises with their questions.",
        "Push an exercise live for that class — only one can be live at a time.",
        "Watch the monitor: who opened it, who answered, what still needs review.",
        "Override any answer that needs a human decision, then close the exercise.",
      ],
      studentTitle: "Student",
      studentSteps: [
        "Open your current exercise when it is live for your class.",
        "Answer each question: choose options or type a response in your language.",
        "Submit once — the confirm dialog tells you that you cannot resubmit.",
        "See your verdict according to the reveal rule set by your teacher.",
      ],
    },
    architecture: {
      eyebrow: "03 / Architecture",
      title: "A small, explicit stack",
      intro:
        "A React single-page app talks to one Hono API. Request and response shapes live in a shared package, so both sides validate the same contracts.",
      stack: [
        { label: "Web", detail: "React 19 · Vite · Tailwind CSS 4 · shadcn/ui" },
        { label: "API", detail: "Hono 4 · one origin for API and app" },
        { label: "Contracts", detail: "shared zod schemas for every request and response" },
        { label: "Data", detail: "Turso (libSQL) · Drizzle ORM" },
        { label: "Auth", detail: "argon2id · DB-backed session cookie" },
      ],
      diagramAlt:
        "Architecture diagram: the React app, Hono API, shared contracts and libSQL database",
      diagramCaption: "How the browser, API and database fit together.",
    },
    database: {
      eyebrow: "04 / Data model",
      title: "Nine tables, deliberately narrow",
      intro:
        "Every record has a purpose. The model keeps student identity minimal and keeps answer keys away from student responses.",
      diagramAlt:
        "Entity-relationship diagram of the nine Jaweb database tables and their foreign keys",
      diagramCaption: "The nine tables and the relationships between them.",
      tablesTitle: "Tables",
      tables: [
        {
          name: "classes",
          description: "Sections that scope liveness, rosters, monitors and leaderboards.",
        },
        {
          name: "users",
          description: "Teacher and student accounts; usernames are unique and stored lowercase.",
        },
        {
          name: "sessions",
          description: "Login sessions with a hashed cookie token and a seven-day sliding expiry.",
        },
        {
          name: "modules",
          description: "Ordered curriculum groups that exercises belong to.",
        },
        {
          name: "exercises",
          description: "Exercises and exams: type, status, class, reveal rule and schedule.",
        },
        {
          name: "questions",
          description: "Ordered questions of three kinds, with answer keys and points.",
        },
        {
          name: "participations",
          description: "One row per student and exercise; the first view anchors monitoring.",
        },
        {
          name: "submissions",
          description:
            "One answer per question and student: score, verdict, feedback, points and archived_at for retakes.",
        },
        {
          name: "provider_settings",
          description:
            "Singleton grading configuration: provider, model, masked key and leaderboard_visibility.",
        },
      ],
      keysTitle: "Keys and constraints",
      keys: [
        "Primary keys are text UUIDs on every table; provider_settings uses the fixed id 'grading'.",
        "Foreign keys link records — for example questions to exercises and submissions to students.",
        "Unique constraints keep usernames, session tokens, and one active submission per question and student.",
      ],
      relationshipsTitle: "Relationships",
      relationships: [
        "users.class_id → classes.id: a student belongs to one class.",
        "sessions.user_id → users.id: a session belongs to one account.",
        "exercises.module_id → modules.id and exercises.class_id → classes.id.",
        "questions.exercise_id → exercises.id: questions belong to one exercise.",
        "participations.exercise_id → exercises.id and participations.student_id → users.id, unique per pair.",
        "submissions.exercise_id, question_id and student_id → exercises, questions and users; active rows are unique per question and student.",
      ],
    },
    documentation: {
      eyebrow: "05 / Documentation",
      title: "Take the details with you",
      intro: "The project report, database scripts and build notes are available below.",
      files: [
        {
          href: "/docs/report/Jaweb_Project_Report.docx",
          label: "Project report",
          detail: "The full written report of the project.",
          meta: "DOCX · document",
          download: true,
        },
        {
          href: "/docs/database/database.sql",
          label: "Database schema",
          detail: "Tables, keys and constraints as SQL.",
          meta: "SQL · ~9 KB",
          download: true,
        },
        {
          href: "/docs/database/queries.sql",
          label: "Example queries",
          detail: "Queries used to explore the data.",
          meta: "SQL · ~20 KB",
          download: true,
        },
        {
          href: "/docs/README.md",
          label: "Documentation index",
          detail: "How the artifacts are built and checked.",
          meta: "Markdown · ~2 KB",
          download: false,
        },
      ],
      note: "Files are served from this site; no sign-in is needed to download them.",
    },
    footer: {
      tagline: "Jaweb — جاوب — live classroom answers.",
      infoTitle: "About this project",
      info: "An academic classroom project: one teacher, classes of students, and answers that stay their own.",
      exploreTitle: "Explore",
      documentation: "Documentation",
      studentArea: "Student area",
      placeholder: "Projet académique — informations étudiant/enseignant à compléter",
    },
  },
  fr: {
    skipToContent: "Aller au contenu",
    language: {
      label: "Langue de la présentation",
      english: "EN",
      french: "FR",
    },
    header: {
      logIn: "Se connecter",
      openDashboard: "Ouvrir le tableau de bord",
      navigation: "Navigation publique",
    },
    hero: {
      arabicName: "جاوب",
      kicker: "Réponses en direct en classe",
      description:
        "Jaweb est une plateforme de classe pour un enseignant et ses élèves. Composez un programme, lancez un exercice en direct et suivez chaque réponse au fur et à mesure.",
      explore: "Découvrir le projet",
      documentation: "Voir la documentation",
      scanLabel: "Scanner pour ouvrir le projet",
      qrAlt: "Code QR menant à la présentation du projet Jaweb sur jaweb-olive.vercel.app",
      qrCaption: "Ouvrez le projet sur votre téléphone",
    },
    overview: {
      eyebrow: "01 / Projet",
      title: "Une façon plus calme de mener un cours en direct",
      intro:
        "Jaweb réunit tout le parcours : création, réponses, correction et relecture. Il est conçu pour un seul enseignant travaillant avec des classes d'élèves, sur les appareils qu'ils possèdent déjà.",
      problemTitle: "Le problème",
      problem:
        "Faire répondre une salle entière en même temps passe souvent par une levée de main, un tableur ou un outil qui expose les réponses de tout le monde. Jaweb garde le travail de chaque élève privé et donne à l'enseignant une vue claire de la classe.",
      objectivesTitle: "Objectifs",
      objectives: [
        "Permettre à un enseignant d'organiser un programme et de le lancer en direct, classe par classe.",
        "Offrir aux élèves un seul écran : l'exercice en direct pour leur classe.",
        "Corriger instantanément les réponses objectives et garder les autres pour une décision humaine.",
        "Limiter les données à un identifiant et un nom affiché, rien de plus.",
      ],
      usersTitle: "Public visé",
      users: [
        "Un seul enseignant par installation, responsable des classes, modules et exercices.",
        "Des élèves regroupés en classes ; la classe est l'unité du direct et du classement.",
      ],
      capabilitiesTitle: "Fonctionnalités clés",
      capabilities: [
        "Des modules avec des exercices et examens ordonnés, de trois types de questions.",
        "Un seul exercice en direct par classe, lancé et clôturé depuis la console enseignante.",
        "Correction instantanée pour les choix et les alias ; relecture enseignante pour le reste.",
        "Un moniteur en direct et un classement de classe à visibilité configurable.",
      ],
      statusTitle: "État actuel",
      status:
        "La correction automatique par LLM est actuellement désactivée dans ce déploiement. Les réponses libres partent en relecture enseignante, sauf si elles correspondent à un alias préparé par l'enseignant ; les questions à choix et les alias restent corrigés instantanément.",
    },
    howItWorks: {
      eyebrow: "02 / Fonctionnement",
      title: "Deux parcours, une boucle en direct",
      intro:
        "Le serveur gère le temps, les statuts et les scores. Le navigateur n'affiche que ce que le serveur a décidé.",
      teacherTitle: "Enseignant",
      teacherSteps: [
        "Créez une classe, puis des modules et des exercices avec leurs questions.",
        "Lancez un exercice en direct pour cette classe — un seul peut être actif à la fois.",
        "Suivez le moniteur : qui a ouvert, qui a répondu, que reste-t-il à relire ?",
        "Corrigez toute réponse nécessitant une décision humaine, puis clôturez l'exercice.",
      ],
      studentTitle: "Élève",
      studentSteps: [
        "Ouvrez votre exercice actuel lorsqu'il est en direct pour votre classe.",
        "Répondez à chaque question : choisissez des options ou saisissez une réponse dans votre langue.",
        "Envoyez une seule fois — la confirmation rappelle que vous ne pouvez pas réenvoyer.",
        "Consultez votre verdict selon la règle d'affichage choisie par votre enseignant.",
      ],
    },
    architecture: {
      eyebrow: "03 / Architecture",
      title: "Une pile petite et explicite",
      intro:
        "Une application monopage React parle à une seule API Hono. les formats de requêtes et de réponses vivent dans un paquet partagé, pour que les deux côtés valident les mêmes contrats.",
      stack: [
        { label: "Web", detail: "React 19 · Vite · Tailwind CSS 4 · shadcn/ui" },
        { label: "API", detail: "Hono 4 · API et application sur une même origine" },
        { label: "Contrats", detail: "schémas zod partagés pour chaque requête et réponse" },
        { label: "Données", detail: "Turso (libSQL) · Drizzle ORM" },
        { label: "Auth", detail: "argon2id · cookie de session en base" },
      ],
      diagramAlt:
        "Schéma d'architecture : l'application React, l'API Hono, les contrats partagés et la base libSQL",
      diagramCaption: "Comment le navigateur, l'API et la base s'assemblent.",
    },
    database: {
      eyebrow: "04 / Modèle de données",
      title: "Neuf tables, volontairement étroites",
      intro:
        "Chaque enregistrement a un rôle. Le modèle garde l'identité des élèves minimale et éloigne les corrigés des réponses.",
      diagramAlt:
        "Schéma entité-relation des neuf tables de la base Jaweb et de leurs clés étrangères",
      diagramCaption: "Les neuf tables et les liens entre elles.",
      tablesTitle: "Tables",
      tables: [
        {
          name: "classes",
          description:
            "Sections qui délimitent le direct, les listes, le moniteur et les classements.",
        },
        {
          name: "users",
          description:
            "Comptes enseignants et élèves ; identifiants uniques, stockés en minuscules.",
        },
        {
          name: "sessions",
          description: "Sessions avec jeton de cookie haché et expiration glissante de sept jours.",
        },
        {
          name: "modules",
          description: "Groupes ordonnés du programme auxquels appartiennent les exercices.",
        },
        {
          name: "exercises",
          description:
            "Exercices et examens : type, statut, classe, règle d'affichage et planning.",
        },
        {
          name: "questions",
          description: "Questions ordonnées de trois types, avec corrigé et points.",
        },
        {
          name: "participations",
          description: "Une ligne par élève et exercice ; la première consultation sert de repère.",
        },
        {
          name: "submissions",
          description:
            "Une réponse par question et élève : score, verdict, commentaire, points et archived_at pour les reprises.",
        },
        {
          name: "provider_settings",
          description:
            "Configuration unique de correction : fournisseur, modèle, clé masquée et leaderboard_visibility.",
        },
      ],
      keysTitle: "Clés et contraintes",
      keys: [
        "Les clés primaires sont des UUID texte sur chaque table ; provider_settings utilise l'id fixe 'grading'.",
        "Les clés étrangères relient les enregistrements — par exemple questions aux exercices et submissions aux élèves.",
        "Des contraintes d'unicité protègent les identifiants, les jetons de session et une seule réponse active par question et élève.",
      ],
      relationshipsTitle: "Relations",
      relationships: [
        "users.class_id → classes.id : un élève appartient à une classe.",
        "sessions.user_id → users.id : une session appartient à un compte.",
        "exercises.module_id → modules.id et exercises.class_id → classes.id.",
        "questions.exercise_id → exercises.id : les questions appartiennent à un exercice.",
        "participations.exercise_id → exercises.id et participations.student_id → users.id, unique par paire.",
        "submissions.exercise_id, question_id et student_id → exercises, questions et users ; les lignes actives sont uniques par question et élève.",
      ],
    },
    documentation: {
      eyebrow: "05 / Documentation",
      title: "Emportez les détails",
      intro:
        "Le rapport de projet, les scripts de base de données et les notes de build sont ci-dessous.",
      files: [
        {
          href: "/docs/report/Jaweb_Project_Report.docx",
          label: "Rapport de projet",
          detail: "Le rapport écrit complet du projet.",
          meta: "DOCX · document",
          download: true,
        },
        {
          href: "/docs/database/database.sql",
          label: "Schéma de base",
          detail: "Tables, clés et contraintes en SQL.",
          meta: "SQL · ~9 Ko",
          download: true,
        },
        {
          href: "/docs/database/queries.sql",
          label: "Requêtes d'exemple",
          detail: "Requêtes utilisées pour explorer les données.",
          meta: "SQL · ~20 Ko",
          download: true,
        },
        {
          href: "/docs/README.md",
          label: "Index de la documentation",
          detail: "Comment les artefacts sont construits et vérifiés.",
          meta: "Markdown · ~2 Ko",
          download: false,
        },
      ],
      note: "Les fichiers sont servis depuis ce site ; aucune connexion n'est nécessaire.",
    },
    footer: {
      tagline: "Jaweb — جاوب — réponses en direct en classe.",
      infoTitle: "À propos du projet",
      info: "Un projet académique de classe : un enseignant, des classes d'élèves et des réponses qui restent les leurs.",
      exploreTitle: "Explorer",
      documentation: "Documentation",
      studentArea: "Espace élève",
      placeholder: "Projet académique — informations étudiant/enseignant à compléter",
    },
  },
};

const STORAGE_KEY = "jaweb:showcase-locale";

function readLocale(): ShowcaseLocale {
  try {
    return localStorage.getItem(STORAGE_KEY) === "fr" ? "fr" : "en";
  } catch {
    // Storage can be blocked (private mode); the default stays English.
    return "en";
  }
}

/** Public, API-free locale state for the showcase only. */
export function useShowcaseLocale() {
  const [locale, setLocale] = useState<ShowcaseLocale>(readLocale);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, locale);
    } catch {
      // A blocked storage write must not break the page.
    }
  }, [locale]);

  return { locale, setLocale, copy: COPY[locale] };
}
