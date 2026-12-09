/* Basic reel page: image picker + the shared form.
   Needs, loaded before it: bootstrap, image-picker.js, job-progress.js, job-form.js */
(function () {
    const picker = createImagePicker(document.getElementById('fileInput'), document.getElementById('previewGrid'));
    createJobForm({ endpoint: '/create', picker, idleLabel: 'Create Reel' });
})();
