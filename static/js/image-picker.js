/* Image picker with thumbnails. Knows nothing about uploads or progress.
   Usage: const picker = createImagePicker(fileInputEl, gridEl);
          picker.count()  picker.files()  picker.clear() */
function createImagePicker(fileInput, previewGrid) {
    const items = [];  // each entry: { file, url, badge, el }

    // Copy our list back into the real file input, so the form uploads the right files
    function syncInput() {
        const dt = new DataTransfer();
        items.forEach(it => dt.items.add(it.file));
        fileInput.files = dt.files;
    }

    function renumber() {
        items.forEach((it, i) => { it.badge.textContent = i + 1; });
    }

    function removeItem(item) {
        URL.revokeObjectURL(item.url);
        item.el.remove();  // remove only this thumbnail, so the others do not flicker
        items.splice(items.indexOf(item), 1);
    }

    function addItem(file) {
        const url = URL.createObjectURL(file);

        const el = document.createElement('div');
        el.className = 'preview-item';

        const img = document.createElement('img');
        img.src = url;

        const badge = document.createElement('span');
        badge.className = 'preview-number';

        const btn = document.createElement('button');
        btn.type = 'button';
        btn.className = 'remove-file-btn preview-remove';
        btn.textContent = '×';

        el.append(img, badge, btn);
        previewGrid.appendChild(el);

        const item = { file, url, badge, el };
        items.push(item);

        btn.onclick = () => {
            removeItem(item);
            syncInput();
            renumber();
        };
    }

    fileInput.addEventListener('change', () => {
        for (const file of fileInput.files) {
            const duplicate = items.some(it =>
                it.file.name === file.name &&
                it.file.size === file.size &&
                it.file.lastModified === file.lastModified
            );
            if (!duplicate) addItem(file);
        }
        syncInput();
        renumber();
    });

    return {
        count: () => items.length,
        files: () => items.map(it => it.file),
        clear: () => { items.slice().forEach(removeItem); syncInput(); },
    };
}
