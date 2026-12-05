const form = document.getElementById("emotion-form");
const text = document.getElementById("textToAnalyze");
const button = form.querySelector("button");
const result = document.getElementById("system_response");

function markInvalid(invalid) {
    text.setAttribute("aria-invalid", String(invalid));
    if (invalid) {
        text.setAttribute("aria-describedby", result.id);
    } else {
        text.removeAttribute("aria-describedby");
    }
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (button.disabled) return;

    const submittedText = text.value;
    markInvalid(false);
    result.dataset.state = "pending";
    result.textContent = "Analyzing text…";
    button.disabled = true;

    try {
        const params = new URLSearchParams({ textToAnalyze: submittedText });
        const response = await fetch(`${form.action}?${params}`);
        result.textContent = await response.text();
        result.dataset.state = response.ok ? "success" : "error";
        if (response.status === 400 && text.value === submittedText) {
            markInvalid(true);
            text.focus();
        }
    } catch {
        result.dataset.state = "error";
        result.textContent = "Could not reach the server. Please try again.";
    } finally {
        button.disabled = false;
    }
});

text.addEventListener("input", () => {
    if (text.getAttribute("aria-invalid") === "true") {
        markInvalid(false);
        result.dataset.state = "";
        result.textContent = "Submit text to see the emotion scores.";
    }
});
