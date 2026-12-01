(function (global) {
  const SpeechRecognition = global.SpeechRecognition || global.webkitSpeechRecognition;
  let activeController = null;

  function languageFallbacks(lang) {
    const selected = lang || "en-IN";
    const chain = [selected];
    if (selected === "en-IN") chain.push("en-GB", "en-US");
    else if (selected === "en-US") chain.push("en-GB", "en-IN");
    else if (selected === "hi-IN") chain.push("hi", "en-IN", "en-US");
    else if (selected === "pa-IN") chain.push("pa", "hi-IN", "en-IN", "en-US");
    else chain.push("en-US");
    return chain.filter((code, index) => chain.indexOf(code) === index);
  }

  function attachDictation(options) {
    const start = options.start;
    const stop = options.stop;
    const output = options.output;
    const languageSelect = options.languageSelect;
    const status = options.status;
    const languageField = options.languageField || null;
    const tools = options.tools || null;

    if (!start || !stop || !output || !status) return null;

    function setStatus(message) {
      status.textContent = message || "";
    }

    if (!SpeechRecognition) {
      start.disabled = true;
      setStatus("Speech recognition is not available in this browser. Use current Chrome or Edge, or type the note.");
      return null;
    }
    if (!global.isSecureContext) {
      start.disabled = true;
      setStatus("Microphone dictation requires HTTPS or localhost (http://127.0.0.1).");
      return null;
    }

    let recognition = null;
    let listening = false;
    let restarting = false;
    let finalText = "";
    let startingText = "";
    let restartTimer = null;
    let inactivityTimer = null;
    let langIndex = 0;
    let langChain = languageFallbacks(languageSelect ? languageSelect.value : "en-IN");
    const INACTIVITY_LIMIT_MS = 60 * 1000;

    function clearTimers() {
      if (restartTimer) global.clearTimeout(restartTimer);
      if (inactivityTimer) global.clearTimeout(inactivityTimer);
      restartTimer = null;
      inactivityTimer = null;
    }

    function syncLanguageField() {
      if (languageField && languageSelect) languageField.value = languageSelect.value;
    }

    function setStopped(message) {
      listening = false;
      restarting = false;
      clearTimers();
      if (recognition) {
        recognition.onstart = null;
        recognition.onresult = null;
        recognition.onerror = null;
        recognition.onend = null;
        try { recognition.stop(); } catch (error) { /* already stopped */ }
        recognition = null;
      }
      if (activeController === api) activeController = null;
      start.disabled = false;
      stop.disabled = true;
      if (tools) tools.classList.remove("is-listening");
      if (message) setStatus(message);
    }

    function resetInactivityTimer() {
      if (inactivityTimer) global.clearTimeout(inactivityTimer);
      inactivityTimer = global.setTimeout(() => {
        if (!listening) return;
        setStopped("Dictation paused after 1 minute without speech. Press Start dictation to resume.");
      }, INACTIVITY_LIMIT_MS);
    }

    function appendTranscript(event) {
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const spoken = event.results[i][0].transcript;
        if (!spoken) continue;
        if (event.results[i].isFinal) finalText += spoken.trim() + " ";
        else interim += spoken;
      }
      resetInactivityTimer();
      const dictated = (finalText + interim).replace(/\s+/g, " ").trim();
      const separator = startingText && dictated ? " " : "";
      output.value = startingText ? startingText + separator + dictated : dictated;
      output.dispatchEvent(new Event("input", { bubbles: true }));
    }

    function bindRecognition(instance) {
      instance.continuous = true;
      instance.interimResults = true;
      instance.maxAlternatives = 1;
      instance.lang = langChain[langIndex] || "en-US";

      instance.onstart = () => {
        restarting = false;
        start.disabled = true;
        stop.disabled = false;
        if (tools) tools.classList.add("is-listening");
        setStatus("Listening… Speak naturally, then press Stop.");
      };

      instance.onresult = appendTranscript;

      instance.onerror = (event) => {
        const error = event.error;
        if (error === "no-speech" || error === "aborted") return;
        if (error === "language-not-supported" && langIndex < langChain.length - 1) {
          langIndex += 1;
          setStatus("This language is unavailable here. Switching to " + langChain[langIndex] + "…");
          return;
        }
        const messages = {
          "not-allowed": "Microphone permission denied. Allow microphone access in the browser address bar, then try again.",
          "service-not-allowed": "The browser speech service is blocked. Allow speech/microphone access and use Chrome or Edge.",
          "audio-capture": "No microphone was detected. Connect a microphone and try again.",
          "language-not-supported": "This speech language is not supported by the browser.",
          "network": "Speech service network issue. Check your internet connection; dictation will retry."
        };
        const fatal = ["not-allowed", "service-not-allowed", "audio-capture"].includes(error);
        if (fatal) setStopped(messages[error]);
        else setStatus(messages[error] || ("Speech recognition issue: " + error));
      };

      instance.onend = () => {
        if (!listening) {
          setStopped("Dictation stopped. Review the text before saving.");
          return;
        }
        if (restarting) return;
        restarting = true;
        setStatus("Still listening…");
        restartTimer = global.setTimeout(() => {
          if (!listening) return;
          try {
            const nextLang = langChain[langIndex] || "en-US";
            if (recognition && recognition.lang === nextLang) {
              restarting = false;
              recognition.start();
            } else {
              startEngine();
            }
          } catch (error) {
            try {
              startEngine();
            } catch (retryError) {
              setStopped("Could not resume speech recognition. Press Start dictation to try again.");
            }
          }
        }, 250);
      };
    }

    function startEngine() {
      recognition = new SpeechRecognition();
      bindRecognition(recognition);
      recognition.start();
    }

    const api = {
      stop(message) {
        listening = false;
        setStopped(message || "Dictation stopped. Review the text before saving.");
      }
    };

    start.addEventListener("click", () => {
      if (listening) return;
      if (activeController && activeController !== api) activeController.stop();
      startingText = output.value ? output.value.trim() : "";
      finalText = "";
      langIndex = 0;
      langChain = languageFallbacks(languageSelect ? languageSelect.value : "en-IN");
      syncLanguageField();
      listening = true;
      activeController = api;
      resetInactivityTimer();
      setStatus("Starting microphone…");
      try {
        startEngine();
      } catch (error) {
        setStopped("Could not start dictation. Allow microphone access and try Chrome or Edge.");
      }
    });

    stop.addEventListener("click", () => {
      api.stop("Dictation stopped. Review the text before saving.");
    });

    if (languageSelect) {
      languageSelect.addEventListener("change", () => {
        syncLanguageField();
        if (listening) setStatus("Stop dictation before changing language.");
      });
    }

    return api;
  }

  global.MediHistoryDictation = {
    SpeechRecognition: SpeechRecognition,
    attach: attachDictation
  };
})(window);
