const form = document.querySelector("#chat-form");
const videoInput = document.querySelector("#video-url");
const questionInput = document.querySelector("#question");
const messages = document.querySelector("#messages");
const emptyState = document.querySelector("#empty-state");
const sendButton = document.querySelector("#send-button");
const status = document.querySelector("#service-status");
const statusText = document.querySelector("#status-text");

function setServiceStatus(isOnline, message) {
  status.classList.toggle("is-offline", !isOnline);
  statusText.textContent = message;
}

function scrollMessagesToBottom() {
  messages.scrollTop = messages.scrollHeight;
}

function addMessage(role, content, options = {}) {
  const message = document.createElement("article");
  message.className = `message ${role}${options.pending ? " pending" : ""}`;

  const avatar = document.createElement("div");
  avatar.className = "message-avatar";
  avatar.setAttribute("aria-hidden", "true");
  avatar.textContent = role === "user" ? "Y" : "V";

  const body = document.createElement("div");
  body.className = "message-body";

  const label = document.createElement("div");
  label.className = "message-label";
  label.textContent = role === "user" ? "You" : "VideoMind";

  const text = document.createElement("div");
  text.className = "message-content";
  text.textContent = content;

  if (options.pending) {
    const dots = document.createElement("span");
    dots.className = "typing-dots";
    dots.setAttribute("aria-label", "Thinking");
    for (let index = 0; index < 3; index += 1) {
      dots.append(document.createElement("span"));
    }
    text.append(dots);
  }

  body.append(label, text);
  message.append(avatar, body);
  messages.append(message);
  scrollMessagesToBottom();
  return message;
}

function responseErrorMessage(payload, fallback) {
  const detail = payload?.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).filter(Boolean).join(" ");
  }
  return fallback;
}

async function checkService() {
  try {
    const response = await fetch("/health");
    if (!response.ok) {
      throw new Error("The API is not responding.");
    }
    setServiceStatus(true, "Assistant ready");
  } catch {
    setServiceStatus(false, "Assistant unavailable");
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const videoUrl = videoInput.value.trim();
  const question = questionInput.value.trim();
  if (!videoUrl) {
    videoInput.focus();
    return;
  }
  if (!question || sendButton.disabled) {
    questionInput.focus();
    return;
  }

  emptyState.hidden = true;
  addMessage("user", question);
  questionInput.value = "";
  sendButton.disabled = true;
  sendButton.querySelector("span").textContent = "Thinking";
  const pendingMessage = addMessage("assistant", "Reading the transcript", {
    pending: true,
  });

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ video_url: videoUrl, question }),
    });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      throw new Error(
        responseErrorMessage(payload, "The assistant could not answer. Try again."),
      );
    }

    pendingMessage.remove();
    addMessage("assistant", payload.answer || "No answer was returned.");
    setServiceStatus(true, `Video ${payload.video_id}`);
  } catch (error) {
    pendingMessage.remove();
    addMessage(
      "assistant error",
      error instanceof Error ? error.message : "Something went wrong. Please try again.",
    );
  } finally {
    sendButton.disabled = false;
    sendButton.querySelector("span").textContent = "Ask question";
    questionInput.focus();
  }
});

document.querySelectorAll("[data-question]").forEach((button) => {
  button.addEventListener("click", () => {
    questionInput.value = button.dataset.question;
    questionInput.focus();
  });
});

document.querySelector("#clear-chat").addEventListener("click", () => {
  messages.querySelectorAll(".message").forEach((message) => message.remove());
  emptyState.hidden = false;
  setServiceStatus(true, "Assistant ready");
});

document.querySelector("#new-chat").addEventListener("click", () => {
  form.reset();
  videoInput.value = "";
  document.querySelector("#clear-chat").click();
  videoInput.focus();
});

questionInput.addEventListener("keydown", (event) => {
  if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
    form.requestSubmit();
  }
});

checkService();
