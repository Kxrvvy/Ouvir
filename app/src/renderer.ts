// Draws the notch. No imports here: the page loads this file as a plain script.
const panel = document.querySelector<HTMLElement>("#notch")!;
const input = document.querySelector<HTMLInputElement>("#input")!;
const statusLine = document.querySelector<HTMLElement>("#status")!;
const body = document.querySelector<HTMLElement>("#body")!;
let closeTimer: number | undefined;
let lastText = "";

const milliseconds = (name: string) =>
  parseFloat(getComputedStyle(panel).getPropertyValue(name));

function line(text: string, className = "") {
  const element = document.createElement("div");
  element.textContent = text; // never innerHTML: this text comes from outside
  element.className = className;
  return element;
}

function say(text: string, failed = false) {
  input.hidden = true;
  statusLine.hidden = false;
  statusLine.textContent = text;
  statusLine.classList.toggle("failed", failed);
  body.replaceChildren();
}

// A request that failed stays in the box, so it can be corrected and sent again.
function offerCorrection(reason: string) {
  statusLine.hidden = true;
  input.hidden = false;
  input.value = lastText;
  input.focus();
  input.select();
  body.replaceChildren(line(reason, "failed"));
}

function choiceButton({ label, value }: Choice) {
  const button = document.createElement("button");
  button.textContent = label;
  button.addEventListener("click", () => window.ouvir.choose(value));
  return button;
}

window.ouvir.onMessage((message) => {
  clearTimeout(closeTimer);
  switch (message.type) {
    case "open":
      lastText = "";
      say(message.mode === "voice" ? "Starting..." : "");
      if (message.mode === "type") {
        statusLine.hidden = true;
        input.hidden = false;
        input.value = "";
        input.focus();
      }
      panel.classList.add("open");
      break;
    case "close":
      panel.classList.remove("open");
      closeTimer = window.setTimeout(() => window.ouvir.closed(), milliseconds("--slide"));
      break;
    case "result":
      if (!message.ok && lastText) return offerCorrection(message.message);
      say(message.message, !message.ok);
      body.append(...(message.items ?? []).map((item) => line(item)));
      if (message.items) body.focus(); // arrow keys then scroll the list
      if (message.ok && !message.items) {
        closeTimer = window.setTimeout(() => window.ouvir.close(), milliseconds("--linger"));
      }
      break;
    case "ask":
      say(message.message);
      body.append(...message.details.map((detail) => line(detail, "detail")),
        ...message.choices.map(choiceButton));
      body.querySelector("button")?.focus();
      break;
    case "error":
      say(message.message, true);
      break;
    case "status":
      say(`${message.state[0].toUpperCase()}${message.state.slice(1)}...`);
      break;
    case "heard":
      say(message.text);
      break;
  }
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") return window.ouvir.close();
  if (event.key === "Enter" && event.target === input && input.value.trim()) {
    lastText = input.value.trim();
    return window.ouvir.submit(lastText);
  }
  const step = event.key === "ArrowDown" ? 1 : event.key === "ArrowUp" ? -1 : 0;
  const buttons = [...body.querySelectorAll("button")];
  if (step && buttons.length) {
    event.preventDefault();
    const at = buttons.indexOf(document.activeElement as HTMLButtonElement);
    buttons[(at + step + buttons.length) % buttons.length].focus();
  }
});

new ResizeObserver(() => window.ouvir.resize(panel.offsetWidth, panel.offsetHeight)).observe(panel);
