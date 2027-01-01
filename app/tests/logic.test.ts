import { expect, test } from "vitest";
import { nextMode } from "../src/logic";

test("a shortcut opens, the same one closes, the other one switches", () => {
  expect(nextMode("closed", "voice")).toBe("voice");
  expect(nextMode("voice", "voice")).toBe("closed");
  expect(nextMode("voice", "type")).toBe("type");
  expect(nextMode("type", "voice")).toBe("voice");
});
