-- =============================================================================
-- Jaweb — exemples de requêtes SQLite / libSQL (documentation + tests)
-- =============================================================================
-- Toutes les requêtes ci-dessous portent sur le schéma de database.sql et
-- utilisent uniquement des tables/colonnes réelles. Les données insérées sont
-- entièrement fictives (aucune donnée ni identifiant réel). Les marqueurs
-- "-- @check: nom" servent uniquement au script de validation test_sql.py.
-- =============================================================================

-- -----------------------------------------------------------------------------
-- 0. Jeu de données synthétique (noms fictifs, mot de passe factice, clé factice)
-- -----------------------------------------------------------------------------

-- Deux classes de démonstration.
INSERT INTO classes (id, name, position, created_at, archived_at) VALUES
    ('demo-cls-a', 'Classe Démo A', 1, '2026-11-01T08:00:00.000Z', NULL),
    ('demo-cls-b', 'Classe Démo B', 2, '2026-11-01T08:00:00.000Z', NULL);

-- Un enseignant fictif, six élèves actifs et un élève archivé.
INSERT INTO users (id, username, display_name, role, password_hash, class_id, created_at, archived_at) VALUES
    ('demo-u-teacher', 'enseignant.demo', 'Enseignant Démo', 'teacher', 'empreinte-factice', NULL, '2026-11-01T08:00:00.000Z', NULL),
    ('demo-u-s1', 'eleve.demo01', 'Élève Démo 01', 'student', 'empreinte-factice', 'demo-cls-a', '2026-11-01T08:05:00.000Z', NULL),
    ('demo-u-s2', 'eleve.demo02', 'Élève Démo 02', 'student', 'empreinte-factice', 'demo-cls-a', '2026-11-01T08:06:00.000Z', NULL),
    ('demo-u-s3', 'eleve.demo03', 'Élève Démo 03', 'student', 'empreinte-factice', 'demo-cls-a', '2026-11-01T08:07:00.000Z', NULL),
    ('demo-u-s4', 'eleve.demo04', 'Élève Démo 04', 'student', 'empreinte-factice', 'demo-cls-b', '2026-11-01T08:08:00.000Z', NULL),
    ('demo-u-s5', 'eleve.demo05', 'Élève Démo 05', 'student', 'empreinte-factice', 'demo-cls-b', '2026-11-01T08:09:00.000Z', NULL),
    ('demo-u-s6', 'eleve.demo06', 'Élève Démo 06', 'student', 'empreinte-factice', 'demo-cls-a', '2026-11-01T08:10:00.000Z', '2026-11-20T10:00:00.000Z'),
    ('demo-u-s7', 'eleve.demo07', 'Élève Démo 07', 'student', 'empreinte-factice', 'demo-cls-a', '2026-11-02T08:11:00.000Z', NULL);

-- Une session de démonstration (hash factice, jamais un jeton réel).
INSERT INTO sessions (id, user_id, token_hash, expires_at, created_at, last_used_at) VALUES
    ('demo-sess-1', 'demo-u-s1', 'hash-de-jeton-factice-01', '2026-12-06T09:00:00.000Z', '2026-11-29T09:00:00.000Z', '2026-11-29T09:01:00.000Z');

-- Modules et exercices : un direct, un exercice clos, un examen clos et un brouillon.
INSERT INTO modules (id, title, description, position, created_at, archived_at) VALUES
    ('demo-mod-1', 'Module Démo 1', 'Fractions', 1, '2026-11-01T08:00:00.000Z', NULL),
    ('demo-mod-2', 'Module Démo 2', 'Révision', 2, '2026-11-01T08:00:00.000Z', NULL);

