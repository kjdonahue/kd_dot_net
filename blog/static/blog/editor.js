document.addEventListener('DOMContentLoaded', () => {
    const field = document.querySelector('textarea[data-media-url]');
    if (!field || !window.Jodit) return;

    const mediaUrl = field.dataset.mediaUrl;
    const originalHtml = field.value;
    const compact = ['paragraph', 'bold', 'italic', 'ul', 'link', 'image', 'dots'];
    const editor = Jodit.make(field, {
        width: '100%',
        height: 'auto',
        minHeight: 260,
        toolbarButtonSize: 'large',
        buttons: ['paragraph', 'bold', 'italic', 'ul', 'ol', 'link', 'image', 'undo', 'redo', 'source', 'fullsize'],
        buttonsMD: compact,
        buttonsSM: compact,
        buttonsXS: compact,
        sourceEditor: 'area',
        beautifyHTML: false,
        showXPathInStatusbar: false,
        askBeforePasteFromWord: false,
        imageDefaultWidth: null,
        uploader: {
            url: mediaUrl,
            headers: {'X-CSRFToken': field.form.elements.csrfmiddlewaretoken.value},
            filesVariableName: () => 'photos',
        },
        filebrowser: {
            ajax: {url: mediaUrl, method: 'GET', successStatuses: [200]},
            showFoldersPanel: false,
            editImage: false,
            contextMenu: false,
            buttons: ['filebrowser.select', 'filebrowser.filter'],
        },
    });
    editor.editor.setAttribute('aria-label', 'Post body');
    // Preserve legacy markup on metadata-only edits, even if the editor normalizes its DOM.
    const initialValue = editor.value;
    field.form.addEventListener('submit', () => {
        field.value = editor.value === initialValue ? originalHtml : editor.value;
    });
});
