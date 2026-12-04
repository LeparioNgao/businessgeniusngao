const items = [
  { key: "tiles", label: "Ngao Tiles G24 (0.50mm +/- 10%)", unit: "pcs", quantity: 1050, price: 750, letter: "1." },
  { key: "hips", label: "Ngao Hips", unit: "pcs", quantity: 50, price: 1100, letter: "2." },
  { key: "ridges", label: "Ngao Ridges", unit: "pcs", quantity: 5, price: 1100, letter: "2." },
  { key: "valleys", label: "Ngao Valleys", unit: "pcs", quantity: 21, price: 1100, letter: "3." },
  { key: "touch-up", label: "Ngao Touch Up Kits", unit: "kits", quantity: 10, price: 900, letter: "4." },
  { key: "nails", label: "Ngao Serrated Roofing Nails", unit: "kg", quantity: 50, price: 900, letter: "5." }
];

const itemEditor = document.querySelector("#item-editor");
const quotationItems = document.querySelector("#quotation-items");
const grandTotal = document.querySelector("#grand-total");

function formatMoney(value) {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2
  }).format(value);
}

function formatNumber(value) {
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(value);
}

function formatDate(value) {
  if (!value) return "—";
  const [year, month, day] = value.split("-");
  return `${day}/${month}/${year}`;
}

function buildEditor() {
  itemEditor.innerHTML = "";
  items.forEach((item) => {
    const row = document.createElement("div");
    row.className = "editor-row";
    row.innerHTML = `
      <label>
        ${item.label}
        <small>${formatNumber(item.price)} per ${item.unit}</small>
      </label>
      <input
        type="number"
        min="0"
        step="1"
        value="${item.quantity}"
        data-key="${item.key}"
        aria-label="Quantity for ${item.label}"
      >
    `;
    itemEditor.appendChild(row);
  });

  itemEditor.querySelectorAll("input").forEach((input) => {
    input.addEventListener("input", () => {
      const item = items.find((entry) => entry.key === input.dataset.key);
      item.quantity = Math.max(0, Number(input.value) || 0);
      renderQuotation();
    });
  });
}

function renderQuotation() {
  quotationItems.innerHTML = "";
  let total = 0;

  const categoryRow = document.createElement("tr");
  categoryRow.className = "category-row";
  categoryRow.innerHTML = `
    <td>A</td>
    <td colspan="4" style="text-align:center; font-weight:800;">NGAO TILE AND ACCESSORIES</td>
  `;
  quotationItems.appendChild(categoryRow);

  items.forEach((item) => {
    const amount = item.quantity * item.price;
    total += amount;

    const row = document.createElement("tr");
    row.innerHTML = `
      <td>${item.letter}</td>
      <td>${item.label}</td>
      <td>${formatNumber(item.quantity)} ${item.unit}</td>
      <td>${formatNumber(item.price)}</td>
      <td>${formatNumber(amount)}</td>
    `;
    quotationItems.appendChild(row);
  });

  grandTotal.textContent = formatMoney(total);
}

function setCustomerDetails() {
  const customer = document.querySelector("#customer-name").value.trim();
  document.querySelector("#preview-customer").textContent = `ATT. ${customer || "Ann Njao"}`;
}

function setDate() {
  document.querySelector("#preview-date").textContent = formatDate(document.querySelector("#quotation-date").value);
}

function resetQuotation() {
  const defaults = [1050, 50, 5, 21, 10, 50];
  items.forEach((item, index) => { item.quantity = defaults[index]; });
  itemEditor.querySelectorAll("input").forEach((input, index) => { input.value = defaults[index]; });
  renderQuotation();
}

const dateInput = document.querySelector("#quotation-date");
dateInput.value = "2026-11-26";

buildEditor();
renderQuotation();
setDate();
setCustomerDetails();

document.querySelector("#customer-name").addEventListener("input", setCustomerDetails);
dateInput.addEventListener("change", setDate);
document.querySelector("#reset-button").addEventListener("click", resetQuotation);
document.querySelector("#print-button").addEventListener("click", () => window.print());
