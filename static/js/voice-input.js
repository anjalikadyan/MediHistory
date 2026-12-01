(function () {
  const engine = window.MediHistoryDictation;
  if (!engine) return;

  const languageOptions = [
    ["en-IN", "English (India)"], ["hi-IN", "Hindi"],
    ["pa-IN", "Punjabi"], ["en-US", "English (US)"]
  ];

  document.querySelectorAll("textarea").forEach((textarea) => {
    if (textarea.dataset.voiceReady || textarea.id === "transcribedText") return;
    textarea.dataset.voiceReady = "1";

    const tools = document.createElement("div");
    tools.className = "voice-input-tools";
    const language = document.createElement("select");
    language.className = "form-select form-select-sm voice-language";
    language.setAttribute("aria-label", "Dictation language");
    languageOptions.forEach(([value, label]) => {
      const option = document.createElement("option");
      option.value = value;
      option.textContent = label;
      language.appendChild(option);
    });

    const start = document.createElement("button");
    start.type = "button";
    start.className = "btn btn-sm btn-outline-primary voice-start";
    start.innerHTML = '<i class="bi bi-mic"></i> Start dictation';
    const stop = document.createElement("button");
    stop.type = "button";
    stop.className = "btn btn-sm btn-outline-secondary";
    stop.innerHTML = '<i class="bi bi-stop-circle"></i> Stop';
    stop.disabled = true;
    const status = document.createElement("span");
    status.className = "voice-status";
    tools.append(language, start, stop, status);
    textarea.insertAdjacentElement("afterend", tools);

    engine.attach({
      start: start,
      stop: stop,
      output: textarea,
      languageSelect: language,
      status: status,
      tools: tools
    });
  });
})();
