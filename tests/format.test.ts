import { describe, expect, it } from "vitest";

import { formatDateTime } from "../apps/web/src/lib/format";

describe("formatDateTime", () => {
  it("renders an ISO timestamp as a readable local date and time", () => {
    const formatted = formatDateTime("2026-11-28T13:45:00.000Z");
    expect(formatted).toContain("2026");
    expect(formatted).not.toContain("T");
    expect(formatted).not.toContain("Z");
  });

  it("leaves an unparseable value untouched", () => {
    expect(formatDateTime("not-a-date")).toBe("not-a-date");
  });
});
