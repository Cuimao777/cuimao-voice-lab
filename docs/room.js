"use strict";
(() => {
  const $ = id => document.getElementById(id);
  const all = window.STUDY_CLIPS;
  const audio = $("sound");
  const base = "https://github.com/Cuimao777/cuimao-voice-lab";
  const params = new URLSearchParams(location.search);
  const initial = all.find(t => t.id === params.get("clip"));
  const copy = {
    en: {
      report: "Report", series: "Listening study 01", title: "One voice, three languages.",
      description: "18 synthetic clips. Compare the same late-night broadcast, then listen for laughter, breath and anger.",
      first: "First PCM", complete: "To EOF", raw: "Raw duration", loudness: "Edited level",
      scenes: "Scenes", intensity: "Intensity", tag: "Explicit", playall: "Play set", stop: "Stop set",
      radio: "Late-night radio", acting: "Three ways to tell a story", styles: "LAUGH / WHISPER / SHOUT",
      timing: "Times start at the local speech request. The waveform and playhead follow the edited clip. Each waveform has its own scale. Level is measured on the edited WAV.",
      methods: "Deployment & methods", privacy: "Synthetic audio only · No microphone or live inference",
      caution: "This scripted comparison contains profanity and shouting. Start with the volume low. Select a language or intensity to play it across the grid.",
      consent: "Show the 12 explicit clips", section: "Intensity study", play: "Play", pause: "Pause",
      prev: "Previous clip", next: "Next clip", seek: "Playback position", zh: "Mandarin", en: "English", ja: "Japanese",
      error: "Playback failed. Try the WAV or MP3 link.", page: "Listening room"
    },
    zh: {
      report: "研究报告", series: "听感实验 01", title: "同一个声音，三种语言。",
      description: "18 条合成样音。先听三种语言里的同一场夜雨，再听笑场、耳语和怒吼。",
      first: "首包", complete: "整句生成", raw: "原始时长", loudness: "成品响度",
      scenes: "场景试听", intensity: "情绪对照", tag: "含粗口", playall: "连听本组", stop: "停止连听",
      radio: "深夜电台", acting: "三段表演", styles: "笑场 / 耳语 / 欢呼",
      timing: "从本机发送合成请求开始计时。进度条和波形对应剪辑后的音频，每条单独缩放。响度按成品 WAV 测量。",
      methods: "部署与测量方法", privacy: "仅播放合成音频，无需麦克风，不调用推理服务",
      caution: "本组为表演台词，含粗口和高声喊叫，建议先调低音量。点语言可连听四档情绪，点情绪可连听三种语言。",
      consent: "显示 12 条含粗口的对照样音", section: "情绪对照", play: "播放", pause: "暂停",
      prev: "上一条", next: "下一条", seek: "播放进度", zh: "中文", en: "英语", ja: "日语",
      error: "播放失败，请试试右上角的 WAV 或 MP3 链接。", page: "试听室"
    }
  };
  let locale = ["zh", "en"].includes(params.get("lang")) ? params.get("lang") :
    (navigator.language.toLowerCase().startsWith("zh") ? "zh" : "en");
  const tr = key => copy[locale][key];
  const icon = name => '<svg aria-hidden="true"><use href="#i-' + name + '"/></svg>';
  const scene = all.filter(t => !t.explicit), intense = all.filter(t => t.explicit);
  let current = initial && !initial.explicit ? initial : scene[0];
  let showingIntensity = Boolean(initial?.explicit || params.get("set") === "intensity");
  let unlocked = false, queue = [], series = false, timer, raf, pending = initial?.explicit ? initial : null;
  let revision = 0;
  const available = () => showingIntensity && unlocked ? intense : scene;
  const name = t => t.explicit ? t[locale] : tr(t.lang) + " · " + t[locale];
  const fullName = t => tr(t.lang) + " · " + t[locale];

  function mark() {
    const playing = !audio.paused && !audio.ended;
    $("play").innerHTML = icon(playing ? "pause" : "play");
    $("play").setAttribute("aria-label", tr(playing ? "pause" : "play"));
    $("sequence").setAttribute("aria-pressed", String(series));
    $("sequence").querySelector("span").textContent = tr(series ? "stop" : "playall");
    for (const btn of document.querySelectorAll("[data-id]")) {
      const active = btn.dataset.id === current.id;
      btn.classList.toggle("active", active);
      if (active) btn.setAttribute("aria-current", "true");
      else btn.removeAttribute("aria-current");
      btn.querySelector(".playmark").innerHTML = icon(active && playing ? "pause" : "play");
    }
  }
  function progress() {
    const duration = Number.isFinite(audio.duration) ? audio.duration : current.sec;
    const pos = Math.min(1, audio.currentTime / (duration || 1));
    $("seek").value = Math.round(pos * 1000);
    $("mask").setAttribute("width", pos * 1152);
    for (const attr of ["x1","x2"]) $("cursor").setAttribute(attr, pos * 1152);
    $("clock").textContent = audio.currentTime.toFixed(1) + " / " + duration.toFixed(1) + " s";
    $("seek").setAttribute("aria-valuetext", $("clock").textContent);
  }
  function animate() {
    progress();
    if (!audio.paused && !audio.ended) raf = requestAnimationFrame(animate);
  }
  function renderPlayer() {
    $("lang").textContent = current.lang.toUpperCase();
    $("take").textContent = current.take;
    $("playing-title").textContent = current[locale];
    $("words").lang = current.lang;
    $("words").textContent = current.text.replace(/\[.*?\]\s*/g, "");
    $("first").textContent = current.ttfa.toFixed(1) + " ms";
    $("wall").textContent = current.complete.toFixed(1) + " ms";
    $("raw").textContent = current.rawSec.toFixed(2) + " s";
    $("loudness").textContent = current.lufs.toFixed(1) + " LUFS";
    for (const ext of ["mp3","wav"]) $(ext).href = "audio/" + current.id + "." + ext;
    const d = current.wave.map((v, i) => {
      const h = Math.max(1, v * .41);
      return "M" + (i*6+3) + " " + (42-h) + "v" + (2*h);
    });
    $("bars").setAttribute("d",d.join(""));
    progress();
    mark();
  }
  function stopSeries() {
    clearTimeout(timer);
    queue = [];
    series = false;
    mark();
  }
  function error() {
    stopSeries();
    $("error").textContent = tr("error");
    $("error").hidden = false;
  }
  async function play() {
    const version = revision;
    $("error").hidden = true;
    try { await audio.play(); }
    catch (e) { if (version === revision && e.name !== "AbortError") error(); }
  }
  function choose(track, start = false) {
    if (!available().includes(track)) return;
    revision++;
    audio.pause();
    current = track;
    $("error").hidden = true;
    audio.src = "audio/" + current.id + ".mp3";
    audio.load();
    renderPlayer();
    if (start) play();
  }
  function toggle() {
    if (audio.paused) {
      if (audio.ended) { stopSeries(); audio.currentTime = 0; }
      play();
    } else audio.pause();
  }
  function run(arr) {
    stopSeries();
    if (!arr.length || arr.some(t => !available().includes(t))) return;
    series = true;
    queue = arr.slice(1);
    choose(arr[0], true);
  }
  function skip(offset) {
    const set = available();
    const index = (set.indexOf(current) + offset + set.length) % set.length;
    stopSeries();
    choose(set[index], true);
  }
  function miniature(track) {
    let d = "";
    for (let k = 0; k < 48; k++) {
      const h = Math.max(1, Math.max(...track.wave.slice(k*4,k*4+4)) * .16);
      d += "M" + (1+2*k) + " " + (17-h) + "v" + (h*2);
    }
    return '<svg class="miniplot" viewBox="0 0 96 34" preserveAspectRatio="none" aria-hidden="true"><path d="' +
      d + '" stroke="#788677" stroke-width="1.2" fill="none"/></svg>';
  }
  function clipButton(t) {
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.id = t.id;
    button.className = t.explicit ? "cell" : "row";
    button.setAttribute("aria-label", fullName(t) + " · " + t.sec.toFixed(2) + " s");
    const duration = "<small>" + t.sec.toFixed(2) + "s</small>";
    const body = t.explicit ? "<span><b>" + t[locale] + "</b>" + duration + "</span>" :
      "<span><b>" + name(t) + "</b><em>" + t[locale + "Note"] + "</em></span>" + miniature(t) + duration;
    button.innerHTML = '<span class="playmark"></span>' + body;
    button.onclick = () => {
      stopSeries();
      if (current === t) toggle();
      else choose(t, true);
    };
    return button;
  }
  function batchButton(label, arr) {
    const btn = document.createElement("button");
    btn.className = "run";
    btn.type = "button";
    btn.innerHTML = icon("play") + label;
    btn.setAttribute("aria-label", tr("play") + " " + label + " × " + arr.length);
    btn.onclick = () => run(arr);
    return btn;
  }
  function renderList() {
    const list = $("list");
    list.replaceChildren();
    $("clean").setAttribute("aria-pressed", String(!showingIntensity));
    $("explicit").setAttribute("aria-pressed", String(showingIntensity));
    $("sequence").hidden = showingIntensity && !unlocked;
    if (!showingIntensity) {
      const grid = document.createElement("div");
      grid.className = "scenes";
      for (const [title, note, items] of [
        [tr("radio"), "ZH / EN / JA", scene.slice(0, 3)],
        [tr("acting"), tr("styles"), scene.slice(3)]
      ]) {
        const col = document.createElement("section");
        col.innerHTML = '<div class="group-title"><h2>' + title + "</h2><span>" + note + "</span></div>";
        col.append(...items.map(clipButton));
        grid.append(col);
      }
      list.append(grid);
    } else {
      const warning = document.createElement("div");
      warning.innerHTML = '<p class="warning">' + tr("caution") + "</p>";
      list.append(warning);
      if (!unlocked) {
        warning.className = "consent";
        const accept = document.createElement("button");
        accept.id = "accept";
        accept.type = "button";
        accept.textContent = tr("consent");
        accept.onclick = () => {
          unlocked = true;
          stopSeries();
          renderList();
          choose(pending || intense[0]);
          pending = null;
          $("play").focus({preventScroll:true});
        };
        warning.append(accept);
      } else {
        const grid = document.createElement("div");
        grid.className = "matrix";
        grid.append(document.createElement("span"));
        for (let i=0; i<4; i++) grid.append(batchButton(intense[i][locale], intense.filter(t => t.level === i)));
        for (const lang of ["zh","en","ja"]) {
          const group = intense.filter(t => t.lang === lang);
          grid.append(batchButton(tr(lang), group), ...group.map(clipButton));
        }
        list.append(grid);
      }
    }
    mark();
  }
  function switchSet(value) {
    if (showingIntensity === value) return;
    stopSeries();
    audio.pause();
    showingIntensity = value;
    renderList();
    if (!value) choose(scene[0]);
    else if (unlocked) choose(intense[0]);
  }
  function translate() {
    document.documentElement.lang = locale === "zh" ? "zh-CN" : "en";
    document.title = "Cuimao Voice Lab · " + tr("page");
    for (const el of document.querySelectorAll("[data-tr]")) el.textContent = tr(el.dataset.tr);
    $("locale").textContent = locale === "en" ? "中文" : "EN";
    $("paper").href = base + (locale === "zh" ? "/blob/main/README.zh-CN.md" : "/blob/main/README.md");
    $("methods").href = base + "/tree/main/deployment" + (locale === "zh" ? "#zh" : "#en");
    for (const [id,key] of [["previous","prev"],["next","next"],["seek","seek"]]) $(id).setAttribute("aria-label",tr(key));
    if (!$("error").hidden) $("error").textContent = tr("error");
    renderList();
    renderPlayer();
  }
  $("locale").onclick = () => { locale = locale === "en" ? "zh" : "en"; translate(); };
  $("clean").onclick = () => switchSet(false);
  $("explicit").onclick = () => switchSet(true);
  $("play").onclick = toggle;
  $("previous").onclick = () => skip(-1);
  $("next").onclick = () => skip(1);
  $("sequence").onclick = () => {
    if (series) { stopSeries(); audio.pause(); }
    else run(available());
  };
  $("seek").oninput = () => {
    clearTimeout(timer);
    if (audio.ended) stopSeries();
    audio.currentTime = Number($("seek").value) / 1000 * (audio.duration || current.sec);
    progress();
  };
  audio.onplay = () => { cancelAnimationFrame(raf); animate(); mark(); };
  audio.onpause = () => { cancelAnimationFrame(raf); progress(); mark(); };
  audio.onloadedmetadata = audio.ontimeupdate = progress;
  audio.onerror = error;
  audio.onended = () => {
    if (!queue.length) stopSeries();
    else timer = setTimeout(() => choose(queue.shift(), true), 515);
  };
  translate();
  choose(current);
})();
