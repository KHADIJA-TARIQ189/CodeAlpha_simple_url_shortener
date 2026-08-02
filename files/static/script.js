const form = document.getElementById("shorten-form");
const urlInput = document.getElementById("url-input");
const resultBox = document.getElementById("result");
const shortUrlLink = document.getElementById("short-url-link");
const errorBox = document.getElementById("error");
const copyBtn = document.getElementById("copy-btn");
const historyBody = document.getElementById("history-body");

form.addEventListener("submit", async (e) => {
  e.preventDefault();

  errorBox.classList.add("hidden");
  resultBox.classList.add("hidden");

  const url = urlInput.value.trim();

  try {
    const response = await fetch("/api/shorten", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });

    const data = await response.json();

    if (!response.ok) {
      showError(data.error || "Something went wrong");
      return;
    }

    shortUrlLink.href = data.short_url;
    shortUrlLink.textContent = data.short_url;
    resultBox.classList.remove("hidden");

    urlInput.value = "";
    loadHistory();
  } catch (err) {
    showError("Could not reach the server. Is it running?");
  }
});

copyBtn.addEventListener("click", () => {
  navigator.clipboard.writeText(shortUrlLink.href).then(() => {
    copyBtn.textContent = "Copied!";
    setTimeout(() => (copyBtn.textContent = "Copy"), 1500);
  });
});

function showError(message) {
  errorBox.textContent = message;
  errorBox.classList.remove("hidden");
}

async function loadHistory() {
  try {
    const response = await fetch("/api/urls");
    const urls = await response.json();

    historyBody.innerHTML = "";

    urls.slice(0, 10).forEach((item) => {
      const row = document.createElement("tr");
      row.innerHTML = `
        <td><a href="/${item.short_code}" target="_blank">${item.short_code}</a></td>
        <td>${item.original_url}</td>
        <td>${item.clicks}</td>
      `;
      historyBody.appendChild(row);
    });
  } catch (err) {
    console.error("Failed to load history", err);
  }
}

// Load history when the page first loads
loadHistory();
