import { describe, expect, it } from "vitest";

import { resolveMentions } from "@/components/partners/group/mentions";

describe("Vietnamese @everyone", () => {
  it.each([
    "@mọi người ơi",
    "@Tất cả giúp mình",
    "@mọi người".normalize("NFD"),
  ])("addresses the whole group: %s", (text) => {
    const result = resolveMentions(text, []);
    expect(result.everyone).toBe(true);
    expect(result.unknown).toEqual([]);
  });

  it("does not swallow a longer word", () => {
    expect(resolveMentions("@tất cảm", []).everyone).toBe(false);
  });
});
