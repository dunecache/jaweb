-- =============================================================================
-- Jaweb — schéma SQLite / libSQL autonome (fichier de documentation)
-- =============================================================================
-- Portée : recrée exactement les 9 tables de l'application telles qu'elles
-- résultent de apps/api/src/db/schema.ts et des migrations générées
-- 0000_baseline.sql … 0005_boards.sql. Aucune donnée de production, aucun
-- secret, aucune clé d'API ne figure ici. Les données de démonstration
-- (fictives) se trouvent dans queries.sql.
--
-- Ordre de création : les migrations générées créent parfois une table enfant
-- avant son parent (ex. sessions avant users) ; ce fichier autonome crée
-- d'abord les parents afin d'être exécutable sur une base vierge avec
-- PRAGMA foreign_keys = ON.
--
-- À propos des CHECK : les migrations Drizzle générées ne contiennent aucun
-- CHECK. Ceux ajoutés ci-dessous ne font que DOCUMENTER les invariants déjà
-- validés par les schémas zod de l'application (énums, score dans [0, 1],
-- drapeaux 0/1, singleton de configuration). Toute donnée valide pour
-- l'application passe ces contraintes. Pour l'application, ce sont les
-- migrations générées qui font foi ; ce fichier sert à l'exploration et aux
-- tests. La règle « une seule exercice live par classe » est vérifiée dans
-- une transaction côté serveur et ne peut pas être exprimée par un CHECK.
-- =============================================================================

PRAGMA foreign_keys = ON;

-- Classes (sections) : portée de la vie en direct, des listes et des classements.
CREATE TABLE classes (
    id          TEXT PRIMARY KEY NOT NULL,
    name        TEXT NOT NULL,
    position    INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL,
    archived_at TEXT NULL
);

