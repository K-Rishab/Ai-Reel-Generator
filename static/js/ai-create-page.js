/* AI reel page: image picker + the shared form + the AI script writer.
   Needs, loaded before it: bootstrap, image-picker.js, job-progress.js, job-form.js, script-writer.js */
(function () {
    const $ = (id) => document.getElementById(id);
    const picker = createImagePicker($('fileInput'), $('previewGrid'));
    const form = createJobForm({ endpoint: '/ai-create', picker, idleLabel: 'Create AI Reel' });

    createScriptWriter(
        { button: $('writeScriptBtn'), tone: $('toneSelect'), topic: $('topicInput'), output: $('textInput') },
        {
            getFiles: picker.files,
            maxImages: parseInt($('writeScriptBtn').dataset.maxImages, 10),
            onStart: form.clearError,
            onError: form.showError,
        }
    );
})();