INSERT INTO exercises (id, module_id, class_id, title, description, type, status, verdict_visibility, opens_at, closes_at, speed_window_seconds, weight_correct, weight_speed, created_by, created_at, updated_at) VALUES
    ('demo-ex-live', 'demo-mod-1', 'demo-cls-a', 'Exercice en direct Démo', 'Trois questions fictives', 'exercise', 'live', 'immediate', '2026-11-28T09:00:00.000Z', '2026-11-30T09:00:00.000Z', 120, 1, 0, 'demo-u-teacher', '2026-11-27T10:00:00.000Z', '2026-11-28T09:00:00.000Z'),
    ('demo-ex-closed', 'demo-mod-1', 'demo-cls-a', 'Exercice clos Démo', 'Verdicts révélés à la clôture', 'exercise', 'closed', 'at_close', '2026-11-08T09:00:00.000Z', '2026-11-10T09:00:00.000Z', 120, 1, 0, 'demo-u-teacher', '2026-11-07T10:00:00.000Z', '2026-11-10T09:00:00.000Z'),
    ('demo-ex-b', 'demo-mod-2', 'demo-cls-b', 'Examen clos Démo', 'Départage par heure', 'exam', 'closed', 'at_close', '2026-11-12T09:00:00.000Z', '2026-11-14T09:00:00.000Z', 120, 1, 0, 'demo-u-teacher', '2026-11-11T10:00:00.000Z', '2026-11-14T09:00:00.000Z'),
    ('demo-ex-draft', 'demo-mod-2', 'demo-cls-b', 'Brouillon Démo', NULL, 'exercise', 'draft', 'immediate', NULL, NULL, 120, 1, 0, 'demo-u-teacher', '2026-11-20T10:00:00.000Z', '2026-11-20T10:00:00.000Z');

-- Questions : choix simple, choix multiple avec crédit partiel, texte libre.
INSERT INTO questions (id, exercise_id, position, prompt, kind, options, correct_option_ids, model_answer, key_points, aliases, points, partial_credit, created_at) VALUES
    ('demo-q-live-1', 'demo-ex-live', 1, 'Quelle est la moitié de 10 ?', 'single_choice', '[{"id":"a","text":"4"},{"id":"b","text":"5"},{"id":"c","text":"6"}]', '["b"]', NULL, NULL, NULL, 10, 0, '2026-11-27T10:05:00.000Z'),
    ('demo-q-live-2', 'demo-ex-live', 2, 'Cochez les nombres pairs.', 'multi_select', '[{"id":"a","text":"2"},{"id":"b","text":"3"},{"id":"c","text":"4"}]', '["a","c"]', NULL, NULL, NULL, 20, 1, '2026-11-27T10:06:00.000Z'),
    ('demo-q-live-3', 'demo-ex-live', 3, 'Définissez une fraction.', 'free_text', NULL, NULL, 'Une fraction est un quotient de deux entiers.', '["quotient","deux entiers"]', '["quotient de deux entiers"]', 10, 0, '2026-11-27T10:07:00.000Z'),
    ('demo-q-closed-1', 'demo-ex-closed', 1, 'Combien font 3 + 4 ?', 'single_choice', '[{"id":"a","text":"7"},{"id":"b","text":"8"}]', '["a"]', NULL, NULL, NULL, 10, 0, '2026-11-07T10:05:00.000Z'),
    ('demo-q-b-1', 'demo-ex-b', 1, 'Écrivez 0,5 sous forme de fraction.', 'single_choice', '[{"id":"a","text":"1/2"},{"id":"b","text":"2/5"}]', '["a"]', NULL, NULL, NULL, 10, 0, '2026-11-11T10:05:00.000Z'),
    ('demo-q-b-2', 'demo-ex-b', 2, 'Calculez 12 / 3.', 'single_choice', '[{"id":"a","text":"3"},{"id":"b","text":"4"}]', '["b"]', NULL, NULL, NULL, 10, 0, '2026-11-11T10:06:00.000Z'),
    ('demo-q-draft-1', 'demo-ex-draft', 1, 'Question de brouillon.', 'free_text', NULL, NULL, 'Réponse modèle fictive.', '[]', NULL, 10, 0, '2026-11-20T10:05:00.000Z');

