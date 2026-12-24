// Small progressive enhancement: show the selected file name and keep the
// validate panel usable on mobile. No dependencies.
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll('input[type="file"]').forEach(function (input) {
    input.addEventListener("change", function () {
      if (input.files && input.files.length) {
        input.setAttribute("title", input.files[0].name);
      }
    });
  });
});
