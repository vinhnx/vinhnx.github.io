// Opens project screenshots in a full-screen dialog. Without JavaScript,
// each thumbnail link opens the full-size image directly.
(function () {
    'use strict';

    var dialog = document.getElementById('gallery');
    var image = document.getElementById('gallery-image');
    var link = document.getElementById('gallery-link');

    document.querySelectorAll('.work-zoom').forEach(function (thumb) {
        thumb.addEventListener('click', function (event) {
            // Keep the browser's open-in-new-tab shortcuts working.
            if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) {
                return;
            }
            event.preventDefault();

            var project = thumb.closest('.work-row').querySelector('.work-title a');
            image.src = thumb.href;
            image.alt = thumb.querySelector('img').alt;
            link.href = project.href;
            link.textContent = 'Go to ' + project.textContent;
            dialog.setAttribute('aria-label', project.textContent + ' screenshot');
            dialog.showModal();
        });
    });

    // Clicks on the empty area around the image and controls close the dialog.
    dialog.addEventListener('click', function (event) {
        if (event.target === dialog) {
            dialog.close();
        }
    });

    dialog.addEventListener('close', function () {
        image.removeAttribute('src');
    });
})();
