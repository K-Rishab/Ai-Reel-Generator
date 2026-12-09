/* The reel form: validation, upload, progress bar and the "ready" popup.
   It is the same for the basic page and the AI page. Only the endpoint and the button text differ.
   Needs, loaded before it: bootstrap, job-progress.js. The page gives it the image picker.
   Usage:
     const form = createJobForm({ endpoint: '/create', picker, idleLabel: 'Create Reel' });
     form.showError(msg);  form.clearError();
   Element ids it uses: myDropzone, textInput, submitBtn, errorBox, doneModal, progress* (see partials/). */
function createJobForm(options) {
    const $ = (id) => document.getElementById(id);
    const form = $('myDropzone');
    const textInput = $('textInput');
    const submitBtn = $('submitBtn');
    const errorBox = $('errorBox');
    const doneModal = new bootstrap.Modal($('doneModal'));
    const picker = options.picker;

    function showError(message) {
        errorBox.textContent = message;
        errorBox.classList.remove('d-none');
    }

    function clearError() {
        errorBox.classList.add('d-none');
    }

    function enableSubmit() {
        submitBtn.disabled = false;
        submitBtn.textContent = options.idleLabel;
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

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        clearError();

        if (picker.count() === 0) { showError('Please select at least one image.'); return; }
        if (!textInput.value.trim()) { showError('Please enter the text for the voice.'); return; }

        submitBtn.disabled = true;
        submitBtn.textContent = 'Uploading...';
        progress.showUploading();

        try {
            const res = await fetch(options.endpoint, { method: 'POST', body: new FormData(form) });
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

    return { showError, clearError };
}
