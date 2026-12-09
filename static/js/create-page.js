/* Wires the Create page together: picker + form + progress + popup.
   Needs, loaded before it: bootstrap, image-picker.js, job-progress.js, script-writer.js, reveal-toggle.js */
(function () {
    const $ = (id) => document.getElementById(id);
    const form = $('myDropzone');
    const textInput = $('textInput');
    const submitBtn = $('submitBtn');
    const errorBox = $('errorBox');
    const doneModal = new bootstrap.Modal($('doneModal'));

    const picker = createImagePicker($('fileInput'), $('previewGrid'));

    function showError(message) {
        errorBox.textContent = message;
        errorBox.classList.remove('d-none');
    }

    function enableSubmit() {
        submitBtn.disabled = false;
        submitBtn.textContent = 'Create Reel';
    }

    const progress = createJobProgress(
        { panel: $('progressPanel'), bar: $('progressBar'), message: $('progressMessage'), percent: $('progressPercent') },
        {
            onDone() {
                enableSubmit();
                doneModal.show();
                picker.clear();
                textInput.value = '';
                progress.reset();
            },
            onFailed(message) { enableSubmit(); progress.hide(); showError(message); },
            onMissing() { enableSubmit(); showError('Could not find your reel. Please try again.'); },
        }
    );

    createRevealToggle($('aiToggle'), $('aiPanel'));  // AI features stay hidden until the switch is on

    createScriptWriter(
        { button: $('writeScriptBtn'), tone: $('toneSelect'), topic: $('topicInput'), output: textInput },
        {
            getFiles: picker.files,
            maxImages: parseInt($('writeScriptBtn').dataset.maxImages, 10),
            onStart: () => errorBox.classList.add('d-none'),
            onError: showError,
        }
    );

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        errorBox.classList.add('d-none');

        if (picker.count() === 0) { showError('Please select at least one image.'); return; }
        if (!textInput.value.trim()) { showError('Please enter the text for the voice.'); return; }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Uploading...';
        progress.showUploading();

        try {
            const res = await fetch('/create', { method: 'POST', body: new FormData(form) });
            let data = {};
            try { data = await res.json(); } catch (err) { /* not JSON */ }

            if (!res.ok) {
                enableSubmit();
                progress.hide();
                showError(data.error || (res.status === 413
                    ? 'Your files are too large. Please upload fewer or smaller images.'
                    : 'Upload failed. Please try again.'));
                return;
            }
            submitBtn.textContent = 'Creating your reel...';
            progress.watch(data.job_id);
        } catch (err) {
            enableSubmit();
            progress.hide();
            showError('Could not reach the server. Please try again.');
        }
    });
})();