-- Participations : started_at n'est écrit qu'une fois (ancre de l'élève).
INSERT INTO participations (id, exercise_id, student_id, started_at, last_seen_at) VALUES
    ('demo-part-1', 'demo-ex-live', 'demo-u-s1', '2026-11-29T09:00:00.000Z', '2026-11-29T09:04:00.000Z'),
    ('demo-part-2', 'demo-ex-live', 'demo-u-s2', '2026-11-29T09:01:00.000Z', '2026-11-29T09:03:00.000Z'),
    ('demo-part-3', 'demo-ex-live', 'demo-u-s3', '2026-11-29T09:02:00.000Z', '2026-11-29T09:06:00.000Z'),
    ('demo-part-4', 'demo-ex-closed', 'demo-u-s1', '2026-11-09T09:00:00.000Z', '2026-11-09T09:05:00.000Z'),
    ('demo-part-5', 'demo-ex-closed', 'demo-u-s2', '2026-11-09T09:10:00.000Z', '2026-11-09T09:12:00.000Z');

-- Soumissions : score réel, verdict dérivé, points = round(points_question * score).
INSERT INTO submissions (id, exercise_id, question_id, student_id, answer, submitted_at, status, score, verdict, feedback, graded_by, graded_at, points, flagged, archived_at) VALUES
    ('demo-sub-01', 'demo-ex-live', 'demo-q-live-1', 'demo-u-s1', '{"kind":"single_choice","optionId":"b"}', '2026-11-29T09:01:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-29T09:01:00.000Z', 10, 0, NULL),
    ('demo-sub-02', 'demo-ex-live', 'demo-q-live-2', 'demo-u-s1', '{"kind":"multi_select","optionIds":["a"]}', '2026-11-29T09:02:00.000Z', 'graded', 0.5, 'partial', 'Il manque une réponse.', 'auto', '2026-11-29T09:02:00.000Z', 10, 0, NULL),
    ('demo-sub-03', 'demo-ex-live', 'demo-q-live-3', 'demo-u-s1', '{"kind":"free_text","text":"quotient de deux entiers"}', '2026-11-29T09:05:00.000Z', 'graded', 1, 'correct', 'Bonne définition.', 'auto', '2026-11-29T09:05:00.000Z', 10, 0, NULL),
    ('demo-sub-04', 'demo-ex-live', 'demo-q-live-1', 'demo-u-s2', '{"kind":"single_choice","optionId":"a"}', '2026-11-29T09:02:00.000Z', 'graded', 0, 'wrong', 'Ce n''est pas la moitié de 10.', 'auto', '2026-11-29T09:02:00.000Z', 0, 1, NULL),
    ('demo-sub-05', 'demo-ex-live', 'demo-q-live-2', 'demo-u-s2', '{"kind":"multi_select","optionIds":["a","c"]}', '2026-11-29T09:03:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-29T09:03:00.000Z', 20, 0, NULL),
    ('demo-sub-06', 'demo-ex-live', 'demo-q-live-3', 'demo-u-s2', '{"kind":"free_text","text":"un rapport entre deux nombres"}', '2026-11-29T09:03:30.000Z', 'graded', 0.5, 'partial', 'Précisez le quotient.', 'llm', '2026-11-29T09:03:35.000Z', 5, 0, NULL),
    ('demo-sub-07', 'demo-ex-live', 'demo-q-live-1', 'demo-u-s3', '{"kind":"single_choice","optionId":"b"}', '2026-11-29T09:04:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-29T09:04:00.000Z', 10, 0, NULL),
    ('demo-sub-08', 'demo-ex-live', 'demo-q-live-3', 'demo-u-s3', '{"kind":"free_text","text":"réponse ambiguë"}', '2026-11-29T09:06:00.000Z', 'needs_review', NULL, NULL, NULL, NULL, NULL, NULL, 0, NULL),
    ('demo-sub-09', 'demo-ex-live', 'demo-q-live-1', 'demo-u-s6', '{"kind":"single_choice","optionId":"b"}', '2026-11-29T09:10:00.000Z', 'graded', 1, 'correct', 'Ancienne réponse remplacée.', 'teacher', '2026-11-29T09:11:00.000Z', 10, 0, '2026-11-29T09:11:00.000Z'),
    ('demo-sub-10', 'demo-ex-closed', 'demo-q-closed-1', 'demo-u-s1', '{"kind":"single_choice","optionId":"a"}', '2026-11-09T09:03:00.000Z', 'graded', 0.5, 'partial', 'Presque.', 'auto', '2026-11-09T09:03:00.000Z', 5, 0, NULL),
    ('demo-sub-11', 'demo-ex-closed', 'demo-q-closed-1', 'demo-u-s2', '{"kind":"single_choice","optionId":"a"}', '2026-11-09T09:11:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-09T09:11:00.000Z', 10, 0, NULL),
    ('demo-sub-12', 'demo-ex-b', 'demo-q-b-1', 'demo-u-s4', '{"kind":"single_choice","optionId":"a"}', '2026-11-13T09:00:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-13T09:00:00.000Z', 10, 0, NULL),
    ('demo-sub-13', 'demo-ex-b', 'demo-q-b-1', 'demo-u-s5', '{"kind":"single_choice","optionId":"a"}', '2026-11-13T08:55:00.000Z', 'graded', 1, 'correct', 'Exact.', 'auto', '2026-11-13T08:55:00.000Z', 10, 0, NULL);

-- Configuration factice de l'évaluateur (fournisseur « fake », aucune clé).
INSERT INTO provider_settings (id, provider, model, api_key_ciphertext, api_key_last4, base_url, tested_at, test_ok, leaderboard_visibility, updated_at) VALUES
    ('grading', 'fake', 'fake-model', NULL, NULL, NULL, '2026-11-28T10:00:00.000Z', 1, 'top10_self', '2026-11-28T10:00:00.000Z');

-- -----------------------------------------------------------------------------
-- 1. Élèves actifs (les comptes archivés sont exclus)
-- -----------------------------------------------------------------------------
-- @check: active_students
SELECT id, username, display_name, class_id
FROM users
WHERE role = 'student' AND archived_at IS NULL
ORDER BY username;

-- -----------------------------------------------------------------------------
-- 2. Toutes les classes et leurs élèves actifs (inclut les classes vides)
-- -----------------------------------------------------------------------------
-- @check: classes_students
SELECT c.name AS classe, u.username, u.display_name
FROM classes AS c
LEFT JOIN users AS u
       ON u.class_id = c.id AND u.role = 'student' AND u.archived_at IS NULL
WHERE c.archived_at IS NULL
ORDER BY c.position, u.username;

-- -----------------------------------------------------------------------------
-- 3. Modules et exercices associés (ordre d'affichage)
-- -----------------------------------------------------------------------------
-- @check: modules_exercises
SELECT m.position AS position_module, m.title AS module, e.title AS exercice,
       e.type, e.status, e.verdict_visibility, c.name AS classe
FROM modules AS m
LEFT JOIN exercises AS e ON e.module_id = m.id
LEFT JOIN classes AS c ON c.id = e.class_id
WHERE m.archived_at IS NULL
ORDER BY m.position, e.id;

-- -----------------------------------------------------------------------------
-- 4. Questions d'un exercice (sans les champs de correction)
-- -----------------------------------------------------------------------------
-- @check: questions_live
SELECT id, position, prompt, kind, points, partial_credit
FROM questions
WHERE exercise_id = 'demo-ex-live'
ORDER BY position;

-- -----------------------------------------------------------------------------
-- 5. Soumissions d'un exercice avec les noms des élèves
-- -----------------------------------------------------------------------------
-- @check: submissions_live
SELECT s.id, u.display_name, s.question_id, s.status, s.verdict, s.score, s.points, s.submitted_at
FROM submissions AS s
JOIN users AS u ON u.id = s.student_id
WHERE s.exercise_id = 'demo-ex-live'
  AND s.archived_at IS NULL
  AND u.archived_at IS NULL
ORDER BY u.username, s.submitted_at;

-- -----------------------------------------------------------------------------
-- 6. Nombre d'élèves actifs par classe
-- -----------------------------------------------------------------------------
-- @check: students_per_class
SELECT c.name AS classe, COUNT(u.id) AS nb_eleves
FROM classes AS c
LEFT JOIN users AS u
       ON u.class_id = c.id AND u.role = 'student' AND u.archived_at IS NULL
WHERE c.archived_at IS NULL
GROUP BY c.id, c.name
ORDER BY c.position;

-- -----------------------------------------------------------------------------
-- 7. Statistiques d'un exercice : attendus, reçus, manquants et états
-- -----------------------------------------------------------------------------
-- @check: exercise_stats
WITH stats AS (
    SELECT e.id AS exercice_id,
           e.title AS exercice,
           (SELECT COUNT(*) FROM users AS u
             WHERE u.role = 'student' AND u.archived_at IS NULL AND u.class_id = e.class_id) AS nb_eleves,
           (SELECT COUNT(*) FROM questions AS q WHERE q.exercise_id = e.id) AS nb_questions,
           (SELECT COUNT(*) FROM submissions AS s
             WHERE s.exercise_id = e.id AND s.archived_at IS NULL) AS nb_soumissions,
           (SELECT COUNT(*) FROM submissions AS s
             WHERE s.exercise_id = e.id AND s.archived_at IS NULL AND s.status = 'graded') AS nb_notes,
           (SELECT COUNT(*) FROM submissions AS s
             WHERE s.exercise_id = e.id AND s.archived_at IS NULL AND s.status = 'grading') AS nb_en_cours,
           (SELECT COUNT(*) FROM submissions AS s
             WHERE s.exercise_id = e.id AND s.archived_at IS NULL AND s.status = 'needs_review') AS nb_a_revoir
    FROM exercises AS e
    WHERE e.id = 'demo-ex-live'
)
SELECT exercice, nb_eleves, nb_questions, nb_soumissions, nb_notes, nb_en_cours, nb_a_revoir,
       MAX(0, nb_eleves * nb_questions - nb_soumissions) AS nb_manquants
FROM stats;

-- -----------------------------------------------------------------------------
-- 8. Score moyen par exercice (notes terminées, élèves archivés exclus)
-- -----------------------------------------------------------------------------
-- @check: average_scores
SELECT e.title AS exercice, ROUND(AVG(s.score), 4) AS score_moyen, COUNT(s.id) AS nb_notes
FROM submissions AS s
JOIN exercises AS e ON e.id = s.exercise_id
JOIN users AS u ON u.id = s.student_id
WHERE s.status = 'graded' AND s.score IS NOT NULL
  AND s.archived_at IS NULL AND u.archived_at IS NULL
GROUP BY e.id, e.title
ORDER BY e.id;

-- -----------------------------------------------------------------------------
-- 9. Élèves n'ayant soumis aucune réponse à l'exercice en direct
-- -----------------------------------------------------------------------------
-- @check: non_submitters
SELECT u.username, u.display_name
FROM users AS u
WHERE u.role = 'student'
  AND u.archived_at IS NULL
  AND u.class_id = (SELECT class_id FROM exercises WHERE id = 'demo-ex-live')
  AND NOT EXISTS (
      SELECT 1 FROM submissions AS s
      WHERE s.student_id = u.id
        AND s.exercise_id = 'demo-ex-live'
        AND s.archived_at IS NULL
  )
ORDER BY u.username;

-- -----------------------------------------------------------------------------
-- 10. Classement d'une classe : SUM(points), départage par dernière soumission
--     puis par nom d'utilisateur (identique au service leaderboard.ts)
-- -----------------------------------------------------------------------------
-- @check: leaderboard_a
SELECT u.username,
       u.display_name,
       COALESCE(SUM(CASE WHEN s.status = 'graded' THEN s.points ELSE 0 END), 0) AS total_points,
       MAX(s.submitted_at) AS derniere_soumission
FROM users AS u
LEFT JOIN submissions AS s
       ON s.student_id = u.id
      AND s.exercise_id = 'demo-ex-live'
      AND s.archived_at IS NULL
WHERE u.role = 'student'
  AND u.archived_at IS NULL
  AND u.class_id = 'demo-cls-a'
GROUP BY u.id, u.username, u.display_name
ORDER BY total_points DESC,
         COALESCE(derniere_soumission, '9999-12-31T23:59:59.000Z') ASC,
         u.username ASC;

-- 10b. Second classement : à points égaux, la soumission la plus ancienne gagne.
-- @check: leaderboard_b
SELECT u.username,
       COALESCE(SUM(CASE WHEN s.status = 'graded' THEN s.points ELSE 0 END), 0) AS total_points,
       MAX(s.submitted_at) AS derniere_soumission
FROM users AS u
LEFT JOIN submissions AS s
       ON s.student_id = u.id
      AND s.exercise_id = 'demo-ex-b'
      AND s.archived_at IS NULL
WHERE u.role = 'student'
  AND u.archived_at IS NULL
  AND u.class_id = 'demo-cls-b'
GROUP BY u.id, u.username
ORDER BY total_points DESC,
         COALESCE(derniere_soumission, '9999-12-31T23:59:59.000Z') ASC,
         u.username ASC;

-- -----------------------------------------------------------------------------
-- 11. Mise à jour des informations d'un élève (nom d'affichage)
-- -----------------------------------------------------------------------------
UPDATE users
SET display_name = 'Élève Démo 07 (renommé)'
WHERE id = 'demo-u-s7' AND role = 'student' AND archived_at IS NULL;

-- Vérification du nom mis à jour.
-- @check: renamed_student
SELECT id, display_name FROM users WHERE id = 'demo-u-s7';

-- -----------------------------------------------------------------------------
-- 12. Archivage d'un élève : l'application archive, elle ne supprime pas.
--     Les sessions sont révoquées en même temps (voir services/students.ts).
-- -----------------------------------------------------------------------------
UPDATE users
SET archived_at = '2026-11-29T12:00:00.000Z'
WHERE id = 'demo-u-s3' AND role = 'student' AND archived_at IS NULL;

DELETE FROM sessions WHERE user_id = 'demo-u-s3';

-- Vérification : l'élève archivé n'apparaît plus parmi les actifs.
-- @check: after_archive_active_count
SELECT COUNT(*) FROM users WHERE role = 'student' AND archived_at IS NULL;

-- -----------------------------------------------------------------------------
-- 13. Suppression sûre des lignes de démonstration UNIQUEMENT.
--     Ceci est un exemple de nettoyage : l'application préfère l'archivage
--     (archived_at) et n'exécute jamais de DELETE sur des données réelles.
--     On supprime les enfants avant les parents pour respecter les FK.
-- -----------------------------------------------------------------------------
DELETE FROM submissions WHERE id LIKE 'demo-%';
DELETE FROM participations WHERE id LIKE 'demo-%';
DELETE FROM questions WHERE id LIKE 'demo-%';
DELETE FROM exercises WHERE id LIKE 'demo-%';
DELETE FROM modules WHERE id LIKE 'demo-%';
DELETE FROM sessions WHERE id LIKE 'demo-%';
DELETE FROM users WHERE id LIKE 'demo-%';
DELETE FROM classes WHERE id LIKE 'demo-%';
DELETE FROM provider_settings WHERE id = 'grading' AND model = 'fake-model';
