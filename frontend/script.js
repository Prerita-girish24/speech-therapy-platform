const BACKEND_URL = "http://127.0.0.1:8000";

let mediaRecorder;
let audioChunks = [];
let audioContext;
let recordedBuffer;

// ===============================
// RECORD AUDIO
// ===============================
async function startRecording() {
  const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

  audioContext = new AudioContext();
  const source = audioContext.createMediaStreamSource(stream);
  const processor = audioContext.createScriptProcessor(4096, 1, 1);

  audioChunks = [];
  source.connect(processor);
  processor.connect(audioContext.destination);

  processor.onaudioprocess = e => {
    audioChunks.push(new Float32Array(e.inputBuffer.getChannelData(0)));
  };

  mediaRecorder = {
    stop: () => {
      source.disconnect();
      processor.disconnect();
      stream.getTracks().forEach(t => t.stop());
    }
  };

  document.getElementById("recordStatus").innerText =
    "Recording... speak clearly for 3 seconds";
}

// ===============================
// STOP RECORDING
// ===============================
function stopRecording() {
  if (!mediaRecorder) return;

  mediaRecorder.stop();

  // Merge buffers
  const length = audioChunks.reduce((a, b) => a + b.length, 0);
  const buffer = new Float32Array(length);
  let offset = 0;

  audioChunks.forEach(chunk => {
    buffer.set(chunk, offset);
    offset += chunk.length;
  });

  recordedBuffer = buffer;
  document.getElementById("recordStatus").innerText =
    "Recording complete ✓";
}

// ===============================
// FLOAT → WAV
// ===============================
function floatToWav(float32Array, sampleRate = 16000) {
  const pcm16 = new Int16Array(float32Array.length);
  for (let i = 0; i < float32Array.length; i++) {
    pcm16[i] = Math.max(-1, Math.min(1, float32Array[i])) * 0x7fff;
  }

  const buffer = new ArrayBuffer(44 + pcm16.length * 2);
  const view = new DataView(buffer);

  const write = (o, s) => [...s].forEach((c, i) => view.setUint8(o + i, c.charCodeAt(0)));

  write(0, "RIFF");
  view.setUint32(4, 36 + pcm16.length * 2, true);
  write(8, "WAVE");
  write(12, "fmt ");
  view.setUint32(16, 16, true);
  view.setUint16(20, 1, true);
  view.setUint16(22, 1, true);
  view.setUint32(24, sampleRate, true);
  view.setUint32(28, sampleRate * 2, true);
  view.setUint16(32, 2, true);
  view.setUint16(34, 16, true);
  write(36, "data");
  view.setUint32(40, pcm16.length * 2, true);

  pcm16.forEach((v, i) => view.setInt16(44 + i * 2, v, true));

  return new Blob([view], { type: "audio/wav" });
}

// ===============================
// SUBMIT
// ===============================
async function submitAssessment() {
  if (!recordedBuffer) {
    alert("Please record audio first");
    return;
  }

  const sentence = document.getElementById("sentenceText").innerText;

  const wavBlob = floatToWav(recordedBuffer);

  const formData = new FormData();
  formData.append("user_id", "demo_user");
  formData.append("sentence", sentence);
  formData.append("audio", wavBlob, "recording.wav");

  const res = await fetch(`${BACKEND_URL}/assessment/upload`, {
    method: "POST",
    body: formData
  });

  const data = await res.json();
  console.log(data);

  if (!res.ok) {
    alert(data.detail);
    return;
  }

  localStorage.setItem("assessment_id", data.assessment_id);
  window.location.href = "results.html";
}
