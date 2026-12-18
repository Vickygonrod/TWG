import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";
import "../styles/blogStyle.css";
import { SEO } from "../components/SEO.jsx";

export const categories = {
    creativity: {
        es: "Creatividad",
        en: "Creativity"
    },
    creative_wellbeing: {
        es: "Bienestar creativo",
        en: "Creative wellbeing"
    },
    creative_habits: {
        es: "Hábitos creativos",
        en: "Creative habits"
    },
    journaling: {
        es: "Journaling",
        en: "Journaling"
    },
    play_movement: {
        es: "Juego y movimiento",
        en: "Play & movement"
    },
    art_expression: {
        es: "Arte y expresión",
        en: "Art & expression"
    },
    retreats: {
        es: "Retiros y experiencias",
        en: "Retreats & experiences"
    }
};

export const Blog = ({ language = "es" }) => {

    const { i18n } = useTranslation();

    const [posts, setPosts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(false);
    const [selectedCategory, setSelectedCategory] = useState("all");

    const isEnglish = language === "en";

    const copy = {
        title: isEnglish
            ? "A more creative life."
            : "Una vida más creativa.",

        description: isEnglish
            ? "Ideas, reflections and tools to create without expectations, play without excuses and enjoy life without guilt."
            : "Ideas, reflexiones y herramientas para crear sin expectativas, jugar sin excusas y disfrutar sin culpa.",

        all: isEnglish ? "All articles" : "Todos los artículos",

        read: isEnglish ? "Read article" : "Leer artículo",

        by: isEnglish ? "By" : "Por",

        loading: isEnglish
            ? "Loading articles..."
            : "Cargando artículos...",

        error: isEnglish
            ? "We couldn't load the articles."
            : "No hemos podido cargar los artículos.",

        empty: isEnglish
            ? "No articles available yet."
            : "Todavía no hay artículos disponibles."
    };

    // El idioma del blog depende de su URL
    useEffect(() => {

        i18n.changeLanguage(language);
        setSelectedCategory("all");

    }, [language, i18n]);

    // Cargar artículos publicados
    useEffect(() => {

        const controller = new AbortController();

        setLoading(true);
        setError(false);
        setPosts([]);

        const loadPosts = async () => {

            try {

                const backendUrl = import.meta.env.VITE_BACKEND_URL
                    .replace(/\/+$/, "");

                const response = await fetch(
                    `${backendUrl}/api/blog/${language}`,
                    { signal: controller.signal }
                );

                if (!response.ok) {
                    throw new Error("Unable to load articles");
                }

                const data = await response.json();

                if (!controller.signal.aborted) {
                    setPosts(data);
                }

            } catch (error) {

                if (error.name !== "AbortError") {
                    setError(true);
                }

            } finally {

                if (!controller.signal.aborted) {
                    setLoading(false);
                }

            }
        };

        loadPosts();

        return () => controller.abort();

    }, [language]);

    // Mostrar solo categorías con artículos
    const availableCategories = [
        ...new Set(
            posts
                .map(post => post.category)
                .filter(Boolean)
        )
    ];

    const filteredPosts = selectedCategory === "all"
        ? posts
        : posts.filter(
            post => post.category === selectedCategory
        );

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

    return (

        <main className="twg-blog">
            <SEO
                title={`${copy.title} | The Women's Ground`}
                description={copy.description}
                canonical={isEnglish ? "/en/blog" : "/blog"}
                pageLanguage={language}
                alternates={{
                    es: "/blog",
                    en: "/en/blog"
                }}
            />

            {/* HERO */}

            <section className="twg-blog-hero">

                <div className="twg-blog-container">

                    <span className="twg-blog-eyebrow">
                        The Women's Ground · Blog
                    </span>

                    <h1>{copy.title}</h1>

                    <p>{copy.description}</p>

                    <span className="twg-blog-philosophy">
                        Play. Move. Create.
                    </span>

                </div>

            </section>

            {/* ARTÍCULOS */}

            <section className="twg-blog-list">

                <div className="twg-blog-container">

                    {/* FILTROS */}

                    <div className="twg-blog-filters">

                        <button
                            type="button"
                            className={
                                selectedCategory === "all"
                                    ? "active"
                                    : ""
                            }
                            aria-pressed={selectedCategory === "all"}
                            onClick={() => setSelectedCategory("all")}
                        >
                            {copy.all}
                        </button>

                        {availableCategories.map(category => (

                            <button
                                type="button"
                                key={category}
                                className={
                                    selectedCategory === category
                                        ? "active"
                                        : ""
                                }
                                aria-pressed={
                                    selectedCategory === category
                                }
                                onClick={() =>
                                    setSelectedCategory(category)
                                }
                            >

                                {categories[category]?.[language]
                                    || category}

                            </button>

                        ))}

                    </div>

                    {/* ESTADOS */}

                    {loading && <p role="status">{copy.loading}</p>}

                    {error && <p role="alert">{copy.error}</p>}

                    {!loading && !error && !filteredPosts.length && (
                        <p>{copy.empty}</p>
                    )}

                    {/* GRID */}

                    <div className="twg-blog-grid">

                        {filteredPosts.map(post => (

                            <article
                                className="twg-blog-card"
                                key={post.id}
                            >

                                {post.image_url && (

                                    <Link
                                        to={post.url_path}
                                        className="twg-blog-image-link"
                                    >

                                        <img
                                            src={post.image_url}
                                            alt={post.image_alt || post.title}
                                            className="twg-blog-card-image"
                                            loading="lazy"
                                        />

                                    </Link>

                                )}

                                <div className="twg-blog-card-content">

                                    <span className="twg-blog-category">

                                        {categories[post.category]?.[language]
                                            || post.category}

                                    </span>

                                    <h2>

                                        <Link to={post.url_path}>
                                            {post.title}
                                        </Link>

                                    </h2>

                                    <p className="twg-blog-meta">

                                        {copy.by} {post.author}

                                        {post.published_at && (
                                            <>
                                                {" · "}
                                                {formatDate(post.published_at)}
                                            </>
                                        )}

                                    </p>

                                    <p className="twg-blog-excerpt">
                                        {post.excerpt}
                                    </p>

                                    <Link
                                        to={post.url_path}
                                        className="twg-blog-read-more"
                                    >
                                        {copy.read} →
                                    </Link>

                                </div>

                            </article>

                        ))}

                    </div>

                </div>

            </section>

        </main>

    );

};

export default Blog;