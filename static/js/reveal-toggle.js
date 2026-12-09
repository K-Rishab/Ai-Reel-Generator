/* Switch that shows or hides a panel. Knows nothing about what is inside the panel.
   Usage: createRevealToggle(checkboxEl, panelEl) */
function createRevealToggle(checkbox, panel) {
    function update() {
        panel.classList.toggle('d-none', !checkbox.checked);
    }
    checkbox.addEventListener('change', update);
    update();  // also right after a page reload, when the browser keeps the switch state
}
