// Phone menu toggle, copy buttons, and the demo video player. The site works without this file.
(function () {
  var btn = document.getElementById("menu-toggle");
  var links = document.getElementById("navlinks");
  var mq = window.matchMedia("(max-width: 60rem)");
  function sync() {
    if (!links || !btn) return;
    if (mq.matches) {
      if (btn.getAttribute("aria-expanded") !== "true") links.setAttribute("data-open", "false");
    } else {
      links.setAttribute("data-open", "true");
    }
  }
  if (btn && links) {
    btn.addEventListener("click", function () {
      var open = links.getAttribute("data-open") === "true";
      links.setAttribute("data-open", open ? "false" : "true");
      btn.setAttribute("aria-expanded", open ? "false" : "true");
      btn.textContent = open ? "Menu" : "Close";
    });
    if (mq.addEventListener) mq.addEventListener("change", sync);
    sync();
  }

  document.querySelectorAll(".copy-btn").forEach(function (b) {
    b.addEventListener("click", function () {
      var id = b.getAttribute("data-copy");
      var box = b.closest ? b.closest(".exchange") : null;
      var target = id ? document.getElementById(id) : (box ? box.querySelector("pre") : null);
      if (!target) return;
      var text = target.innerText;
      function done(label) { var old = b.textContent; b.textContent = label; setTimeout(function () { b.textContent = old; }, 1500); }
      function fallback() {
        var r = document.createRange(); r.selectNodeContents(target);
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(r);
        done("Selected");
      }
      try {
        navigator.clipboard.writeText(text).then(function () { done("Copied"); }, fallback);
      } catch (e) { fallback(); }
    });
  });

  // Demo videos: a.demo-btn links to an MP4. Here it opens in a player over the page;
  // without this script, or in a browser without <dialog>, the link opens the file.
  var player = null, video = null, caption = null;
  function buildPlayer() {
    player = document.createElement("dialog");
    player.className = "demo-player";
    player.setAttribute("aria-labelledby", "demo-player-title");
    video = document.createElement("video");
    video.controls = true;
    video.setAttribute("playsinline", "");
    var bar = document.createElement("div");
    bar.className = "bar";
    caption = document.createElement("p");
    caption.id = "demo-player-title";
    var close = document.createElement("button");
    close.type = "button";
    close.className = "close";
    close.textContent = "Close";
    // Stop the video at once on Close or a click outside. The dialog's own "close" event
    // arrives a moment later, by which time another demo may already be open.
    function stop() {
      video.pause();
      video.removeAttribute("src");
      video.load();
    }
    function shut() { stop(); player.close(); }
    close.addEventListener("click", shut);
    bar.appendChild(caption);
    bar.appendChild(close);
    player.appendChild(video);
    player.appendChild(bar);
    // A click on the dimmed area around the player lands on the dialog itself.
    player.addEventListener("click", function (e) { if (e.target === player) shut(); });
    // Escape closes the dialog without passing through shut().
    player.addEventListener("close", function () { if (!player.open) stop(); });
    document.body.appendChild(player);
  }
  document.querySelectorAll("a.demo-btn").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!window.HTMLDialogElement || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      if (!player) buildPlayer();
      caption.textContent = a.getAttribute("data-title") || "";
      video.src = a.href;
      player.showModal();
      var playing = video.play();
      if (playing && playing.catch) playing.catch(function () {});
    });
  });

  // Enlargeable screenshots: a.shot-link links to an image. Opens in a dialog over the page;
  // without this script, or in a browser without <dialog>, the link opens the image directly.
  var viewer = null, vImg = null, vCap = null;
  function buildViewer() {
    viewer = document.createElement("dialog");
    viewer.className = "img-viewer";
    viewer.setAttribute("aria-labelledby", "img-viewer-title");
    var frame = document.createElement("div");
    frame.className = "frame";
    vImg = document.createElement("img");
    frame.appendChild(vImg);
    var bar = document.createElement("div");
    bar.className = "bar";
    vCap = document.createElement("p");
    vCap.id = "img-viewer-title";
    var close = document.createElement("button");
    close.type = "button";
    close.className = "close";
    close.textContent = "Close";
    close.addEventListener("click", function () { viewer.close(); });
    bar.appendChild(vCap);
    bar.appendChild(close);
    viewer.appendChild(frame);
    viewer.appendChild(bar);
    viewer.addEventListener("click", function (e) { if (e.target === viewer) viewer.close(); });
    document.body.appendChild(viewer);
  }
  document.querySelectorAll("a.shot-link").forEach(function (a) {
    a.addEventListener("click", function (e) {
      if (!window.HTMLDialogElement || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      if (!viewer) buildViewer();
      var img = a.querySelector("img");
      vCap.textContent = a.getAttribute("data-title") || (img ? img.alt : "");
      vImg.src = a.href;
      vImg.alt = img ? img.alt : "";
      viewer.showModal();
    });
  });
})();

