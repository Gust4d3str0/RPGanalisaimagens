const dropArea = document.getElementById("drop-area");
const imageInput = document.getElementById("image-input");
const chooseButton = document.getElementById("choose-button");
const sendButton = document.getElementById("send-button");
const preview = document.getElementById("preview");
const emptyState = document.getElementById("empty-state");
const loading = document.getElementById("loading");
const result = document.getElementById("result");

const feedbackBox = document.getElementById("feedback-box");
const correctButton = document.getElementById("correct-button");
const wrongButton = document.getElementById("wrong-button");
const correctionArea = document.getElementById("correction-area");
const correctClass = document.getElementById("correct-class");
const saveCorrectionButton = document.getElementById("save-correction-button");
const feedbackMessage = document.getElementById("feedback-message");

let selectedFile = null;
let lastPrediction = null;

function resetResult() {
    result.className = "result hidden";
    result.innerHTML = "";

    feedbackBox.classList.add("hidden");
    correctionArea.classList.add("hidden");
    feedbackMessage.className = "feedback-message hidden";
    feedbackMessage.textContent = "";
    correctClass.value = "";
    lastPrediction = null;
}

function showPreview(file) {
    selectedFile = file;
    const imageUrl = URL.createObjectURL(file);

    preview.src = imageUrl;
    preview.classList.remove("hidden");
    emptyState.classList.add("hidden");
    sendButton.disabled = false;
    resetResult();
}

function handleFile(file) {
    if (!file) return;

    if (!file.type.startsWith("image/")) {
        result.className = "result error";
        result.innerHTML = `
            <span class="emoji">❌</span>
            <h2>Arquivo inválido</h2>
            <p>Escolha uma imagem nos formatos JPG, PNG ou similares.</p>
        `;
        return;
    }

    showPreview(file);
}

dropArea.addEventListener("click", () => imageInput.click());
chooseButton.addEventListener("click", () => imageInput.click());

imageInput.addEventListener("change", (event) => {
    handleFile(event.target.files[0]);
});

dropArea.addEventListener("dragover", (event) => {
    event.preventDefault();
    dropArea.classList.add("drag-over");
});

dropArea.addEventListener("dragleave", () => {
    dropArea.classList.remove("drag-over");
});

dropArea.addEventListener("drop", (event) => {
    event.preventDefault();
    dropArea.classList.remove("drag-over");

    const file = event.dataTransfer.files[0];
    handleFile(file);
});

sendButton.addEventListener("click", async () => {
    if (!selectedFile) return;

    const formData = new FormData();
    formData.append("imagem", selectedFile);

    loading.classList.remove("hidden");
    sendButton.disabled = true;
    resetResult();

    try {
        const response = await fetch("/api/reconhecer/", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();

        if (!response.ok || data.erro) {
            throw new Error(data.erro || "Erro ao reconhecer imagem.");
        }

        lastPrediction = data;

        if (!data.identificado) {
            result.className = "result error";
            result.innerHTML = `
                <span class="emoji">❌</span>
                <h2>Não identifiquei com segurança</h2>
                <p>Confiança: ${data.confianca}%</p>
                <p>Tente uma imagem mais clara ou parecida com as classes treinadas.</p>
            `;
            feedbackBox.classList.remove("hidden");
            return;
        }

        const top3Html = (data.top3 || [])
            .map(item => `
                <div class="top-item">
                    <span>${item.classe}</span>
                    <strong>${item.confianca}%</strong>
                </div>
            `)
            .join("");

        result.className = "result";
        result.innerHTML = `
            <span class="emoji">${data.emoji}</span>
            <h2>${data.classe}</h2>
            <p>Confiança: <strong>${data.confianca}%</strong></p>
            <div class="top3">${top3Html}</div>
        `;

        feedbackBox.classList.remove("hidden");

    } catch (error) {
        result.className = "result error";
        result.innerHTML = `
            <span class="emoji">❌</span>
            <h2>Deu erro</h2>
            <p>${error.message}</p>
        `;
    } finally {
        loading.classList.add("hidden");
        sendButton.disabled = false;
    }
});

async function enviarFeedback(acertou, classeCorreta = "") {
    if (!selectedFile || !lastPrediction) {
        mostrarMensagemFeedback("Faça uma previsão antes de enviar feedback.", true);
        return;
    }

    const formData = new FormData();
    formData.append("imagem", selectedFile);
    formData.append("acertou", acertou ? "true" : "false");
    formData.append("classe_prevista", lastPrediction.classe || "");
    formData.append("confianca", lastPrediction.confianca || "");

    if (!acertou) {
        formData.append("classe_correta", classeCorreta);
    }

    try {
        const response = await fetch("/api/feedback/", {
            method: "POST",
            body: formData,
        });

        const data = await response.json();

        if (!response.ok || data.erro) {
            throw new Error(data.erro || "Erro ao salvar feedback.");
        }

        mostrarMensagemFeedback("Feedback salvo! Essa imagem poderá ser usada no próximo treinamento.", false);

    } catch (error) {
        mostrarMensagemFeedback(error.message, true);
    }
}

function mostrarMensagemFeedback(mensagem, erro) {
    feedbackMessage.textContent = mensagem;
    feedbackMessage.className = erro ? "feedback-message error" : "feedback-message";
}

correctButton.addEventListener("click", () => {
    correctionArea.classList.add("hidden");
    enviarFeedback(true);
});

wrongButton.addEventListener("click", () => {
    correctionArea.classList.remove("hidden");
    feedbackMessage.className = "feedback-message hidden";
    feedbackMessage.textContent = "";
});

saveCorrectionButton.addEventListener("click", () => {
    const classe = correctClass.value;

    if (!classe) {
        mostrarMensagemFeedback("Selecione a classe correta antes de salvar.", true);
        return;
    }

    enviarFeedback(false, classe);
});