-- Comptes : un seul enseignant, des élèves rattachés (éventuellement) à une classe.
CREATE TABLE users (
    id            TEXT PRIMARY KEY NOT NULL,
    username      TEXT NOT NULL,
    display_name  TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
    password_hash TEXT NOT NULL,
    class_id      TEXT NULL REFERENCES classes(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    created_at    TEXT NOT NULL,
    archived_at   TEXT NULL
);

-- Sessions : seul le hash du jeton est stocké ; expiration glissante de 7 jours.
CREATE TABLE sessions (
    id           TEXT PRIMARY KEY NOT NULL,
    user_id      TEXT NOT NULL REFERENCES users(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    token_hash   TEXT NOT NULL,
    expires_at   TEXT NOT NULL,
    created_at   TEXT NOT NULL,
    last_used_at TEXT NOT NULL
);

-- Modules du programme, ordonnés par position ; suppression par archivage.
CREATE TABLE modules (
    id          TEXT PRIMARY KEY NOT NULL,
    title       TEXT NOT NULL,
    description TEXT NULL,
    position    INTEGER NOT NULL DEFAULT 0,
    created_at  TEXT NOT NULL,
    archived_at TEXT NULL
);

-- Exercices et examens. Le statut est un cache de la logique de cycle de vie
-- calculée côté serveur (aucun timer) ; archive-only pour les suppressions.
CREATE TABLE exercises (
    id                    TEXT PRIMARY KEY NOT NULL,
    module_id             TEXT NOT NULL REFERENCES modules(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    class_id              TEXT NOT NULL REFERENCES classes(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    title                 TEXT NOT NULL,
    description           TEXT NULL,
    type                  TEXT NOT NULL CHECK (type IN ('exercise', 'exam')),
    status                TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'scheduled', 'live', 'closed')),
    verdict_visibility    TEXT NOT NULL CHECK (verdict_visibility IN ('immediate', 'at_close')),
    opens_at              TEXT NULL,
    closes_at             TEXT NULL,
    speed_window_seconds  INTEGER NOT NULL DEFAULT 120,
    weight_correct        REAL NOT NULL DEFAULT 0.75,
    weight_speed          REAL NOT NULL DEFAULT 0.25,
    created_by            TEXT NOT NULL REFERENCES users(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    created_at            TEXT NOT NULL,
    updated_at            TEXT NOT NULL
);

-- Questions d'un exercice. Les champs de correction ne sont jamais exposés
-- aux élèves tant que l'exercice est en direct (sérialisation côté serveur).
CREATE TABLE questions (
    id                 TEXT PRIMARY KEY NOT NULL,
    exercise_id        TEXT NOT NULL REFERENCES exercises(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    position           INTEGER NOT NULL,
    prompt             TEXT NOT NULL,
    kind               TEXT NOT NULL CHECK (kind IN ('single_choice', 'multi_select', 'free_text')),
    options            TEXT NULL,             -- JSON : [{id, text}]
    correct_option_ids TEXT NULL,             -- JSON : [id, ...]
    model_answer       TEXT NULL,
    key_points         TEXT NULL,             -- JSON : [texte, ...]
    aliases            TEXT NULL,             -- JSON : [réponse normalisée, ...]
    points             INTEGER NOT NULL DEFAULT 10,
    partial_credit     INTEGER NOT NULL DEFAULT 0 CHECK (partial_credit IN (0, 1)),
    created_at         TEXT NOT NULL
);

-- Première consultation de l'exercice par un élève : started_at est écrit
-- une seule fois et sert d'ancre de temporisation pour le monitoring.
CREATE TABLE participations (
    id           TEXT PRIMARY KEY NOT NULL,
    exercise_id  TEXT NOT NULL REFERENCES exercises(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    student_id   TEXT NOT NULL REFERENCES users(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    started_at   TEXT NOT NULL,
    last_seen_at TEXT NOT NULL
);

-- Réponses. score est un réel dans [0, 1] ; verdict en est dérivé côté serveur.
CREATE TABLE submissions (
    id           TEXT PRIMARY KEY NOT NULL,
    exercise_id  TEXT NOT NULL REFERENCES exercises(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    question_id  TEXT NOT NULL REFERENCES questions(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    student_id   TEXT NOT NULL REFERENCES users(id) ON UPDATE NO ACTION ON DELETE NO ACTION,
    answer       TEXT NULL,                   -- JSON : union discriminée Answer
    submitted_at TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'grading' CHECK (status IN ('grading', 'graded', 'needs_review')),
    score        REAL NULL CHECK (score IS NULL OR (score >= 0 AND score <= 1)),
    verdict      TEXT NULL CHECK (verdict IS NULL OR verdict IN ('correct', 'partial', 'wrong')),
    feedback     TEXT NULL,
    graded_by    TEXT NULL CHECK (graded_by IS NULL OR graded_by IN ('auto', 'llm', 'teacher')),
    graded_at    TEXT NULL,
    points       INTEGER NULL CHECK (points IS NULL OR points >= 0),
    flagged      INTEGER NOT NULL DEFAULT 0 CHECK (flagged IN (0, 1)),
    archived_at  TEXT NULL
);

-- Configuration singleton de l'évaluateur (id = 'grading'). Les clés sont
-- chiffrées côté serveur ; ce fichier ne contient aucune valeur secrète.
CREATE TABLE provider_settings (
    id                      TEXT PRIMARY KEY NOT NULL CHECK (id = 'grading'),
    provider                TEXT NOT NULL CHECK (provider IN ('google', 'opencode', 'openai', 'anthropic', 'openrouter', 'ollama', 'fake')),
    model                   TEXT NOT NULL,
    api_key_ciphertext      TEXT NULL,
    api_key_last4           TEXT NULL,
    base_url                TEXT NULL,
    tested_at               TEXT NULL,
    test_ok                 INTEGER NULL CHECK (test_ok IS NULL OR test_ok IN (0, 1)),
    leaderboard_visibility  TEXT NOT NULL DEFAULT 'top10_self' CHECK (leaderboard_visibility IN ('full', 'top10_self', 'hidden')),
    updated_at              TEXT NOT NULL
);

-- Index (noms identiques à ceux générés par Drizzle).
CREATE INDEX classes_position_idx ON classes (position);
CREATE UNIQUE INDEX users_username_idx ON users (username);
CREATE UNIQUE INDEX sessions_token_hash_idx ON sessions (token_hash);
CREATE INDEX sessions_user_id_idx ON sessions (user_id);
CREATE INDEX modules_position_idx ON modules (position);
CREATE INDEX exercises_module_idx ON exercises (module_id);
CREATE INDEX exercises_class_status_idx ON exercises (class_id, status);
CREATE INDEX questions_exercise_idx ON questions (exercise_id, position);
CREATE UNIQUE INDEX participations_exercise_student_idx ON participations (exercise_id, student_id);
-- Une seule réponse active par (question, élève) ; une réponse archivée
-- (replacement lors d'un « unlock ») autorise une nouvelle ligne.
CREATE UNIQUE INDEX submissions_question_student_idx ON submissions (question_id, student_id) WHERE archived_at IS NULL;
CREATE INDEX submissions_exercise_idx ON submissions (exercise_id);
