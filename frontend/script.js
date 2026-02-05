const BACKEND_URL = "http://127.0.0.1:8000";

// Upload audio + sentence
async function uploadAssessment() {
    const userId = document.getElementById("user_id").value;
    const sentence = document.getElementById("sentence").value;
    const audioFile = document.getElementById("audio").files[0];

    if (!audioFile) {
        alert("Please upload a WAV file");
        return;
    }

    const formData = new FormData();
    formData.append("user_id", userId);
    formData.append("sentence", sentence);
    formData.append("audio", audioFile);

    const response = await fetch(`${BACKEND_URL}/assessment/upload`, {
        method: "POST",
        body: formData
    });

    const data = await response.json();
    console.log(data);

    document.getElementById("result").innerText =
        "Assessment ID: " + data.assessment_id;
}
