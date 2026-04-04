const btn = document.getElementById("talkBtn");
const status = document.getElementById("status");
const transcriptEl = document.getElementById("transcript");
const aiResponseEl = document.getElementById("aiResponse");

let mediaRecorder;
let audioChunks = [];
let recording = false;

btn.addEventListener("click", async () => {
  if (!recording) {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];

    mediaRecorder.ondataavailable = (e) => audioChunks.push(e.data);

    mediaRecorder.onstop = async () => {
      status.textContent = "⏳ Processing your voice...";

      const recordingBlob = new Blob(audioChunks, { type: "audio/webm" }); // ✅ renamed
      const formData = new FormData();
      formData.append("audio", recordingBlob, "recording.webm");

      try {
        const res = await fetch("https://zestful-recreation-production-8b8a.up.railway.app/process-audio", {
          method: "POST",
          body: formData,
        });

        if (!res.ok) {
          const errData = await res.json();
          throw new Error(errData.error || `Server error: ${res.status}`);
        }

        const data = await res.json();

        transcriptEl.textContent = data.transcript || "Could not transcribe.";
        aiResponseEl.textContent = data.response || "No response.";

        const lang = data.analysis?.language?.toLowerCase() || "english";

        const ttsRes = await fetch("https://zestful-recreation-production-8b8a.up.railway.app/speak", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ text: data.response, language: lang }),
        });

        if (!ttsRes.ok) throw new Error("TTS request failed");

        const ttsBlob = await ttsRes.blob(); // ✅ renamed
        const audioUrl = URL.createObjectURL(ttsBlob);
        const audio = new Audio(audioUrl);
        audio.play();

        status.textContent = "✅ Done! Press button to speak again.";
      } catch (err) {
        status.textContent = "❌ Error: " + err.message; // ✅ shows actual error now
        console.error(err);
      }
    };

    mediaRecorder.start();
    recording = true;
    btn.textContent = "⏹️ STOP RECORDING";
    btn.classList.add("recording");
    status.textContent = "🔴 Recording... Click again to stop.";

  } else {
    mediaRecorder.stop();
    recording = false;
    btn.textContent = "🎙️ TALK TO CUSTOMER SUPPORT";
    btn.classList.remove("recording");
  }
});