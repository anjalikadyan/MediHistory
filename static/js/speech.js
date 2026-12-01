(function () {
  const engine = window.MediHistoryDictation;
  if (!engine) return;

  engine.attach({
    start: document.getElementById("startVoice"),
    stop: document.getElementById("stopVoice"),
    output: document.getElementById("transcribedText"),
    languageSelect: document.getElementById("voiceLangSelect") || document.getElementById("speaker"),
    status: document.getElementById("voiceStatus"),
    languageField: document.getElementById("voiceLanguage")
  });
})();
