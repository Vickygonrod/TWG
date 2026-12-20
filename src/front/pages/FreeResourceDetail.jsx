import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { SEO } from "../components/SEO";
import { ResourceDownloadForm } from "../components/ResourceDownloadForm.jsx";
import { resourceApi, resourceText, getFreeResourcesPath, getFreeResourcePath } from "../data/freeResourcePaths.js";
import "../styles/freeResources.css";

export const FreeResourceDetail = ({ language = "es" }) => {
    const { slug } = useParams();
    const { i18n } = useTranslation();
    const [item, setItem] = useState(null);
    const [error, setError] = useState(false);
    const t = (es,en) => resourceText(language, es,en);
    useEffect(() => { i18n.changeLanguage(language); }, [language, i18n]);
    useEffect(() => {
        const controller = new AbortController();
        setItem(null); setError(false);
        fetch(resourceApi + "/" + encodeURIComponent(slug) + "?language=" + language, { signal: controller.signal })
            .then(r => { if (!r.ok) throw Error(); return r.json(); })
            .then(setItem).catch(e => { if (e.name !== "AbortError") setError(true); });
        return () => controller.abort();
    }, [language, slug]);
    const back = <Link to={getFreeResourcesPath(language)}>{t("← Todos los recursos", "← All resources")}</Link>;
    if (error || !item) return <main className="fr-detail"><SEO noIndex/>{back}<p role="status">{error ? t("Recurso no disponible.", "Resource unavailable.") : t("Cargando…", "Loading…")}</p></main>;
    return <main className="fr-page"><SEO title={item.seo_title || item.title + " | The Women's Ground"} description={item.seo_description || item.description} image={item.image_url} canonical={getFreeResourcePath(language,item)}/>
        <div className="fr-detail">{back}<div className="fr-detail-grid"><div><h1>{item.title}</h1><p>{item.description}</p>{item.image_url && <img className="fr-cover" src={item.image_url} alt={item.title}/>}<Link className="fr-language" to={getFreeResourcePath(language === "es" ? "en" : "es", item)}>{t("Read in English", "Leer en español")}</Link></div><ResourceDownloadForm key={item.id + language} resource={item} language={language}/></div></div></main>;
};
