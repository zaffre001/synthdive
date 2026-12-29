// Copy buttons: each one copies the text of the code block named in data-copy.
// When the browser refuses clipboard access, the text is selected so it can be copied by hand.
document.querySelectorAll("button[data-copy]").forEach(function (button) {
  button.addEventListener("click", function () {
    var block = document.getElementById(button.dataset.copy);
    var select = function () {
      var range = document.createRange();
      range.selectNodeContents(block);
      var selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
    };
    if (!navigator.clipboard) {
      select();
      return;
    }
    navigator.clipboard.writeText(block.textContent).then(function () {
      var label = button.textContent;
      button.textContent = button.dataset.done;
      setTimeout(function () {
        button.textContent = label;
      }, 1600);
    }, select);
  });
});

// Only one clip plays at a time.
var clips = document.querySelectorAll("video");
clips.forEach(function (clip) {
  clip.addEventListener("play", function () {
    clips.forEach(function (other) {
      if (other !== clip) {
        other.pause();
      }
    });
  });
});
