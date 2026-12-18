document.addEventListener("DOMContentLoaded", function () {

    if (
        typeof EasyMDE === "undefined" ||
        typeof DOMPurify === "undefined"
    ) {
        return;
    }

    ["content_es", "content_en"].forEach(function (fieldId) {

        const textarea = document.getElementById(fieldId);

        if (!textarea) return;

        new EasyMDE({

            element: textarea,

            spellChecker: false,
            nativeSpellcheck: true,

            forceSync: true,

            minHeight: "400px",

            autoDownloadFontAwesome: false,

            placeholder: fieldId === "content_es"
                ? "Escribe tu artículo aquí..."
                : "Write your article here...",

            toolbar: [
                "bold",
                "italic",
                "|",
                "heading-2",
                "heading-3",
                "quote",
                "|",
                "unordered-list",
                "ordered-list",
                "|",
                "link",
                "image",
                "table",
                "horizontal-rule",
                "|",
                "preview",
                "side-by-side",
                "fullscreen",
                "|",
                "undo",
                "redo"
            ],

            status: [
                "lines",
                "words",
                "cursor"
            ],

            renderingConfig: {
                singleLineBreaks: false,

                sanitizerFunction: function (html) {
                    return DOMPurify.sanitize(html);
                }
            }

        });

    });

});