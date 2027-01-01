export type Mode = "closed" | "voice" | "type";

export function nextMode(current: Mode, pressed: "voice" | "type"): Mode {
  return current === pressed ? "closed" : pressed;
}
