import { useEffect } from "react";
import { useTranslation } from "react-i18next";

const SITE_URL = "https://www.thewomensground.com";
const SITE_NAME = "The Women's Ground";

export const SEO = ({
    title = SITE_NAME,
    description,
    image,
    canonical,
    noIndex = false,
    type = "website",
    structuredData = null,
    alternates = null,
    pageLanguage = null
}) => {
    const { i18n } = useTranslation();

    const language = (
    pageLanguage ||
    i18n.resolvedLanguage ||
    i18n.language ||
    "es"
).toLowerCase().startsWith("en") ? "en" : "es";

    useEffect(() => {
        const titleElement = document.querySelector("title");

        const previousTitle =
            titleElement?.getAttribute("data-twg-default-title")
            || document.title;

        titleElement?.removeAttribute("data-twg-default-title");
        const previousLang = document.documentElement.lang;
        const cleanups = [];

        const setTag = (tagName, selector, attributes) => {
            let element = document.head.querySelector(selector);
            const existed = Boolean(element);
            const serverGenerated =
            element?.hasAttribute("data-twg-server-seo");

        const defaultContent =
            element?.getAttribute("data-twg-default-content");

            if (!element) {
                element = document.createElement(tagName);
                document.head.appendChild(element);
            }

            const previousAttributes = {};

            Object.entries(attributes).forEach(([key, value]) => {
                previousAttributes[key] = element.getAttribute(key);
                element.setAttribute(key, value);
            });

            cleanups.push(() => {
                if (!existed) {

                    element.remove();

                } else if (serverGenerated) {

                    if (defaultContent != null) {

                        element.setAttribute("content", defaultContent);

                        element.removeAttribute("data-twg-server-seo");

                        element.removeAttribute("data-twg-default-content");

                    } else {

                        element.remove();

                    }

                } else {
                    Object.entries(previousAttributes).forEach(
                        ([key, value]) => {
                            if (value === null) {
                                element.removeAttribute(key);
                            } else {
                                element.setAttribute(key, value);
                            }
                        }
                    );
                }
            });
        };

        const setMeta = (attribute, name, content) => {
            if (!content) return;

            setTag(
                "meta",
                `meta[${attribute}="${name}"]`,
                {
                    [attribute]: name,
                    content
                }
            );
        };

        const absoluteUrl = (url) =>
            new URL(url, SITE_URL).href;

        const pageUrl = canonical
            ? absoluteUrl(canonical)
            : null;

        const imageUrl = image
            ? absoluteUrl(image)
            : null;

        // Basic SEO
        document.title = title;
        document.documentElement.lang = language;

        setMeta("name", "description", description);

        setMeta(
            "name",
            "robots",
            noIndex ? "noindex, follow" : "index, follow"
        );

        // Canonical URL
        if (pageUrl && !noIndex) {
            setTag(
                "link",
                'link[rel="canonical"]',
                {
                    rel: "canonical",
                    href: pageUrl
                }
            );
        }
        // Hreflang

        if (alternates && !noIndex) {

            Object.entries(alternates).forEach(
                ([lng, alternatePath]) => {

                    if (!alternatePath) return;

                    setTag(
                        "link",
                        `link[rel="alternate"][hreflang="${lng}"]`,
                        {
                            rel: "alternate",
                            hreflang: lng,
                            href: absoluteUrl(alternatePath)
                        }
                    );

                }
            );

        }

        // Open Graph
        setMeta("property", "og:title", title);
        setMeta("property", "og:description", description);
        setMeta("property", "og:type", type);
        setMeta("property", "og:site_name", SITE_NAME);
        setMeta("property", "og:url", pageUrl);
        setMeta("property", "og:image", imageUrl);

        setMeta(
            "property",
            "og:locale",
            language === "en" ? "en_GB" : "es_ES"
        );

        // Twitter / X
        setMeta(
            "name",
            "twitter:card",
            imageUrl ? "summary_large_image" : "summary"
        );

        setMeta("name", "twitter:title", title);
        setMeta("name", "twitter:description", description);
        setMeta("name", "twitter:image", imageUrl);

        // Structured data

        let schemaScript = document.getElementById("twg-page-schema");

        if (structuredData && !noIndex) {

            if (!schemaScript) {

                schemaScript = document.createElement("script");

                schemaScript.type = "application/ld+json";

                schemaScript.id = "twg-page-schema";

                document.head.appendChild(schemaScript);

            }

            schemaScript.textContent = JSON.stringify(structuredData);

        } else if (schemaScript) {

            schemaScript.remove();
            schemaScript = null;

        }

        // Cleanup when leaving the page
        return () => {
            document.title = previousTitle;
            document.documentElement.lang = previousLang;

            cleanups.reverse().forEach(cleanup => cleanup());

            if (schemaScript) {
                schemaScript.remove();
            }
        };

    }, [
        title,
        description,
        image,
        canonical,
        noIndex,
        type,
        structuredData,
        language,
        alternates
    ]);

    return null;
};
