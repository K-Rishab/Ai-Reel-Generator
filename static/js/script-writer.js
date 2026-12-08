/* "Write script with AI" button. Knows nothing about the picker, the form or progress.
   Usage:
     createScriptWriter(
       { button, tone, topic, output },                 // elements
       { getFiles, maxImages, onError, onStart }        // getFiles() returns the chosen image files
     );
   It shrinks the images in the browser, sends them to POST /script, and puts the answer in `output`. */
function createScriptWriter(els, options) {
    const MAX_SIDE = 768;      // longest side, in pixels, of the images sent to the AI
    const JPEG_QUALITY = 0.8;
    const idleLabel = els.button.textContent;

    async function shrink(file) {
        const bitmap = await createImageBitmap(file);
        const scale = Math.min(1, MAX_SIDE / Math.max(bitmap.width, bitmap.height));
        const canvas = document.createElement('canvas');
        canvas.width = Math.max(1, Math.round(bitmap.width * scale));
        canvas.height = Math.max(1, Math.round(bitmap.height * scale));
        canvas.getContext('2d').drawImage(bitmap, 0, 0, canvas.width, canvas.height);
        bitmap.close();
        return new Promise((resolve, reject) =>
            canvas.toBlob(b => (b ? resolve(b) : reject(new Error('shrink failed'))), 'image/jpeg', JPEG_QUALITY));
    }

    function setBusy(busy) {
        els.button.disabled = busy;
        els.button.textContent = busy ? 'Writing your script...' : idleLabel;
    }

    els.button.addEventListener('click', async () => {
        options.onStart();
        const files = options.getFiles().slice(0, options.maxImages);
        if (files.length === 0) { options.onError('Please select at least one image first.'); return; }

        setBusy(true);
        try {
            const form = new FormData();
            for (let i = 0; i < files.length; i++) {
                form.append('files', await shrink(files[i]), String(i + 1).padStart(3, '0') + '.jpg');
            }
            form.append('tone', els.tone.value);
            form.append('topic', els.topic.value);

            const res = await fetch('/script', { method: 'POST', body: form });
            let data = {};
            try { data = await res.json(); } catch (err) { /* not JSON */ }

            if (!res.ok) { options.onError(data.error || 'Could not write the script. Please try again.'); return; }

            if (els.output.value.trim() && !confirm('Replace the text you wrote with the AI script?')) return;
            els.output.value = data.script;
            els.output.dispatchEvent(new Event('input', { bubbles: true }));
            els.output.focus();
        } catch (err) {
            options.onError('Could not write the script. Please check your connection and try again.');
        } finally {
            setBusy(false);
        }
    });
}
