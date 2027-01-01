// Shapes shared by the three TypeScript parts. See the message table in docs/DESIGN.md.
interface Choice { label: string; value: string }

type FromEngine =
  | { type: "ready"; shortcuts: { listen: string; type: string } }
  | { type: "status"; id: number; state: string }
  | { type: "heard"; id: number; text: string }
  | { type: "result"; id: number; ok: boolean; message: string; items?: string[] }
  | { type: "ask"; id: number; message: string; details: string[]; choices: Choice[] }
  | { type: "error"; message: string };

type ToNotch = FromEngine | { type: "open"; mode: "voice" | "type" } | { type: "close" };

interface Window {
  ouvir: {
    onMessage(listener: (message: ToNotch) => void): void;
    submit(text: string): void;
    choose(value: string): void;
    close(): void;
    closed(): void;
    resize(width: number, height: number): void;
  };
}
