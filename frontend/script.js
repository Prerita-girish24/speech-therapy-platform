const BACKEND_URL = "http://127.0.0.1:8000";

// ===============================
// ASSESSMENT UPLOAD (if used)
// ===============================
async function uploadAssessment() {
    const userId = document.getElementById("user_id")?.value || "demo_user";
    const sentence = document.getElementById("sentence")?.value || "";
    const audioFile = document.getElementById("audio")?.files?.[0];

    if (!audioFile) {
        alert("Please upload an audio file");
        return;
    }

    const formData = new FormData();
    formData.append("user_id", userId);
    formData.append("sentence", sentence);
    formData.append("audio", audioFile);

    try {
        const response = await fetch(`${BACKEND_URL}/assessment/upload`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();
        console.log(data);

        localStorage.setItem("assessment_id", data.assessment_id);
        localStorage.setItem("score", data.score || 0);
        localStorage.setItem("feedback", data.feedback || "No feedback yet");

        window.location.href = "results.html";

    } catch (err) {
        alert("Backend not reachable.");
    }
}
