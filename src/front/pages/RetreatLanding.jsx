import React, { useState, useRef, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { RetreatIncluded } from "../components/RetreatIncluded.jsx";
import { RetreatFAQ } from "../components/RetreatFAQ.jsx";
import { RetreatContact } from "../components/RetreatContact.jsx";
import { RetreatIntegrate } from "../components/RetreatRevitalisation.jsx";
import "../styles/retreatStyle.css";
import "../styles/retreatCopy.css";
import "../styles/retreatRevitalisation.css";
import heroImage from "../images/eventoplaya.webp";
import playImage from "../images/picotea.webp";
import moveImage from "../images/clasedeyogajuntoalmar.webp";
import createImage from "../images/arte.webp";
import dayImage from "../images/breatheflow.webp";
import houseImage from "../images/Surfhouse_3.jpeg";
import terraceImage from "../images/Surfhouse_5.webp";
import livingRoomImage from "../images/Surfhouse_2.jpeg";
import privateRoomImage from "../images/habIndi.webp";
import doubleRoomImage from "../images/hab2.webp";
import sharedRoomImage from "../images/hab4.webp";
import imaginateaqui from "../images/imaginateaqui.webp";
import benefits from "../images/benefits.webp";
import lalaja from "../images/lalaja.webp";
import victoria from "../images/victoriatwg.webp";
import { Link } from "react-router-dom";
import { SEO } from "../components/SEO.jsx";




import { useRetreat } from "../hooks/useRetreat.js";
import { localizeRoom, formatRetreatDates } from "../data/retreatRooms.js";

export const RetreatLanding = () => {
    const { t, i18n } = useTranslation(["retreat", "translation"]);
    const { retreat, loading, error } = useRetreat();


    // Sustituir por las imágenes reales del retiro.
   const images = {
    hero: retreat?.image_url || heroImage,
    imaginateaqui: imaginateaqui,
    play: playImage,
    move: moveImage,
    create: createImage,
    day: dayImage,
    house: houseImage,
    terrace: terraceImage,
    livingRoom: livingRoomImage,
    roomPrivate: privateRoomImage,
    roomDouble: doubleRoomImage,
    roomShared: sharedRoomImage,
    benefits: benefits,
    grancanaria: lalaja,
    victoria: victoria
};

    const activities = [
        {
            id: "play",
            title: "Play.",
            image: images.play,
            description: t(
                "retreat_play_description",
                "Explora, experimenta y diviértete sin expectativas."
            )
        },
        {
            id: "move",
            title: "Move.",
            image: images.move,
            description: t(
                "retreat_move_description",
                "Disfruta del movimiento y conecta con tus sentidos."
            )
        },
        {
            id: "create",
            title: "Create.",
            image: images.create,
            description: t(
                "retreat_create_description",
                "Crea por el simple placer de crear."
            )
        }
    ];

    const dailySchedule = [
        {
            id: "morning",
            title: t("retreat_morning", "Por la mañana"),
            description: t(
                "retreat_morning_description",
                "Movimiento, desayuno y tiempo junto al mar."
            )
        },
        {
            id: "midday",
            title: t("retreat_midday", "A mediodía"),
            description: t(
                "retreat_midday_description",
                "Comida, conversaciones y tiempo libre."
            )
        },
        {
            id: "afternoon",
            title: t("retreat_afternoon", "Por la tarde"),
            description: t(
                "retreat_afternoon_description",
                "Talleres y exploración creativa."
            )
        },
        {
            id: "evening",
            title: t("retreat_evening", "Al atardecer"),
            description: t(
                "retreat_evening_description",
                "Compartir, disfrutar y descansar."
            )
        }
    ];

   const formatStartingPrice = (options = []) => {
    const active = options.filter(option =>
        option.is_active === true &&
        Number.isFinite(Number(option.total_price)) &&
        Number(option.total_price) > 0
    );

    if (!active.length) return null;

    const currency = (active[0].currency || "EUR").toUpperCase();

    const comparable = active.filter(option =>
        (option.currency || "EUR").toUpperCase() === currency
    );

    const firstPayments = comparable.map(option => {
        const installments = Number(option.installments) || 1;

        // Utilizar el importe real de la primera cuota del backend
        const firstPayment = Number(option.installment_amounts?.[0]);

        if (Number.isFinite(firstPayment) && firstPayment > 0) {
            return firstPayment;
        }

        // Alternativa si no está disponible installment_amounts
        return Math.floor(
            Number(option.total_price) / installments
        );
    });

    const lowest = Math.min(...firstPayments);

    return new Intl.NumberFormat(
        i18n.resolvedLanguage || i18n.language || "es",
        {
            style: "currency",
            currency,
            minimumFractionDigits: 0,
            maximumFractionDigits: 2
        }
    ).format(lowest / 100);
};

    const rooms = (retreat?.rooms || []).map(rawRoom => ({
        ...localizeRoom(rawRoom, i18n.language),
        startingPrice: formatStartingPrice(rawRoom.payment_options || [])
    }));
    const isEnglish = (i18n.resolvedLanguage || i18n.language || "es").toLowerCase().startsWith("en");
    const location = (isEnglish ? retreat?.location_en : null) || retreat?.location;
    const houseName = (isEnglish ? retreat?.house_name_en : null) || retreat?.house_name;
    const houseDescription = (isEnglish ? retreat?.house_description_en : null) || retreat?.house_description;

    const [extraPhotos, setExtraPhotos] = useState([]);
    const gallery = [
        {
            src: images.hero,
            caption: t("retreat_gallery_hero", "El espíritu de nuestro retiro creativo.")
        },
        {
            src: images.imaginateaqui,
            caption: t("retreat_gallery_imagine", "Imagínate disfrutando de unos días para ti.")
        },

        ...activities.map(a => ({
            src: a.image,
            caption: `${a.title} ${a.description}`
        })),

        {
            src: images.day,
            caption: t("retreat_gallery_day", "Un momento para respirar y disfrutar a tu ritmo.")
        },
        {
            src: images.benefits,
            caption: t("retreat_gallery_benefits", "Inspiración, conexión y ligereza.")
        },
        {
            src: images.grancanaria,
            caption: t("retreat_gallery_destination", "Gran Canaria, nuestro rincón junto al mar.")
        },
        {
            src: images.house,
            caption: t("retreat_gallery_house", "La terraza de nuestra casa.")
        },
        {
            src: images.terrace,
            caption: t("retreat_gallery_terrace", "La azotea del alojamiento.")
        },
        {
            src: images.livingRoom,
            caption: t("retreat_gallery_living", "El salón y las zonas comunes.")
        },
        {
            src: images.victoria,
            caption: t("retreat_gallery_founder", "Victoria González, fundadora de The Women's Ground.")
        },

        ...rooms.flatMap(r => r.gallery),

        ...extraPhotos.map(photo => ({
            src: photo.src,
            caption: t(photo.captionKey)
        }))
    ];
    const [activePhoto, setActivePhoto] = useState(null);
    const dialogRef = useRef(null);
    const touchStart = useRef(null);
    const triggerRef = useRef(null);
    const isGalleryOpen = activePhoto !== null;
    const navigate = (direction) => setActivePhoto(i => i === null ? null : (i + direction + gallery.length) % gallery.length);
    const closeGallery = () => setActivePhoto(null);
    const photoProps = (src) => ({
        className: "retreat-clickable-photo",
        role: "button",
        tabIndex: 0,
        onClick: (e) => {
            const index = gallery.findIndex(photo => photo.src === src);
            if (index >= 0) { triggerRef.current = e.currentTarget; setActivePhoto(index); }
        },
        onKeyDown: (e) => {
            if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                e.currentTarget.click();
            }
        }
    });
    const sectionPhoto = (filename, captionKey) => {
        const src = `/${filename}`;
        const loaded = extraPhotos.some(photo => photo.src === src);
        return (
            <div className="retreat-section-photo">
                <img
                    {...(loaded ? photoProps(src) : {})}
                    src={src}
                    alt={t(captionKey)}
                    loading="lazy"
                    onLoad={() => setExtraPhotos(previous =>
                        previous.some(photo => photo.src === src)
                            ? previous
                            : [...previous, { src, captionKey }]
                    )}
                    onError={e => { e.currentTarget.hidden = true; }}
                />
            </div>
        );
    };
    useEffect(() => {
        if (!isGalleryOpen) return;
        const dialog = dialogRef.current;
        const previousOverflow = document.body.style.overflow;
        dialog.showModal();
        document.body.style.overflow = "hidden";
        return () => {
            dialog.close();
            document.body.style.overflow = previousOverflow;
            triggerRef.current?.focus();
        };
    }, [isGalleryOpen]);

    

if (loading || error || !retreat) {
    return (
        <>
            <SEO
                title={t("retreat_meta_title")}
                description={t("retreat_meta_description")}
                canonical="/retiro"
                image={heroImage}
                alternates={{
                    es: "/retiro-creativo-para-mujeres",
                    en: "/en/creative-retreat-for-women"
                }}
                pageLanguage={
                    retreatCanonical === RETREAT_PATHS.en
                        ? "en"
                        : "es"
                }
            />

            <main className="retreat-page retreat-landing-page">
                <section>
                    <p role="status">
                        {loading
                            ? t("retreat_loading", "Cargando retiro…")
                            : error || t(
                                "retreat_unavailable",
                                "Retiro no disponible"
                            )
                        }
                    </p>
                </section>

                <RetreatContact />
            </main>
        </>
    );
}

    return (
        <>

            <SEO
                title={t("retreat_meta_title")}
                description={t("retreat_meta_description")}
                canonical="/retiro"
                image={images.hero}
                alternates={{
                    es: "/retiro-creativo-para-mujeres",
                    en: "/en/creative-retreat-for-women"
                }}
                pageLanguage={
                    retreatCanonical === RETREAT_PATHS.en
                        ? "en"
                        : "es"
                }
            />
            <main className="retreat-page retreat-landing-page">

                {/* HERO */}
                <header className="retreat-hero">
                    <div className="container retreat-container">
                        <div className="row align-items-center gy-4">
                            <div className="col-12 col-md-6 retreat-hero-content">
                                <span className="retreat-eyebrow">{t("retreat_brand_name")}</span>
                                <h1 className="rt-seo-heading">{t("retreat_seo_h1")}</h1>
                                <p className="retreat-emotional-title rt-hero-promise">{t("retreat_hero_title")}<em>{t("retreat_hero_accent")}</em></p>
                                <p>{t("retreat_hero_description_generic")}</p>
                                <p>{formatRetreatDates(retreat, i18n.language)}</p>
                                <a href="#retreat-rooms" className="retreat-button">{t("retreat_hero_cta", "Descubre más sobre el retiro")}</a>
                            </div>
                            <div className="col-12 col-md-6 retreat-hero-image">
                                <img {...photoProps(images.hero)} src={images.hero} alt={t("retreat_hero_alt", "El lugar del retiro")} fetchPriority="high" />
                            </div>
                        </div>
                        <div className="row retreat-info-bar text-center">
                            <div className="col-4"><strong>{t("retreat_days_count", {count: retreat.duration_days ?? 0})}</strong><span>{t("retreat_nights_count", {count: retreat.nights ?? 0})}</span></div>
                            <div className="col-4"><strong>{location}</strong><span>{t("retreat_seaside", "Junto al mar")}</span></div>
                            <div className="col-4"><strong>Play · Move · Create</strong><span>{t("retreat_philosophy", "Nuestra filosofía")}</span></div>
                        </div>
                    </div>
                </header>

                {/* ABOUT THE RETREAT */}
                <section id="retreat-experience" className="retreat-section retreat-experience rt-about">
                    <div className="container retreat-container">
                        <div className="row align-items-center gy-4">
                            <div className="col-12 col-md-7 rt-about-copy">
                                <span className="retreat-eyebrow">01 — {t("retreat_experience")}</span>
                                <h2>{t("retreat_imagine_title")}</h2>
                                <p>{t("retreat_imagine_text")}</p>
                                <p>{t("retreat_about_2")}</p>
                                <p>{t("retreat_about_3")}</p>
                                <p className="rt-emphasis">{t("retreat_about_close")}</p>
                            </div>
                            <div className="col-12 col-md-5">
                                <img {...photoProps(images.imaginateaqui)} src={images.imaginateaqui} alt={t("retreat_gallery_imagine")} loading="lazy" />
                            </div>
                        </div>
                    </div>
                </section>

                {/* TRANSFORMATION */}
                <section className="retreat-section rt-transformation">
                    <div className="container retreat-container">
                        <div className="retreat-section-heading">
                            <span className="retreat-eyebrow">02 — {t("retreat_transformation_label")}</span>
                            <h2>{t("retreat_transformation_title")}</h2>
                        </div>
                        <div className="rt-transform-grid">
                            <article className="rt-transform-before">
                                <h3>{t("retreat_arrival_title")}</h3>
                                <ul>
                                    {[1, 2, 3, 4, 5, 6].map(i => <li key={i}>{t(`retreat_arrival_${i}`)}</li>)}
                                </ul>
                            </article>
                            <article className="rt-transform-after">
                                <h3>{t("retreat_return_title")}</h3>
                                <ul>
                                    {[1, 2, 3, 4, 5, 6].map(i => <li key={i}>{t(`retreat_return_${i}`)}</li>)}
                                </ul>
                            </article>
                        </div>
                        <p className="rt-emphasis rt-transform-close">{t("retreat_transformation_close")}</p>
                        <img {...photoProps(images.benefits)} className="retreat-clickable-photo rt-benefits-photo" src={images.benefits} alt={t("retreat_gallery_benefits")} loading="lazy" />
                        <div className="retreat-for-whom">
                            <h3>{t("retreat_for_title")}</h3>
                            <p>{t("retreat_for_text")}</p>
                        </div>
                    </div>
                </section>

                {/* WHY CHOOSE US */}
                <section className="retreat-section rt-difference">
                    <div className="container retreat-container">
                        <div className="rt-difference-inner">
                            <span className="retreat-eyebrow">03 — {t("retreat_difference_label")}</span>
                            <h2>{t("retreat_difference_title")}</h2>
                            <p className="rt-emphasis">{t("retreat_difference_subtitle")}</p>
                            <p>{t("retreat_difference_1")}</p>
                            <p>{t("retreat_difference_2")}</p>
                            <p>{t("retreat_difference_3")}</p>
                            <p className="rt-difference-close">{t("retreat_difference_close")}</p>
                        </div>
                    </div>
                </section>

                {/* METHODOLOGY */}
                <section className="retreat-section rt-methodology">
                    <div className="container retreat-container">
                        <div className="retreat-section-heading">
                            <span className="retreat-eyebrow">04 — {t("retreat_method_label")}</span>
                            <h2>{t("retreat_experience_title")}</h2>
                            <p>{t("retreat_experience_description")}</p>
                        </div>
                        <div className="row retreat-activity-grid gy-4">
                            {activities.map(activity => (
                                <article className="col-4 retreat-activity" key={activity.id}>
                                    <img {...photoProps(activity.image)} src={activity.image} alt={t(`retreat_${activity.id}_activities`)} loading="lazy" />
                                    <h3>{activity.title}</h3>
                                    <p className="rt-purpose">{t(`retreat_${activity.id}_purpose`)}</p>
                                    <p>{activity.description}</p>
                                    <p className="rt-activity-tags">{t(`retreat_${activity.id}_activities`)}</p>
                                </article>
                            ))}
                        </div>
                        <RetreatIntegrate />
                    </div>
                </section>

{/* TYPICAL DAY */}
                <section className="retreat-section retreat-day">
                    <div className="container retreat-container">
                        <div className="row align-items-center gy-4">
                    <div className="col-12 col-md-6 retreat-day-image">
                        <img {...photoProps(images.day)} src={images.day}
                            alt={t("retreat_day_alt", "Una mañana en el retiro")}
                            loading="lazy"
                        />
                    </div>

                    <div className="col-12 col-md-6 retreat-day-content">
                        <span className="retreat-eyebrow">
                            05 — {t("retreat_your_pace", "A tu ritmo")}
                        </span>

                        <h2>
                            {t("retreat_day_title", "Un día con nosotras.")}
                        </h2>

                        <p>{t("retreat_day_note")}</p>
                        <div className="retreat-schedule">
                            {dailySchedule.map((item) => (
                                <div
                                    className="retreat-schedule-item"
                                    key={item.id}
                                >
                                    <h3>{item.title}</h3>
                                    <p>{item.description}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
                    </div>
                </section>

                {/* THE HOUSE */}
                <section
                    id="retreat-house"
                    className="retreat-section retreat-house"
                >
                    <div className="container retreat-container">
                        <div className="retreat-section-heading">
                            <span className="retreat-eyebrow">
                                06 — {t("retreat_house_label", "El lugar")}
                            </span>
                            <h2>{t("retreat_destination")}</h2>
                            <p>{t("retreat_destination_text")}</p>
                            <img
                                {...photoProps(images.grancanaria)}
                                src={images.grancanaria}
                                alt={t("retreat_destination", "Gran Canaria")}
                                loading="lazy"
                            />
                            <h3 className="retreat-house-name">
                                {houseName || t("retreat_house_title_generic", "Nuestra casa durante el retiro.")}
                            </h3>

                            <p>
                                {houseDescription || t(
                                    "retreat_house_description",
                                    "Un lugar para sentirnos en casa, disfrutar juntas y encontrar nuestros propios rincones de inspiración."
                                )}
                            </p>
                        </div>

                        <div className="row retreat-house-gallery">
                            <div className="col-4"><img {...photoProps(images.house)} src={images.house} alt={t("retreat_house_alt", "La casa")} loading="lazy" /></div>
                            <div className="col-4"><img {...photoProps(images.terrace)} src={images.terrace} alt={t("retreat_terrace_alt", "La terraza")} loading="lazy" /></div>
                            <div className="col-4"><img {...photoProps(images.livingRoom)} src={images.livingRoom} alt={t("retreat_living_alt", "Zonas comunes")} loading="lazy" /></div>
                        </div>
                    </div>
                </section>

                <section className="retreat-section retreat-founder">
                    <div className="retreat-container">
                        <div className="row align-items-center gy-4">
                            <div className="col-12 col-md-8 retreat-founder-text">
                                <span className="retreat-eyebrow">07 — The Women’s Ground</span>
                                <h2>{t("retreat_founder_title")}</h2>
                                <p>{t("retreat_founder_text")}</p>
                                <p>{t("retreat_founder_method_1")}</p>
                                <p>{t("retreat_founder_method_2")}</p>

                            </div>
                            <div className="col-12 col-md-4">
                                <div className="retreat-founder-photo">
                                    <img {...photoProps(images.victoria)} src={images.victoria} alt={t("retreat_founder_alt", "Victoria González")} loading="lazy"
                                        onError={e => { e.currentTarget.hidden = true; }} />
                                </div>
                            </div>
                        </div>
                    </div>
                </section>
                {/* ROOMS */}
                <section
                    id="retreat-rooms"
                    className="retreat-section retreat-rooms"
                >
                    <div className="container retreat-container">
                        <div className="retreat-section-heading">
                            <span className="retreat-eyebrow">
                                08 — {t("retreat_rooms_label", "Tu espacio")}
                            </span>

                            <h2>
                                {t(
                                    "retreat_rooms_title",
                                    "Elige dónde despertar."
                                )}
                            </h2>
                        </div>

                        <div className="row retreat-room-grid gy-4">
                            {rooms.map((room) => (
                                <div className="col-12 col-md-4" key={room.id}>
                                <article className="retreat-room-card">
                                    {room.image && <img {...photoProps(room.image)} src={room.image}
                                        alt={room.name}
                                        loading="lazy"
                                    />}

                                    <div className="retreat-room-content">
                                        <h3>{room.name}</h3>
                                        {room.startingPrice && (
                                            <p className="rt-room-from-price">
                                                {t("retreat_room_price_from", { price: room.startingPrice })}
                                            </p>
                                        )}
                                        <p>{room.subtitle || room.description}</p>

                                       <Link
                                            to={`/retiro/room/${room.slug}`}
                                            className="retreat-button retreat-room-button"
                                        >
                                            {t("retreat_view_room", "Ver detalles y reservar")}
                                        </Link>
                                    </div>
                                </article>
                                </div>
                            ))}
                        </div>
                    </div>
                </section>

                <RetreatIncluded number="09" />
                <RetreatFAQ number="10" />
                {/* FINAL CTA */}
                <section className="retreat-final-cta">
                    <span>Play · Move · Create</span>

                    <h2>
                        {t(
                            "retreat_final_title",
                            "Nos merecemos unos días así."
                        )}
                    </h2>
                    <p className="rt-final-promise">{t("retreat_final_accent")}</p>

                    <p>
                        {t(
                            "retreat_final_description",
                            "Sé de las primeras en enterarte de todas las novedades."
                        )}
                    </p>

                    <a href="#retreat-rooms" className="retreat-button">{t("retreat_final_cta")}</a>
                
                </section>
                <RetreatContact />

                <dialog ref={dialogRef} className="retreat-lightbox"
                    aria-label={t("retreat_gallery_label", "Galería de fotografías")}
                    onCancel={e => { e.preventDefault(); closeGallery(); }}
                    onClick={e => { if (e.target === e.currentTarget) closeGallery(); }}
                    onKeyDown={e => {
                        if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
                            e.preventDefault(); navigate(e.key === "ArrowLeft" ? -1 : 1);
                        }
                    }}>
                    {isGalleryOpen && (
                        <div className="retreat-lightbox-panel">
                            <div className="retreat-lightbox-top">
                                <span aria-live="polite">{activePhoto + 1} / {gallery.length}</span>
                                <button type="button" autoFocus onClick={closeGallery} aria-label={t("retreat_gallery_close", "Cerrar")}>×</button>
                            </div>
                            <div className="retreat-lightbox-stage"
                                onTouchStart={e => { touchStart.current = e.touches[0].clientX; }}
                                onTouchEnd={e => {
                                    if (touchStart.current === null) return;
                                    const delta = e.changedTouches[0].clientX - touchStart.current;
                                    if (Math.abs(delta) > 50) navigate(delta > 0 ? -1 : 1);
                                    touchStart.current = null;
                                }}>
                                <button type="button" onClick={() => navigate(-1)} aria-label={t("retreat_gallery_previous", "Anterior")}>‹</button>
                                <img src={gallery[activePhoto].src} alt={gallery[activePhoto].caption} />
                                <button type="button" onClick={() => navigate(1)} aria-label={t("retreat_gallery_next", "Siguiente")}>›</button>
                            </div>
                            <p aria-live="polite">{gallery[activePhoto].caption}</p>
                        </div>
                    )}
                </dialog>
            </main>
        </>
    );
};
