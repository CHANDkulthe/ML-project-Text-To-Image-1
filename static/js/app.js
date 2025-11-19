// static/js/app.js

document.getElementById("generateBtn").addEventListener("click", async () => {
  const prompt = document.getElementById("prompt").value;
  const style = document.getElementById("style").value;
  const num_images = parseInt(document.getElementById("num_images").value || "1");
  const steps = parseInt(document.getElementById("steps").value || "25");
  const scale = parseFloat(document.getElementById("scale").value || "7.5");

  const params = { 
    num_images, 
    num_steps: steps, 
    guidance_scale: scale, 
    num_inference_steps: steps 
  };

  const resp = await fetch("/generate", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({ prompt, style, params })
  });

  if (!resp.ok) {
    const err = await resp.json();
    alert("Error: " + (err.error || "Unknown"));
    return;
  }

  const data = await resp.json();
  startPolling(data.job_id);
});

let pollInterval = null;

function startPolling(jobId) {
  document.getElementById("progressWrap").style.display = "block";
  document.getElementById("statusText").innerText = "Queued";
  document.getElementById("progressBar").value = 0;

  if (pollInterval) clearInterval(pollInterval);

  pollInterval = setInterval(async () => {
    const res = await fetch(`/status/${jobId}`);

    if (!res.ok) {
      console.error("Status fetch failed");
      clearInterval(pollInterval);
      return;
    }

    const j = await res.json();
    document.getElementById("statusText").innerText = j.message || j.status || "working";
    document.getElementById("progressBar").value = j.progress || 0;

    if (j.status === "done") {
      clearInterval(pollInterval);
      displayResults(j.result);
    } else if (j.status === "error") {
      clearInterval(pollInterval);
      alert("Job error: " + j.error);
    }
  }, 2000);
}

function displayResults(result) {
  const div = document.getElementById("results");
  div.innerHTML = "";

  if (!result || !result.outputs) {
    div.innerText = "No outputs returned.";
    return;
  }

  result.outputs.forEach(item => {
    const p = document.createElement("div");
    p.className = "output-item";

    const img = document.createElement("img");

    // USE PUBLIC URL returned from backend
    img.src = item.thumbnail_url || item.url;
    img.alt = "Generated image";
    img.width = 360;

    const full = document.createElement("a");
    full.href = item.url;
    full.innerText = "Download Full Image";
    full.setAttribute("download", "");

    const meta = document.createElement("pre");
    meta.innerText = JSON.stringify(item.meta, null, 2);

    p.appendChild(img);
    p.appendChild(full);
    p.appendChild(meta);
    div.appendChild(p);
  });

  document.getElementById("statusText").innerText = "Done";
  document.getElementById("progressBar").value = 100;
}
