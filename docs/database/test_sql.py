#!/usr/bin/env python3
"""Validateur autonome des fichiers SQL de documentation de Jaweb.

Usage (depuis la racine du dépôt ou depuis docs/database) :
    python3 docs/database/test_sql.py

Uniquement la bibliothèque standard : sqlite3, pathlib, tempfile, re, sys.
Crée une base temporaire vierge, exécute database.sql puis queries.sql,
vérifie les résultats des requêtes clés, puis teste les contraintes
(clés étrangères, unicité, CHECK) sur une seconde base en mémoire.
"""

from __future__ import annotations

import re
import sqlite3
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATABASE_SQL = HERE / "database.sql"
QUERIES_SQL = HERE / "queries.sql"

TAG_RE = re.compile(r"--\s*@check:\s*([A-Za-z0-9_]+)")

EXPECTED_TABLES = {
    "classes",
    "users",
    "sessions",
    "modules",
    "exercises",
    "questions",
    "participations",
    "submissions",
    "provider_settings",
}

EXPECTED_INDEXES = {
    "classes_position_idx",
    "users_username_idx",
    "sessions_token_hash_idx",
    "sessions_user_id_idx",
    "modules_position_idx",
    "exercises_module_idx",
    "exercises_class_status_idx",
    "questions_exercise_idx",
    "participations_exercise_student_idx",
    "submissions_question_student_idx",
    "submissions_exercise_idx",
}

FAILURES: list[str] = []
CHECKS = 0


def check(name: str, ok: bool, detail: object = "") -> None:
    global CHECKS
    CHECKS += 1
    if ok:
        print(f"[PASS] {name}")
    else:
        FAILURES.append(name)
        print(f"[FAIL] {name} — {detail}")


def split_statements(script: str) -> list[str]:
    """Découpe un script SQL en instructions exécutables par cursor.execute().

    Les commentaires précèdent l'instruction qu'ils documentent : ils sont
    conservés dans la chaîne (ce qui permet de lire les marqueurs @check).
    sqlite3.complete_statement gère les chaînes, les guillemets doublés et les
    instructions multi-lignes ; il n'y a donc pas de split naïf sur ';'.
    """
    statements: list[str] = []
    buffer: list[str] = []
    for raw_line in script.splitlines():
        buffer.append(raw_line)
        candidate = "\n".join(buffer)
        if sqlite3.complete_statement(candidate):
            statements.append(candidate.strip())
            buffer = []

    tail = "\n".join(buffer).strip()
    if tail and any(
        line.strip() and not line.strip().startswith("--") for line in tail.splitlines()
    ):
        statements.append(tail)

    return [
        statement
        for statement in statements
        if any(
            line.strip() and not line.strip().startswith("--")
            for line in statement.splitlines()
        )
    ]


def run_capturing(conn: sqlite3.Connection, script: str) -> dict[str, list[tuple]]:
    """Exécute chaque instruction à son tour et capture les SELECT marqués."""
    captured: dict[str, list[tuple]] = {}
    for statement in split_statements(script):
        tag_match = TAG_RE.search(statement)
        cursor = conn.execute(statement)
        if cursor.description is not None:
            rows = cursor.fetchall()
            if tag_match:
                captured[tag_match.group(1)] = rows
    return captured


def rejects(conn: sqlite3.Connection, sql: str) -> bool:
    """True si l'instruction est refusée par une contrainte SQLite."""
    try:
        conn.execute(sql)
    except sqlite3.IntegrityError:
        return True
    return False


