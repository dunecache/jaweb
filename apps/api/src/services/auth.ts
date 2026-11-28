import { type AuthUser, authUserSchema, type LoginRequest } from "@jaweb/shared";
import { and, eq, gt } from "drizzle-orm";

import { db } from "../db/client";
import { sessions, users } from "../db/schema";
import { env } from "../env";
import type { AppContext } from "../lib/app-types";
import { RateLimitedError, UnauthenticatedError } from "../lib/errors";
import { newId } from "../lib/ids";
import { hashPassword, verifyPassword } from "../lib/password";
import { loginLimiter } from "../lib/rate-limit";
import {
  hashToken,
  newSessionToken,
  SESSION_TTL_MS,
  setSessionCookie,
  shouldRenew,
} from "../lib/session";
import { nowIso } from "../lib/time";

function clientIp(c: AppContext): string {
  const forwarded = c.req.header("x-forwarded-for")?.split(",")[0]?.trim();
  return forwarded ?? c.req.header("x-real-ip") ?? "unknown";
}

function matchesEnvTeacher(username: string, password: string): boolean {
  const expectedUsername = env.TEACHER_INITIAL_USERNAME?.trim().toLowerCase();
  const expectedPassword = env.TEACHER_INITIAL_PASSWORD;
  return (
    expectedUsername !== undefined &&
    expectedPassword !== undefined &&
    username === expectedUsername &&
    password === expectedPassword
  );
}

export async function login(c: AppContext, input: LoginRequest): Promise<AuthUser> {
  const username = input.username.trim().toLowerCase();
  if (!loginLimiter.takeIpSlot(clientIp(c))) {
    throw new RateLimitedError("Too many sign-in attempts from this address. Try again shortly.");
  }
  const lockedFor = loginLimiter.lockRemainingMs(username);
  if (lockedFor > 0) {
    const minutes = Math.ceil(lockedFor / 60_000);
    throw new RateLimitedError(
      `Too many failed sign-in attempts. Try again in ${minutes} minute${minutes === 1 ? "" : "s"}.`,
    );
  }

  const envTeacher = matchesEnvTeacher(username, input.password);
  let user = await db
    .select({
      id: users.id,
      username: users.username,
      displayName: users.displayName,
      role: users.role,
      passwordHash: users.passwordHash,
      archivedAt: users.archivedAt,
    })
    .from(users)
    .where(eq(users.username, username))
    .get();

  if (envTeacher && !user) {
    const id = newId();
    await db.insert(users).values({
      id,
      username,
      displayName: "Teacher",
      role: "teacher",
      passwordHash: await hashPassword(input.password),
      createdAt: nowIso(),
    });
    user = {
      id,
      username,
      displayName: "Teacher",
      role: "teacher",
      passwordHash: "",
      archivedAt: null,
    };
  } else if (envTeacher && user && user.role !== "teacher") {
    await db.update(users).set({ role: "teacher" }).where(eq(users.id, user.id));
    user = { ...user, role: "teacher" };
  }

  const passwordMatches =
    envTeacher || (user ? await verifyPassword(user.passwordHash, input.password) : false);
  if (!user || !passwordMatches) {
    loginLimiter.recordFailure(username);
    throw new UnauthenticatedError(
      "Incorrect username or password. Check both, or ask your teacher if your account is active.",
    );
  }
  if (user.archivedAt) {
    loginLimiter.recordFailure(username);
    throw new UnauthenticatedError("This account is inactive. Ask your teacher to reactivate it.");
  }

  loginLimiter.reset(username);
  const token = newSessionToken();
  const now = new Date();
  await db.insert(sessions).values({
    id: newId(),
    userId: user.id,
    tokenHash: hashToken(token),
    expiresAt: new Date(now.getTime() + SESSION_TTL_MS).toISOString(),
    createdAt: now.toISOString(),
    lastUsedAt: now.toISOString(),
  });
  setSessionCookie(c, token);

  return authUserSchema.parse({
    id: user.id,
    username: user.username,
    displayName: user.displayName,
    role: user.role,
  });
}

export async function logout(token: string): Promise<void> {
  await db.delete(sessions).where(eq(sessions.tokenHash, hashToken(token)));
}

export async function authenticate(
  token: string,
): Promise<{ user: AuthUser; sessionId: string } | null> {
  const row = await db
    .select({
      sessionId: sessions.id,
      sessionExpiresAt: sessions.expiresAt,
      lastUsedAt: sessions.lastUsedAt,
      id: users.id,
      username: users.username,
      displayName: users.displayName,
      role: users.role,
      archivedAt: users.archivedAt,
    })
    .from(sessions)
    .innerJoin(users, eq(sessions.userId, users.id))
    .where(and(eq(sessions.tokenHash, hashToken(token)), gt(sessions.expiresAt, nowIso())))
    .get();

  if (!row || row.archivedAt) return null;

  if (shouldRenew(row.lastUsedAt, Date.now())) {
    const now = new Date();
    await db
      .update(sessions)
      .set({
        lastUsedAt: now.toISOString(),
        expiresAt: new Date(now.getTime() + SESSION_TTL_MS).toISOString(),
      })
      .where(eq(sessions.id, row.sessionId));
  }

  return {
    user: authUserSchema.parse({
      id: row.id,
      username: row.username,
      displayName: row.displayName,
      role: row.role,
    }),
    sessionId: row.sessionId,
  };
}
