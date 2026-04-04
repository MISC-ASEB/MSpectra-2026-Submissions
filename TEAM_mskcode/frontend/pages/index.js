import { useState } from "react";

const BACKEND = process.env.NEXT_PUBLIC_BACKEND_URL;

export default function Home() {
  const [file, setFile]           = useState(null);
  const [status, setStatus]       = useState("idle");
  const [outputUrl, setOutputUrl] = useState(null);

  async function handleSubmit() {
    if (!file) return;
    setStatus("uploading");
    setOutputUrl(null);

    const form = new FormData();
    form.append("file", file);

    try {
      const res = await fetch(`${BACKEND}/process`, {
        method: "POST",
        body: form,
      });

      if (!res.ok) throw new Error(await res.text());

      const blob = await res.blob();
      const url  = URL.createObjectURL(blob);
      setOutputUrl(url);
      setStatus("done");
    } catch (err) {
      console.error(err);
      setStatus("error");
    }
  }

  return (
    <main style={{ maxWidth: 640, margin: "60px auto", fontFamily: "sans-serif" }}>
      <h1>Can Tracker</h1>

      <input
        type="file"
        accept="video/*"
        onChange={e => setFile(e.target.files[0])}
      />

      <button
        onClick={handleSubmit}
        disabled={!file || status === "uploading"}
        style={{ marginLeft: 12 }}
      >
        {status === "uploading" ? "Processing…" : "Upload & Track"}
      </button>

      {status === "uploading" && (
        <p>⏳ Running on server — may take 1–3 min on CPU…</p>
      )}

      {status === "error" && (
        <p style={{ color: "red" }}>❌ Processing failed. Check backend logs.</p>
      )}

      {status === "done" && outputUrl && (
        <div style={{ marginTop: 24 }}>
          <video src={outputUrl} controls width="100%" />
          <br />
          <a href={outputUrl} download="tracked_output.mp4">
            <button style={{ marginTop: 8 }}>⬇ Download</button>
          </a>
        </div>
      )}
    </main>
  );
}