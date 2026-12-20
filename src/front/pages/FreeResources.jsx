import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { SEO } from "../components/SEO";
import { resourceApi, resourceText, getFreeResourcesPath, getFreeResourcePath } from "../data/freeResourcePaths.js";
import "../styles/freeResources.css";

export const FreeResources = ({ language = "es" }) => {
    const { i18n } = useTranslation();
    const [items, setItems] = useState(null);
    const [error, setError] = useState(false);
    const t = (es,en) => resourceText(language, es,en);
    useEffect(() => { i18n.changeLanguage(language); }, [language, i18n]);
    useEffect(() => {
        const controller = new AbortController();
        setItems(null); setError(false);
        fetch(resourceApi + "?language=" + language, { signal: controller.signal })
            .then(r => { if (!r.ok) throw Error(); return r.json(); })
            .then(setItems).catch(e => { if (e.name !== "AbortError") setError(true); });
        return () => controller.abort();
    }, [language]);
    return <main className="fr-page">
        <SEO title={t("Recursos creativos gratuitos | The Women's Ground", "Free creative resources | The Women's Ground")} description={t("Guías y ejercicios para cultivar tu creatividad.", "Guides and exercises to nurture your creativity.")} canonical={getFreeResourcesPath(language)}/>
        <header className="fr-hero"><h1>{t("Pequeñas herramientas para una vida más creativa.", "Little tools for a more creative life.")}</h1><p>{t("Explora guías y ejercicios gratuitos para jugar, experimentar y crear a tu ritmo.", "Explore free guides and exercises to play, experiment and create at your own pace.")}</p></header>
        <section className="fr-grid">
            {error ? <p role="alert">{t("No se pudieron cargar los recursos.", "Unable to load resources.")}</p> : items === null ? <p role="status">{t("Cargando…", "Loading…")}</p> : items.length === 0 ? <p>{t("Pronto habrá nuevos recursos.", "New resources coming soon.")}</p> : items.map(item =>
                <article className="fr-card" key={item.id}>
                    {item.image_url && <img src={item.image_url} alt={item.title} loading="lazy"/>}
                    <div className="fr-card-body"><span className="fr-format">{item.file_format} · {t("Gratis", "Free")}</span><h2>{item.title}</h2><p>{item.description}</p><Link className="fr-button" to={getFreeResourcePath(language,item)}>{t("Conseguir mi recurso", "Get my resource")}</Link></div>
                </article>
            )}
        </section>
    </main>;
};
