import React, { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { useLocation, useNavigate } from "react-router-dom";
import {
    RETREAT_PATHS,
    getRetreatPath
} from "../data/retreatPaths.js";
import banderaEsp from "../images/bandera-esp.png";
import banderaIng from "../images/bandera-ing.png";

const LanguageSwitcher = () => {

    const { i18n } = useTranslation();

    const location = useLocation();
    const navigate = useNavigate();

    const requestRef = useRef(null);

    const [error, setError] = useState(false);

    // Cancelar peticiones pendientes al cambiar de página
    useEffect(() => {

        setError(false);

        return () => {
            requestRef.current?.abort();
        };

    }, [location.pathname]);

    const changeLanguage = async (event, lng) => {

        event.preventDefault();

        // Cancelar una búsqueda anterior
        requestRef.current?.abort();
        setError(false);

        const pathname = location.pathname;
        // RETIRO CREATIVO

        const normalizedPath = pathname.replace(/\/+$/, "");

        const isRetreatLanding =
            normalizedPath === RETREAT_PATHS.es ||
            normalizedPath === RETREAT_PATHS.en ||
            normalizedPath === "/retiro";

        if (isRetreatLanding) {

            navigate(
                `${getRetreatPath(lng)}${location.search}${location.hash}`
            );

            return;

        }

        const blogMatch = pathname.match(
            /^\/(en\/)?blog(?:\/([^/]+))?\/?$/
        );

        // RESTO DE LA WEB
        // Mantener el comportamiento de i18next

        if (!blogMatch) {

            i18n.changeLanguage(lng);
            return;

        }

        // BLOG

        const currentLanguage = blogMatch[1] ? "en" : "es";
        const slug = blogMatch[2];

        if (currentLanguage === lng) {
            return;
        }

        const targetBlogPath = lng === "en"
            ? "/en/blog"
            : "/blog";

        // Estamos en el listado del blog

        if (!slug) {

            navigate(targetBlogPath);
            return;

        }

        // Estamos dentro de un artículo

        const controller = new AbortController();
        requestRef.current = controller;

        try {

            const backendUrl = import.meta.env.VITE_BACKEND_URL
                .replace(/\/+$/, "");

            const response = await fetch(
                `${backendUrl}/api/blog/${currentLanguage}/${encodeURIComponent(slug)}`,
                {
                    signal: controller.signal
                }
            );

            if (controller.signal.aborted) {
                return;
            }

            // Si el artículo ya no existe
            if (response.status === 404) {

                navigate(targetBlogPath);
                return;

            }

            if (!response.ok) {
                throw new Error("Unable to load article");
            }

            const article = await response.json();

            if (controller.signal.aborted) {
                return;
            }

            // Si existe una traducción publicada

            if (
                article.alternate_url_path &&
                article.alternate_language === lng
            ) {

                navigate(article.alternate_url_path);

            } else {

                // Si no existe traducción,
                // llevar al listado del otro idioma

                navigate(targetBlogPath);

            }

        } catch (error) {

            if (error.name !== "AbortError") {

                console.error(
                    "Error changing blog language:",
                    error
                );

                setError(true);

            }

        }

    };

    return (

        <div className="flex items-center space-x-2 p-2">

            {/* BANDERA ESPAÑOLA */}

            <a
                href="#"
                onClick={(event) => changeLanguage(event, "es")}
                className="inline-block rounded-full overflow-hidden shadow-md transition-transform duration-200 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75"
                title="Cambiar a español"
                aria-label="Cambiar a español"
            >

                <img
                    src={banderaEsp}
                    alt="Bandera de España"
                    className="w-8 h-8 object-cover rounded-full"
                />

            </a>

            {/* BANDERA INGLESA */}

            <a
                href="#"
                onClick={(event) => changeLanguage(event, "en")}
                className="inline-block rounded-full overflow-hidden shadow-md transition-transform duration-200 hover:scale-105 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-opacity-75"
                title="Switch to English"
                aria-label="Switch to English"
            >

                <img
                    src={banderaIng}
                    alt="Bandera de Reino Unido"
                    className="w-8 h-8 object-cover rounded-full"
                />

            </a>

            {error && (

                <span role="alert">

                    {i18n.language?.startsWith("en")
                        ? "Please try again."
                        : "Inténtalo de nuevo."}

                </span>

            )}

        </div>

    );
};

export default LanguageSwitcher;