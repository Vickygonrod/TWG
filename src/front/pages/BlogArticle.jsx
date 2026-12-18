import React, { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { getRetreatPath } from "../data/retreatPaths.js";
import { SEO } from "../components/SEO.jsx";

import { categories } from "./Blog.jsx";

import "../styles/blogStyle.css";

export const BlogArticle = ({ language = "es" }) => {

    const { slug } = useParams();
    const { i18n } = useTranslation();

    const [post, setPost] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    const isEnglish = language === "en";

    const blogPath = isEnglish ? "/en/blog" : "/blog";

    const copy = {
        back: isEnglish
            ? "Back to the blog"
            : "Volver al blog",

        by: isEnglish ? "By" : "Por",

        loading: isEnglish
            ? "Loading article..."
            : "Cargando artículo...",

        notFound: isEnglish
            ? "Article not found."
            : "Artículo no encontrado.",

        error: isEnglish
            ? "We couldn't load this article."
            : "No hemos podido cargar este artículo.",

        alternate: isEnglish
            ? "Leer en español"
            : "Read in English",

        retreatTitle: isEnglish
            ? "What if you gave yourself five days to create?"
            : "¿Y si te regalaras cinco días para crear?",

        retreatDescription: isEnglish
            ? "Discover our creative revitalisation retreat in Gran Canaria."
            : "Descubre nuestro retiro de revitalización creativa en Gran Canaria.",

        retreatButton: isEnglish
            ? "Discover the retreat"
            : "Descubre el retiro"
    };

    // Sincronizar el idioma de la web con la URL
    useEffect(() => {

        i18n.changeLanguage(language);

    }, [language, i18n]);

    // Cargar el artículo
    useEffect(() => {

        const controller = new AbortController();

        setLoading(true);
        setError(null);
        setPost(null);

        window.scrollTo(0, 0);

        const loadArticle = async () => {

            try {

                const backendUrl = import.meta.env.VITE_BACKEND_URL
                    .replace(/\/+$/, "");

                const response = await fetch(
                    `${backendUrl}/api/blog/${language}/${encodeURIComponent(slug)}`,
                    {
                        signal: controller.signal
                    }
                );

                if (response.status === 404) {

                    setError("notFound");
                    return;

                }

                if (!response.ok) {
                    throw new Error("Unable to load article");
                }

                const data = await response.json();

                if (!controller.signal.aborted) {
                    setPost(data);
                }

            } catch (error) {

                if (error.name !== "AbortError") {
                    setError("error");
                }

            } finally {

                if (!controller.signal.aborted) {
                    setLoading(false);
                }

            }

        };

        loadArticle();

        return () => controller.abort();

    }, [language, slug]);

    

    const formatDate = (date) => {

        if (!date) return "";

        return new Intl.DateTimeFormat(
            isEnglish ? "en-GB" : "es-ES",
            {
                day: "numeric",
                month: "long",
                year: "numeric",
                timeZone: "UTC"
            }
        ).format(new Date(date.slice(0, 10)));

    };

    // Estado de carga
    if (loading) {

        return (

            <main className="twg-blog twg-blog-message">

                <p role="status">{copy.loading}</p>

            </main>

        );

    }

    // Artículo inexistente o error de conexión
    if (error || !post) {

        return (

            <main className="twg-blog twg-blog-message">

                <h1>
                    {error === "notFound"
                        ? copy.notFound
                        : copy.error}
                </h1>

                <Link
                    to={blogPath}
                    className="twg-blog-read-more"
                >
                    ← {copy.back}
                </Link>

            </main>

        );

    }

    const siteUrl = "https://www.thewomensground.com";

    const articleUrl = `${siteUrl}${post.url_path}`;

    const alternates = {
        [language]: post.url_path
    };

    if (post.alternate_url_path) {

        alternates[post.alternate_language] =
            post.alternate_url_path;

    }

    const articleSchema = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",

        headline: post.title,

        description: post.meta_description || post.excerpt,

        ...(post.image_url && {
            image: new URL(post.image_url, siteUrl).href
        }),

        datePublished: post.published_at,

        dateModified: post.updated_at,

        inLanguage: language,

        author: {
            "@type": "Person",
            name: post.author
        },

        publisher: {
            "@type": "Organization",
            name: "The Women's Ground",
            url: siteUrl,
            logo: {
                "@type": "ImageObject",
                url: `${siteUrl}/logo.webp`
            }
        },

        mainEntityOfPage: {
            "@type": "WebPage",
            "@id": articleUrl
        },

        url: articleUrl
    };

    return (

        <main className="twg-blog twg-blog-article">

            <SEO
                title={`${post.meta_title || post.title} | The Women's Ground`}
                description={post.meta_description || post.excerpt}
                image={post.image_url}
                canonical={post.url_path}
                pageLanguage={language}
                alternates={alternates}
                structuredData={articleSchema}
                type="article"
            />

            <div className="twg-blog-container">

                {/* VOLVER AL BLOG */}

                <Link
                    to={blogPath}
                    className="twg-blog-back"
                >

                    ← {copy.back}

                </Link>

                <article>

                    {/* CABECERA */}

                    <header className="twg-article-header">

                        <span className="twg-blog-category">

                            {categories[post.category]?.[language]
                                || post.category}

                        </span>

                        <h1>{post.title}</h1>

                        {post.excerpt && (

                            <p className="twg-article-intro">
                                {post.excerpt}
                            </p>

                        )}

                        <div className="twg-article-meta">

                            <span>
                                {copy.by} {post.author}
                            </span>

                            {post.published_at && (

                                <time dateTime={post.published_at}>

                                    {formatDate(post.published_at)}

                                </time>

                            )}

                        </div>

                        {/* TRADUCCIÓN DEL ARTÍCULO */}

                        {post.alternate_url_path && (

                            <Link
                                to={post.alternate_url_path}
                                className="twg-article-language"
                                hrefLang={post.alternate_language}
                            >

                                {isEnglish ? "🇪🇸" : "🇬🇧"}

                                {" "}{copy.alternate}

                            </Link>

                        )}

                    </header>

                    {/* IMAGEN PRINCIPAL */}

                    {post.image_url && (

                        <img
                            src={post.image_url}
                            alt={post.image_alt || post.title}
                            className="twg-article-cover"
                            fetchPriority="high"
                        />

                    )}

                    {/* CONTENIDO DEL ARTÍCULO */}

                    <div className="twg-article-body">

                        <ReactMarkdown
                            remarkPlugins={[remarkGfm]}
                            skipHtml
                            components={{
                                h1: ({ children }) => (
                                    <h2>{children}</h2>
                                ),

                                img: ({ src, alt, title }) => (
                                    <img
                                        src={src}
                                        alt={alt || ""}
                                        title={title}
                                        loading="lazy"
                                    />
                                )
                            }}
                        >
                            {post.content || ""}
                        </ReactMarkdown>

                    </div>

                </article>

                {/* CTA RETIRO */}

                <section className="twg-article-cta">

                    <h2>{copy.retreatTitle}</h2>

                    <p>{copy.retreatDescription}</p>

                    <Link
                        to={getRetreatPath(language)}
                        className="twg-article-button"
                    >

                        {copy.retreatButton}

                    </Link>

                </section>

                <div className="twg-article-footer">

                    <Link
                        to={blogPath}
                        className="twg-blog-read-more"
                    >

                        ← {copy.back}

                    </Link>

                </div>

            </div>

        </main>

    );

};

export default BlogArticle;