def verify_integrity(database_sql: str) -> None:
    """Vérifie FK, unicité et CHECK sur une base en mémoire indépendante."""
    conn = sqlite3.connect(":memory:")
    conn.executescript(database_sql)

    check(
        "PRAGMA foreign_keys activé",
        conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1,
    )
    check(
        "FK : session sans utilisateur rejetée",
        rejects(
            conn,
            "INSERT INTO sessions (id, user_id, token_hash, expires_at, created_at, last_used_at) "
            "VALUES ('t-sess-orphelin', 'utilisateur-inexistant', 'h', "
            "'2026-12-01T00:00:00.000Z', '2026-11-29T00:00:00.000Z', '2026-11-29T00:00:00.000Z')",
        ),
    )
    check(
        "CHECK : rôle invalide rejeté",
        rejects(
            conn,
            "INSERT INTO users (id, username, display_name, role, password_hash, created_at) "
            "VALUES ('t-u-invalide', 'invalide', 'Invalide', 'admin', 'x', "
            "'2026-11-29T00:00:00.000Z')",
        ),
    )

    # Parents minimaux pour tester les contraintes des tables enfants.
    conn.execute(
        "INSERT INTO classes (id, name, created_at) VALUES "
        "('t-cls', 'Classe test', '2026-11-29T00:00:00.000Z')"
    )
    conn.execute(
        "INSERT INTO users (id, username, display_name, role, password_hash, class_id, created_at) "
        "VALUES ('t-u', 'test.utilisateur', 'Test', 'student', 'x', 't-cls', "
        "'2026-11-29T00:00:00.000Z')"
    )
    conn.execute(
        "INSERT INTO modules (id, title, created_at) VALUES "
        "('t-mod', 'Module test', '2026-11-29T00:00:00.000Z')"
    )
    conn.execute(
        "INSERT INTO exercises (id, module_id, class_id, title, type, verdict_visibility, "
        "created_by, created_at, updated_at) VALUES "
        "('t-ex', 't-mod', 't-cls', 'Exercice test', 'exercise', 'immediate', 't-u', "
        "'2026-11-29T00:00:00.000Z', '2026-11-29T00:00:00.000Z')"
    )
    conn.execute(
        "INSERT INTO questions (id, exercise_id, position, prompt, kind, created_at) VALUES "
        "('t-q', 't-ex', 1, 'Question test', 'single_choice', '2026-11-29T00:00:00.000Z')"
    )
    conn.execute(
        "INSERT INTO questions (id, exercise_id, position, prompt, kind, created_at) VALUES "
        "('t-q2', 't-ex', 2, 'Autre question', 'single_choice', '2026-11-29T00:00:00.000Z')"
    )

    check(
        "CHECK : score hors de [0, 1] rejeté",
        rejects(
            conn,
            "INSERT INTO submissions (id, exercise_id, question_id, student_id, submitted_at, "
            "status, score) VALUES ('t-sub-mauvais', 't-ex', 't-q', 't-u', "
            "'2026-11-29T00:00:00.000Z', 'graded', 2)",
        ),
    )
    conn.execute(
        "INSERT INTO submissions (id, exercise_id, question_id, student_id, submitted_at, "
        "status, score) VALUES ('t-sub-bon', 't-ex', 't-q2', 't-u', "
        "'2026-11-29T00:00:00.000Z', 'graded', 0.5)"
    )
    check(
        "CHECK : score 0.5 accepté",
        conn.execute("SELECT score FROM submissions WHERE id = 't-sub-bon'").fetchone()[0] == 0.5,
    )
    check(
        "UNIQUE : username en doublon rejeté",
        rejects(
            conn,
            "INSERT INTO users (id, username, display_name, role, password_hash, created_at) "
            "VALUES ('t-u-doublon', 'test.utilisateur', 'Doublon', 'student', 'x', "
            "'2026-11-29T00:00:00.000Z')",
        ),
    )
    check(
        "CHECK : provider_settings singleton imposé",
        rejects(
            conn,
            "INSERT INTO provider_settings (id, provider, model, updated_at) VALUES "
            "('autre', 'fake', 'fake-model', '2026-11-29T00:00:00.000Z')",
        ),
    )
    conn.close()


