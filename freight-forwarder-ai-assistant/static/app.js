const documentList = document.querySelector("#documentList");
const docCount = document.querySelector("#docCount");
const sourceCount = document.querySelector("#sourceCount");
const libraryEmpty = document.querySelector("#libraryEmpty");
const conversation = document.querySelector("#conversation");
const welcomeState = document.querySelector("#welcomeState");
const questionForm = document.querySelector("#questionForm");
const questionInput = document.querySelector("#questionInput");
const fileInput = document.querySelector("#fileInput");
const uploadZone = document.querySelector("#uploadZone");
const toast = document.querySelector("#toast");
const sendButton = questionForm.querySelector("button[type='submit']");
const modeIndicator = document.querySelector("#modeIndicator");
let toastTimer;

document.querySelector("#todayLabel").textContent = new Intl.DateTimeFormat("en", {
  weekday: "short", day: "2-digit", month: "short", year: "numeric",
}).format(new Date()).toUpperCase();

async function requestJson(path, options = {}) {
  const response = await fetch(path, options);
  const payload = await response.json();
  if (!response.ok) throw new Error(payload.error || "The request could not be completed.");
  return payload;
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("is-visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("is-visible"), 3300);
}

function renderDocuments(documents) {
  documentList.replaceChildren();
  docCount.textContent = String(documents.length);
  sourceCount.textContent = `${documents.length} FILE${documents.length === 1 ? "" : "S"}`;
  libraryEmpty.hidden = documents.length > 0;

  for (const fileRecord of documents) {
    const row = document.createElement("li");
    row.className = "document-row";
    const fileType = document.createElement("span");
    fileType.className = "file-type";
    fileType.textContent = fileRecord.name.split(".").pop().slice(0, 4).toUpperCase();
    const name = document.createElement("span");
    name.className = "document-name";
    name.title = `${fileRecord.name} · ${fileRecord.chunk_count} sections`;
    name.textContent = fileRecord.name;
    const remove = document.createElement("button");
    remove.className = "remove-document";
    remove.type = "button";
    remove.setAttribute("aria-label", `Remove ${fileRecord.name}`);
    remove.title = "Remove document";
    remove.textContent = "×";
    remove.addEventListener("click", () => removeDocument(fileRecord.id));
    row.append(fileType, name, remove);
    documentList.append(row);
  }
}

async function refreshDocuments() {
  const result = await requestJson("/api/documents");
  renderDocuments(result.documents);
}

async function removeDocument(id) {
  try {
    const result = await requestJson(`/api/documents/${id}`, { method: "DELETE" });
    renderDocuments(result.documents);
    showToast("Document removed from this workspace.");
  } catch (error) {
    showToast(error.message);
  }
}

async function uploadFiles(files) {
  if (!files.length) return;
  for (const file of files) {
    const body = new FormData();
    body.append("file", file);
    try {
      const result = await requestJson("/api/documents", { method: "POST", body });
      showToast(`${result.document.name} added to the knowledge base.`);
    } catch (error) {
      showToast(`${file.name}: ${error.message}`);
    }
  }
  fileInput.value = "";
  await refreshDocuments();
}

function addMessage(role, text, sources = []) {
  const message = document.createElement("article");
  message.className = `message message-${role}`;
  if (role === "user") {
    const content = document.createElement("div");
    content.className = "message-user";
    content.textContent = text;
    message.append(content);
  } else {
    const label = document.createElement("div");
    label.className = "answer-label";
    label.textContent = "PORTLINE ASSISTANT";
    const answer = document.createElement("div");
    answer.className = "answer-text";
    answer.textContent = text;
    message.append(label, answer);
    if (sources.length) {
      const sourceList = document.createElement("div");
      sourceList.className = "source-list";
      const heading = document.createElement("div");
      heading.className = "source-heading";
      heading.textContent = "MATCHING DOCUMENT EXCERPTS";
      sourceList.append(heading);
      for (const source of sources) {
        const item = document.createElement("div");
        item.className = "source-item";
        const meta = document.createElement("div");
        meta.className = "source-meta";
        meta.textContent = `[${source.id}] ${source.filename} · ${source.location}`;
        const excerpt = document.createElement("div");
        excerpt.className = "source-excerpt";
        excerpt.textContent = source.excerpt;
        item.append(meta, excerpt);
        sourceList.append(item);
      }
      message.append(sourceList);
    }
  }
  conversation.append(message);
  conversation.scrollTop = conversation.scrollHeight;
  return message;
}

async function askQuestion(question) {
  const cleanQuestion = question.trim();
  if (!cleanQuestion || sendButton.disabled) return;
  welcomeState.hidden = true;
  addMessage("user", cleanQuestion);
  questionInput.value = "";
  sendButton.disabled = true;
  modeIndicator.classList.add("is-busy");
  modeIndicator.querySelector("b").textContent = "THINKING";
  const pending = document.createElement("div");
  pending.className = "typing-indicator";
  pending.textContent = "SEARCHING SOURCES";
  conversation.append(pending);
  conversation.scrollTop = conversation.scrollHeight;

  try {
    const result = await requestJson("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: cleanQuestion }),
    });
    pending.remove();
    addMessage("assistant", result.answer, result.sources);
    modeIndicator.querySelector("b").textContent = result.mode === "ai" ? "AI READY" : "OFFLINE";
  } catch (error) {
    pending.remove();
    addMessage("assistant", error.message);
    modeIndicator.querySelector("b").textContent = "CHECK SETUP";
  } finally {
    sendButton.disabled = false;
    modeIndicator.classList.remove("is-busy");
    questionInput.focus();
  }
}

questionForm.addEventListener("submit", (event) => {
  event.preventDefault();
  askQuestion(questionInput.value);
});

document.querySelectorAll(".suggestion").forEach((button) => {
  button.addEventListener("click", () => askQuestion(button.dataset.question));
});

fileInput.addEventListener("change", () => uploadFiles([...fileInput.files]));
document.querySelector("#sampleButton").addEventListener("click", async () => {
  try {
    const result = await requestJson("/api/sample", { method: "POST" });
    renderDocuments(result.documents);
    showToast("Fictional freight sample documents loaded.");
  } catch (error) {
    showToast(error.message);
  }
});

for (const eventName of ["dragenter", "dragover"]) {
  uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    uploadZone.classList.add("is-dragging");
  });
}
for (const eventName of ["dragleave", "drop"]) {
  uploadZone.addEventListener(eventName, (event) => {
    event.preventDefault();
    uploadZone.classList.remove("is-dragging");
  });
}
uploadZone.addEventListener("drop", (event) => uploadFiles([...event.dataTransfer.files]));

refreshDocuments().catch((error) => showToast(error.message));