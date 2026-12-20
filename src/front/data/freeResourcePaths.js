export const resourceLanguage = (lng) =>
    String(lng || "es").toLowerCase().startsWith("en")
        ? "en"
        : "es";

export const getFreeResourcesPath = (lng) =>
    resourceLanguage(lng) === "en"
        ? "/en/free-resources"
        : "/recursos-gratuitos";

export const getFreeResourcePath = (lng, resource) => {
    const lang = resourceLanguage(lng);

    return getFreeResourcesPath(lang) + "/" + (
        lang === "en"
            ? resource.slug_en
            : resource.slug_es
    );
};

export const resourceApi =
    (import.meta.env.VITE_BACKEND_URL || "").replace(/\/$/, "") +
    "/api/free-resources";

export const resourceText = (lang, es, en) =>
    lang === "en" ? en : es;