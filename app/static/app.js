const API_ASK_URL = "/api/v1/agent/ask";
const MIN_QUESTION_LENGTH = 3;

const messageList = document.getElementById("message-list");
const chatForm = document.getElementById("chat-form");
const questionInput = document.getElementById("question-input");
const sendButton = document.getElementById("send-button");
const loadingIndicator = document.getElementById("loading-indicator");

function trimQuestion(value) {
    return value.trim();
}

function isValidQuestion(question) {
    return question.length >= MIN_QUESTION_LENGTH;
}

function createMessageElement(text, role) {
    const message = document.createElement("div");
    message.className = `message message-${role}`;
    message.textContent = text;
    return message;
}

function appendMessage(text, role) {
    const message = createMessageElement(text, role);
    messageList.appendChild(message);
    messageList.scrollTop = messageList.scrollHeight;
}

function setLoading(isLoading) {
    sendButton.disabled = isLoading;
    questionInput.disabled = isLoading;
    loadingIndicator.classList.toggle("hidden", !isLoading);
}

async function askQuestion(question) {
    const response = await fetch(API_ASK_URL, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ question }),
    });

    let data = null;

    try {
        data = await response.json();
    } catch (error) {
        data = null;
    }

    if (!response.ok) {
        const detail = data && data.detail ? data.detail : null;
        const message = Array.isArray(detail)
            ? detail.map((item) => item.msg || String(item)).join(" ")
            : typeof detail === "string"
                ? detail
                : "Unable to get an answer right now. Please try again.";
        throw new Error(message);
    }

    if (!data || typeof data.answer !== "string") {
        throw new Error("Received an invalid response from the server.");
    }

    return data.answer;
}

async function handleSubmit(event) {
    event.preventDefault();

    const question = trimQuestion(questionInput.value);
    if (!isValidQuestion(question)) {
        return;
    }

    appendMessage(question, "user");
    questionInput.value = "";
    setLoading(true);

    try {
        const answer = await askQuestion(question);
        appendMessage(answer, "assistant");
    } catch (error) {
        const message =
            error instanceof Error && error.message
                ? error.message
                : "Unable to get an answer right now. Please try again.";
        appendMessage(message, "error");
    } finally {
        setLoading(false);
        questionInput.focus();
    }
}

chatForm.addEventListener("submit", handleSubmit);

questionInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        chatForm.requestSubmit();
    }
});
