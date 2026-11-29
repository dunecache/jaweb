import { resolve } from "node:path";

import { eq } from "drizzle-orm";
import { migrate } from "drizzle-orm/libsql/migrator";
import { beforeAll, describe, expect, it } from "vitest";

import { db } from "../apps/api/src/db/client";
import {
  classes,
  exercises,
  modules,
  participations,
  questions,
  submissions,
  users,
} from "../apps/api/src/db/schema";
import { newId } from "../apps/api/src/lib/ids";
import { nowIso } from "../apps/api/src/lib/time";
import {
  applyPoints,
  gradeObjective,
  pointsFor,
  verdictFor,
} from "../apps/api/src/services/scoring";

const migrationsFolder = resolve(process.cwd(), "apps/api/src/db/migrations");
const classId = newId();
const moduleId = newId();
const teacherId = newId();
const studentId = newId();
const exerciseId = newId();
const questionId = newId();
const submissionId = newId();

beforeAll(async () => {
  await migrate(db, { migrationsFolder });
  await db.insert(classes).values({ id: classId, name: "2AS-1", position: 1, createdAt: nowIso() });
  await db
    .insert(modules)
    .values({ id: moduleId, title: "Module", position: 1, createdAt: nowIso() });
  await db.insert(users).values([
    {
      id: teacherId,
      username: "teacher",
      displayName: "Teacher",
      role: "teacher",
      passwordHash: "hash",
      createdAt: nowIso(),
    },
    {
      id: studentId,
      username: "student",
      displayName: "Student",
      role: "student",
      passwordHash: "hash",
      classId,
      createdAt: nowIso(),
    },
  ]);
  // Old weights on purpose: they must no longer change the award.
  await db.insert(exercises).values({
    id: exerciseId,
    moduleId,
    classId,
    title: "Exercise",
    type: "exercise",
    status: "draft",
    verdictVisibility: "immediate",
    speedWindowSeconds: 120,
    weightCorrect: 0.75,
    weightSpeed: 0.25,
    createdBy: teacherId,
    createdAt: nowIso(),
    updatedAt: nowIso(),
  });
  await db.insert(questions).values({
    id: questionId,
    exerciseId,
    position: 1,
    prompt: "2+2?",
    kind: "single_choice",
    options: [
      { id: "a", text: "3" },
      { id: "b", text: "4" },
    ],
    correctOptionIds: ["b"],
    modelAnswer: null,
    keyPoints: null,
    aliases: null,
    points: 10,
    partialCredit: false,
    createdAt: nowIso(),
  });
  await db.insert(participations).values({
    id: newId(),
    exerciseId,
    studentId,
    startedAt: new Date(Date.now() - 600_000).toISOString(),
    lastSeenAt: nowIso(),
  });
  await db.insert(submissions).values({
    id: submissionId,
    exerciseId,
    questionId,
    studentId,
    answer: { kind: "single_choice", optionId: "b" },
    submittedAt: nowIso(),
    status: "graded",
    score: 1,
    verdict: "correct",
    feedback: null,
    gradedBy: "auto",
    gradedAt: nowIso(),
    points: null,
    flagged: false,
    archivedAt: null,
  });
});

describe("points", () => {
  it("awards exactly the question points for a given score", () => {
    expect(pointsFor(10, 1)).toBe(10);
    expect(pointsFor(10, 0.5)).toBe(5);
    expect(pointsFor(10, 0)).toBe(0);
  });

  it("ignores elapsed time and legacy speed weights when applying points", async () => {
    await applyPoints(submissionId);
    const row = await db
      .select({ points: submissions.points })
      .from(submissions)
      .where(eq(submissions.id, submissionId))
      .get();
    expect(row?.points).toBe(10);
  });
});

// Locked policy (AGENTS §9.2, human decision 2026-11-29): correct selections
// earn proportional credit; wrong selections carry no penalty.
describe("multi-select partial credit", () => {
  type QuestionDto = Parameters<typeof gradeObjective>[0];
  type Answer = Parameters<typeof gradeObjective>[1];

  const question = (partialCredit: boolean): QuestionDto => ({
    id: questionId,
    exerciseId,
    position: 1,
    prompt: "Which numbers are prime?",
    kind: "multi_select",
    options: [
      { id: "2", text: "2" },
      { id: "3", text: "3" },
      { id: "4", text: "4" },
      { id: "5", text: "5" },
    ],
    correctOptionIds: ["2", "3", "5"],
    modelAnswer: null,
    keyPoints: null,
    aliases: null,
    points: 20,
    partialCredit,
    createdAt: nowIso(),
  });
  const answer = (...optionIds: string[]): Answer => ({ kind: "multi_select", optionIds });

  it("is all-or-nothing without partial credit", () => {
    expect(gradeObjective(question(false), answer("2", "3", "5"))).toBe(1);
    expect(gradeObjective(question(false), answer("2", "3", "4"))).toBe(0);
  });

  it("awards credit proportional to correct selections", () => {
    expect(gradeObjective(question(true), answer("2"))).toBeCloseTo(1 / 3);
    expect(gradeObjective(question(true), answer("2", "3"))).toBeCloseTo(2 / 3);
    expect(pointsFor(20, gradeObjective(question(true), answer("2", "3")) ?? 0)).toBe(13);
  });

  it("does not penalize wrong selections", () => {
    // 2 hits + 1 miss: the miss does not reduce the 2/3 award.
    expect(gradeObjective(question(true), answer("2", "3", "4"))).toBeCloseTo(2 / 3);
    expect(gradeObjective(question(true), answer("4"))).toBe(0);
    expect(gradeObjective(question(true), answer())).toBe(0);
  });

  it("scores full points when every correct option is selected, even with extras", () => {
    const score = gradeObjective(question(true), answer("2", "3", "5", "4"));
    expect(score).toBe(1);
    expect(verdictFor(score ?? 0)).toBe("correct");
    expect(pointsFor(20, score ?? 0)).toBe(20);
  });

  it("returns 0 when the question has no correct options, null for a mismatched answer", () => {
    const emptyKey = { ...question(true), correctOptionIds: [] };
    expect(gradeObjective(emptyKey, answer("2"))).toBe(0);
    expect(gradeObjective(question(true), { kind: "single_choice", optionId: "2" })).toBeNull();
  });
});