def main() -> int:
    for path in (DATABASE_SQL, QUERIES_SQL):
        if not path.is_file():
            print(f"[FAIL] fichier introuvable : {path}")
            return 1

    database_sql = DATABASE_SQL.read_text(encoding="utf-8")
    queries_sql = QUERIES_SQL.read_text(encoding="utf-8")

    try:
        with tempfile.TemporaryDirectory(prefix="jaweb-sql-") as tmp:
            conn = sqlite3.connect(str(Path(tmp) / "jaweb_test.db"))
            # executescript : le schéma doit être exécutable sur une base vierge.
            conn.executescript(database_sql)

            tables = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'table' "
                    "AND name NOT LIKE 'sqlite_%'"
                )
            }
            check("schéma : 9 tables exactes", tables == EXPECTED_TABLES, sorted(tables))

            indexes = {
                row[0]
                for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE type = 'index' "
                    "AND name NOT LIKE 'sqlite_%'"
                )
            }
            check("schéma : 11 index nommés", indexes == EXPECTED_INDEXES, sorted(indexes))
            check(
                "schéma : clé étrangère activée",
                conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1,
            )

            captured = run_capturing(conn, queries_sql)
            check("requêtes : marqueurs @check exécutés", len(captured) >= 11, sorted(captured))

            def rows(name: str) -> list[tuple]:
                return captured.get(name, [])

            def col(name: str, index: int) -> list:
                return [row[index] for row in rows(name)]

            check(
                "élèves actifs : 6 (archivé exclu)",
                col("active_students", 1)
                == [
                    "eleve.demo01",
                    "eleve.demo02",
                    "eleve.demo03",
                    "eleve.demo04",
                    "eleve.demo05",
                    "eleve.demo07",
                ],
                col("active_students", 1),
            )
            check(
                "classes et élèves : 6 lignes",
                len(rows("classes_students")) == 6,
                rows("classes_students"),
            )
            check(
                "modules/exercices : 4 lignes",
                len(rows("modules_exercises")) == 4,
                rows("modules_exercises"),
            )
            check(
                "questions de l'exercice en direct : 3",
                len(rows("questions_live")) == 3,
                rows("questions_live"),
            )
            check(
                "soumissions visibles du direct : 8 (archivée exclue)",
                len(rows("submissions_live")) == 8,
                rows("submissions_live"),
            )
            check(
                "élèves par classe : A=4, B=2",
                rows("students_per_class") == [("Classe Démo A", 4), ("Classe Démo B", 2)],
                rows("students_per_class"),
            )
            check(
                "statistiques du direct : 4 élèves, 3 questions, 8 reçus, 4 manquants",
                rows("exercise_stats")
                == [("Exercice en direct Démo", 4, 3, 8, 7, 0, 1, 4)],
                rows("exercise_stats"),
            )
            averages = {row[0]: (row[1], row[2]) for row in rows("average_scores")}
            check(
                "scores moyens : direct 0.7143 sur 7 notes",
                averages.get("Exercice en direct Démo") == (0.7143, 7),
                averages,
            )
            check(
                "sans soumission au direct : eleve.demo07",
                col("non_submitters", 0) == ["eleve.demo07"],
                rows("non_submitters"),
            )
            check(
                "classement A : 30, 25, 10, 0",
                col("leaderboard_a", 0)
                == ["eleve.demo01", "eleve.demo02", "eleve.demo03", "eleve.demo07"]
                and col("leaderboard_a", 2) == [30, 25, 10, 0],
                rows("leaderboard_a"),
            )
            check(
                "classement B : départage par soumission la plus ancienne",
                col("leaderboard_b", 0) == ["eleve.demo05", "eleve.demo04"],
                rows("leaderboard_b"),
            )

            # Après les requêtes de mise à jour / archivage / nettoyage.
            check(
                "mise à jour : nom d'affichage modifié",
                rows("renamed_student")
                == [("demo-u-s7", "Élève Démo 07 (renommé)")],
                rows("renamed_student"),
            )
            check(
                "archivage : l'élève demo-u-s3 est exclu des actifs",
                rows("after_archive_active_count") == [(5,)],
                rows("after_archive_active_count"),
            )
            for table in (
                "submissions",
                "participations",
                "questions",
                "exercises",
                "modules",
                "sessions",
                "users",
                "classes",
            ):
                check(
                    f"nettoyage : plus de ligne démo dans {table}",
                    conn.execute(
                        f"SELECT COUNT(*) FROM {table} WHERE id LIKE 'demo-%'"
                    ).fetchone()[0]
                    == 0,
                )
            check(
                "nettoyage : configuration factice supprimée",
                conn.execute("SELECT COUNT(*) FROM provider_settings").fetchone()[0] == 0,
            )
            conn.close()
    except (sqlite3.Error, OSError) as exc:
        check("exécution des scripts SQL", False, exc)

    verify_integrity(database_sql)

    print("-" * 60)
    if FAILURES:
        print(f"Résultat : FAIL — {len(FAILURES)}/{CHECKS} vérifications ont échoué.")
        for name in FAILURES:
            print(f"  - {name}")
        return 1
    print(f"Résultat : PASS — {CHECKS}/{CHECKS} vérifications réussies.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
