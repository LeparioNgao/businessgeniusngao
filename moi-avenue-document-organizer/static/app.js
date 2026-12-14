const csrfToken = document.querySelector('meta[name="csrf-token"]').content;
const previewButton = document.querySelector("#preview-button");
const applyButton = document.querySelector("#apply-button");
const confirmation = document.querySelector("#confirm-apply");
const fileList = document.querySelector("#file-list");
const fileCount = document.querySelector("#file-count");
const resultSummary = document.querySelector("#result-summary");
const statusMessage = document.querySelector("#status-message");

let pendingCount = 0;
let busy = false;

function updateApplyButton() {
  applyButton.disabled = busy || pendingCount === 0 || !confirmation.checked;
}

function showError(message) {
  statusMessage.textContent = message;
  statusMessage.classList.add("is-error");
}

async function loadPreview() {
  busy = true;
  previewButton.disabled = true;
  applyButton.disabled = true;
  confirmation.checked = false;
  statusMessage.textContent = "";
  statusMessage.classList.remove("is-error");
  resultSummary.textContent = "Checking the intake folder…";

  try {
    const response = await fetch("/api/preview", { headers: { Accept: "application/json" } });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The preview could not be loaded.");

    pendingCount = data.count;
    fileCount.textContent = `${data.count} ${data.count === 1 ? "file" : "files"}`;
    resultSummary.textContent = data.count ? "No files will move until you apply this plan." : "The intake folder has no files to sort.";
    fileList.replaceChildren();

    if (!data.files.length) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");
      cell.colSpan = 3;
      cell.className = "empty-state";
      cell.textContent = "Nothing to sort right now.";
      row.append(cell);
      fileList.append(row);
    } else {
      for (const file of data.files) {
        const row = document.createElement("tr");
        const filename = document.createElement("td");
        const category = document.createElement("td");
        const destination = document.createElement("td");
        filename.textContent = file.name;
        category.textContent = file.category;
        destination.textContent = file.destination_name;
        destination.className = "destination-name";
        row.append(filename, category, destination);
        fileList.append(row);
      }
    }
  } catch (error) {
    pendingCount = 0;
    fileCount.textContent = "Unavailable";
    resultSummary.textContent = "Check the configured intake folder.";
    fileList.replaceChildren();
    showError(error.message);
  } finally {
    busy = false;
    previewButton.disabled = false;
    updateApplyButton();
  }
}

async function applySort() {
  if (!confirmation.checked || pendingCount === 0 || busy) return;
  busy = true;
  updateApplyButton();
  previewButton.disabled = true;
  statusMessage.textContent = "Applying the reviewed plan…";
  statusMessage.classList.remove("is-error");

  try {
    const response = await fetch("/api/apply", {
      method: "POST",
      headers: {
        "X-CSRF-Token": csrfToken,
        "X-Confirm-Apply": "yes",
        Accept: "application/json",
      },
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || "The sort could not be applied.");
    await loadPreview();
    statusMessage.textContent = `${data.message} ${data.count} file(s) moved and logged.`;
  } catch (error) {
    showError(error.message);
  } finally {
    busy = false;
    previewButton.disabled = false;
    updateApplyButton();
  }
}

previewButton.addEventListener("click", loadPreview);
confirmation.addEventListener("change", updateApplyButton);
applyButton.addEventListener("click", applySort);
loadPreview();