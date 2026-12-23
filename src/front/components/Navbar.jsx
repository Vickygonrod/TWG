import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import "../styles/navbar.css";
import logo from "../images/logo.png";
import { useTranslation } from "react-i18next";
import LanguageSwitcher from "./LanguageSwitcher.jsx";
import { getRetreatPath } from "../data/retreatPaths.js";
import { getFreeResourcesPath } from "../data/freeResourcePaths.js";
import { getEbookPath } from "../data/ebookPaths.js";
export const Navbar = () => {

    const { t, i18n } = useTranslation();
    const location = useLocation();

    const [isNavCollapsed, setIsNavCollapsed] = useState(true);

    const handleNavCollapse = () =>
        setIsNavCollapsed(!isNavCollapsed);

    // Determinar si estamos dentro del blog

    const isEnglishBlog =
        location.pathname === "/en/blog" ||
        location.pathname.startsWith("/en/blog/");

    const isSpanishBlog =
        location.pathname === "/blog" ||
        location.pathname.startsWith("/blog/");

    // Determinar el idioma actual

    const isEnglish = isEnglishBlog
        ? true
        : isSpanishBlog
            ? false
            : (i18n.resolvedLanguage || i18n.language || "es")
                .toLowerCase()
                .startsWith("en");

    const blogPath = isEnglish ? "/en/blog" : "/blog";

    return (

        <nav className="navbar navbar-expand-lg navbar-light bg-light">

            <div className="container-fluid">

                {/* LOGO */}

                <Link to="/" className="navbar-brand">

                    <img
                        src={logo}
                        alt="The Women's Ground"
                        className="navbar-logo"
                    />

                </Link>

                {/* MENÚ HAMBURGUESA */}

                <button
                    className="navbar-toggler"
                    type="button"
                    data-bs-toggle="collapse"
                    data-bs-target="#navbarNav"
                    aria-controls="navbarNav"
                    aria-expanded={!isNavCollapsed ? "true" : "false"}
                    aria-label="Toggle navigation"
                    onClick={handleNavCollapse}
                >

                    <span className="navbar-toggler-icon"></span>

                </button>

                {/* NAVEGACIÓN */}

                <div
                    className={`${isNavCollapsed ? 'collapse' : ''} navbar-collapse justify-content-end`}
                    id="navbarNav"
                >

                    <div className="navbar-nav">

                       <Link
                            to={getRetreatPath(isEnglish ? "en" : "es")}
                            className="nav-link"
                        >

                            <span className="text">
                                {t('navbar_retreat')}
                            </span>

                        </Link>

                        <Link
                            to={getEbookPath(
                                i18n.resolvedLanguage || i18n.language
                            )}
                            className="nav-link"
                        >
                            <span className="text">
                                {t("navbar")}
                            </span>
                        </Link>

                        <Link to="/eventshub" className="nav-link">

                            <span className="text">
                                {t('navbar_events')}
                            </span>

                        </Link>

                        {/* BLOG */}

                        <Link to={blogPath} className="nav-link">

                            <span className="text">
                                Blog
                            </span>

                        </Link>

                        <Link
                            to={getFreeResourcesPath(i18n.resolvedLanguage || i18n.language)}
                            className="nav-link"
                        >
                            <span className="text">
                                {t("navbar_free_resources")}
                            </span>
                        </Link>

                        <Link to="/contact" className="nav-link">

                            <span className="text">
                                {t('navbar_contact')}
                            </span>

                        </Link>

                        {/* SELECTOR DE IDIOMA */}

                        <div className="languageSwitcher d-flex align-items-center ms-lg-3">

                            <LanguageSwitcher />

                        </div>

                    </div>

                </div>

            </div>

        </nav>

    );

};