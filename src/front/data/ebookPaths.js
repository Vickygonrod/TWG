export const EBOOK_PATHS = {
    es: "/juega-a-crear",
    en: "/en/play-and-create"
};

export const getEbookPath = (language = "es") =>
    language.toLowerCase().startsWith("en")
        ? EBOOK_PATHS.en
        : EBOOK_PATHS.es;