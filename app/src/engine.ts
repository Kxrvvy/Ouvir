// Runs the Python half and passes messages both ways.
import { spawn, type ChildProcessWithoutNullStreams } from "node:child_process";
import path from "node:path";
import { createInterface } from "node:readline";

const ROOT = path.join(__dirname, "..", "..");
const PYTHON = path.join(ROOT, ".venv", "Scripts", "python.exe");
const SCRIPT = path.join(ROOT, "engine", "main.py");

export function startEngine(onMessage: (message: FromEngine) => void) {
  let child: ChildProcessWithoutNullStreams;
  let restarted = false;
  let quitting = false;

  const run = () => {
    child = spawn(PYTHON, ["-u", SCRIPT], { cwd: ROOT, windowsHide: true });
    createInterface({ input: child.stdout }).on("line", (line) => {
      try {
        onMessage(JSON.parse(line));
      } catch {
        console.error("Not a message from Python:", line);
      }
    });
    child.stderr.on("data", (data) => console.error(String(data)));
    // A write to a Python that has just stopped must not crash the app.
    child.stdin.on("error", (error) => console.error(error.message));
    child.on("error", (error) => console.error(error.message));
    child.on("close", () => {
      if (quitting) return;
      const again = !restarted;
      restarted = true;
      onMessage({
        type: "error",
        message: again
          ? "The Python half stopped. Starting it again."
          : "The Python half stopped again. Quit Ouvir from the tray and check the log.",
      });
      if (again) run();
    });
  };
  run();

  return {
    send: (message: object) => child.stdin.write(JSON.stringify(message) + "\n"),
    // Closing its input lets Python finish by itself.
    stop: () => {
      quitting = true;
      child.stdin.end();
    },
  };
}
