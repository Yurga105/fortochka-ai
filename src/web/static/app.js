// Плеер пилотной серии: последовательное воспроизведение сцен + пословная подсветка.
const dataEl = document.getElementById("pilot-data");
const pilot = dataEl ? JSON.parse(dataEl.textContent) : null;
const subtitlesEl = document.getElementById("subtitles");
const stripEl = document.getElementById("scene-strip");
const progressBar = document.getElementById("progress-bar");
const btnPlay = document.getElementById("btn-play");
const btnPrev = document.getElementById("btn-prev");
const btnNext = document.getElementById("btn-next");

let scenes = [];
let current = 0;
let audio = null;
let playing = false;

if (pilot && pilot.episode) {
  scenes = pilot.episode.scenes.map((scene, i) => ({
    ...scene,
    audio: new Audio(pilot.scene_audio[i].audio_url),
  }));
  scenes.forEach((scene, i) => {
    const chip = document.createElement("button");
    chip.className = "chip";
    chip.textContent = String(i + 1);
    chip.title = `${scene.scene_type}: ${scene.title}`;
    chip.addEventListener("click", () => goTo(i, playing));
    stripEl.appendChild(chip);
  });
  renderScene(0);
}

function renderScene(index) {
  current = index;
  const scene = scenes[index];
  [...stripEl.children].forEach((chip, i) => chip.classList.toggle("active", i === index));
  subtitlesEl.innerHTML = "";
  scene.word_timings.forEach((wt) => {
    const span = document.createElement("span");
    span.className = "word";
    span.textContent = wt.word + " ";
    span.dataset.start = wt.start;
    span.dataset.end = wt.end;
    subtitlesEl.appendChild(span);
  });
  document.querySelectorAll("tr[data-scene]").forEach((row) =>
    row.classList.toggle("active", Number(row.dataset.scene) === index));
}

function playCurrent() {
  if (!scenes.length) return;
  audio = scenes[current].audio;
  audio.currentTime = 0;
  audio.ontimeupdate = () => {
    highlight(audio.currentTime);
    updateProgress();
  };
  audio.onended = () => {
    if (current < scenes.length - 1) {
      renderScene(current + 1);
      playCurrent();
    } else {
      playing = false;
      btnPlay.textContent = "▶";
    }
  };
  audio.play();
  playing = true;
  btnPlay.textContent = "⏸";
}

function highlight(time) {
  subtitlesEl.querySelectorAll(".word").forEach((span) => {
    const on = time >= Number(span.dataset.start) && time <= Number(span.dataset.end);
    span.classList.toggle("active", on);
  });
}

function updateProgress() {
  const done =
    scenes.slice(0, current).reduce((sum, sc) => sum + sc.duration_sec, 0) + audio.currentTime;
  const total = scenes.reduce((sum, sc) => sum + sc.duration_sec, 0);
  progressBar.style.width = total ? `${(done / total) * 100}%` : "0%";
}

function pause() {
  if (audio) audio.pause();
  playing = false;
  btnPlay.textContent = "▶";
}

function goTo(index, autoplay) {
  pause();
  renderScene(Math.max(0, Math.min(index, scenes.length - 1)));
  if (autoplay) playCurrent();
}

btnPlay.addEventListener("click", () => (playing ? pause() : playCurrent()));
btnNext.addEventListener("click", () => goTo(current + 1, playing));
btnPrev.addEventListener("click", () => goTo(current - 1, playing));

const btnRebuild = document.getElementById("btn-rebuild");
if (btnRebuild && pilot) {
  btnRebuild.addEventListener("click", async () => {
    btnRebuild.disabled = true;
    btnRebuild.textContent = "⏳ Собираю (edge-tts)...";
    try {
      const response = await fetch(`/api/episode/${pilot.episode.id}/rebuild`, { method: "POST" });
      if (!response.ok) {
        const body = await response.json().catch(() => ({}));
        throw new Error(body.detail || `HTTP ${response.status}`);
      }
      location.reload();
    } catch (error) {
      btnRebuild.textContent = `⚠️ ${error.message}`;
      btnRebuild.disabled = false;
    }
  });
}

const btnCopy = document.getElementById("btn-copy");
if (btnCopy) {
  btnCopy.addEventListener("click", async () => {
    const text = document.getElementById("deeplink").textContent.trim();
    await navigator.clipboard.writeText(text);
    btnCopy.textContent = "✓";
    setTimeout(() => (btnCopy.textContent = "Копировать"), 1500);
  });
}
