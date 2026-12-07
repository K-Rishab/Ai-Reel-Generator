/* Progress bar. Knows nothing about forms or images: give it a job id and it reports back.
   Usage: createJobProgress({panel, bar, message, percent}, {onDone, onFailed, onMissing})
          const p = ...;  p.reset();  p.showUploading();  p.watch(jobId);  p.hide();
   The state names ('done', 'failed') match core/progress.py. */
function createJobProgress(els, handlers) {
    let shown = 0;

    function render(percent, message) {
        shown = Math.max(shown, percent);  // the bar never moves backwards
        els.bar.style.width = shown + '%';
        els.bar.setAttribute('aria-valuenow', shown);
        els.percent.textContent = shown + '%';
        if (message) els.message.textContent = message;
    }

    async function poll(jobId) {
        try {
            const res = await fetch('/status/' + jobId);
            if (res.status === 404) { handlers.onMissing(); return; }
            const data = await res.json();
            render(data.percent, data.message);
            if (data.state === 'done') {
                els.bar.classList.remove('progress-bar-animated');
                handlers.onDone();
                return;
            }
            if (data.state === 'failed') { handlers.onFailed(data.message); return; }
        } catch (err) {
            // network hiccup: keep polling
        }
        setTimeout(() => poll(jobId), 1000);
    }

    return {
        showUploading() {
            shown = 0;
            els.bar.classList.add('progress-bar-animated');
            els.panel.classList.remove('d-none');
            render(0, 'Uploading your images...');
        },
        watch: poll,
        hide() { els.panel.classList.add('d-none'); },
        reset() { shown = 0; els.panel.classList.add('d-none'); },
    };
}
