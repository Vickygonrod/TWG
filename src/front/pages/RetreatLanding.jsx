import React, { useState, useRef, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { RetreatIncluded } from "../components/RetreatIncluded.jsx";
import { RetreatFAQ } from "../components/RetreatFAQ.jsx";
import { RetreatContact } from "../components/RetreatContact.jsx";
import "../styles/retreatStyle.css";
import "../styles/retreatCopy.css";
import heroImage from "../images/eventoplaya.png";
import playImage from "../images/picotea.jpg";
import moveImage from "../images/clasedeyogajuntoalmar.png";
import createImage from "../images/arte.jpg";
import dayImage from "../images/breatheflow.jpg";
import houseImage from "../images/Surfhouse_3.jpeg";
import terraceImage from "../images/Surfhouse_5.jpeg";
import livingRoomImage from "../images/Surfhouse_2.jpeg";
import privateRoomImage from "../images/habIndi.png";
import doubleRoomImage  from "../images/hab2.png";
import sharedRoomImage from "../images/hab4.png";
import { Link } from "react-router-dom";
import imaginateaqui from "../images/imaginateaqui.jpeg";
import benefits from "../images/benefits.png";
import lalaja from "../images/lalaja.jpg";
import victoria from "../images/victoriatwg.jpg";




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

    const rooms = (retreat?.rooms || []).map(
        room => localizeRoom(room, i18n.language)
    );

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
        onClick: (e) => { triggerRef.current = e.currentTarget; setActivePhoto(gallery.findIndex(photo => photo.src === src)); },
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

    if (loading || error || !retreat) return <main className="retreat-page retreat-landing-page"><section><p role="status">{loading ? t("retreat_loading", "Cargando retiro…") : error || t("retreat_unavailable", "Retiro no disponible")}</p></section><RetreatContact /></main>;

    return (
        <>
            <main className="retreat-page retreat-landing-page">

                {/* HERO */}
                <header className="retreat-hero">
                    <div className="container retreat-container">
                        <div className="row align-items-center gy-4">
                            <div className="col-12 col-md-6 retreat-hero-content">
                                <span className="retreat-eyebrow">{retreat.location} · {t("retreat_label")}</span>
                                <h1 className="retreat-emotional-title">{t("retreat_hero_title")}<em>{t("retreat_hero_accent")}</em></h1>
                                <p>{t("retreat_hero_description_generic")}</p>
                                <p>{formatRetreatDates(retreat, i18n.language)}</p>
                                <a href="#retreat-experience" className="retreat-button">{t("retreat_hero_cta", "Descubre más sobre el retiro")}</a>
                            </div>
                            <div className="col-12 col-md-6 retreat-hero-image">
                                <img {...photoProps(images.hero)} src={images.hero} alt={t("retreat_hero_alt", "El lugar del retiro")} fetchPriority="high" />
                            </div>
                        </div>
                        <div className="row retreat-info-bar text-center">
                            <div className="col-4"><strong>{retreat.duration_days ?? "—"}</strong><span>{t("retreat_days", "Días para ti")}</span></div>
                            <div className="col-4"><strong>{retreat.location}</strong><span>{t("retreat_seaside", "Junto al mar")}</span></div>
                            <div className="col-4"><strong>Play · Move · Create</strong><span>{t("retreat_philosophy", "Nuestra filosofía")}</span></div>
                        </div>
                    </div>
                </header>

                
{/* EXPERIENCE */}
                <section
                    id="retreat-experience"
                    className="retreat-section retreat-experience"
                >
                    <div className="container retreat-container">
                        <div className="retreat-section-heading">
                            <span className="retreat-eyebrow">
                                01 — {t("retreat_experience", "La experiencia")}
                            </span>
                            <h2>{t("retreat_imagine_title")}</h2>
                            <p>{t("retreat_imagine_text")}</p>
                                <img {...photoProps(images.imaginateaqui)} src={images.imaginateaqui} alt={t("retreat_imagine_title", "El lugar del retiro")} fetchPriority="high" />

        
                            <div className="retreat-subheading">

                            <h2>
                                {t(
                                    "retreat_experience_title",
                                    "La vida también está para jugar."
                                )}
                            </h2>

                            <p>
                                {t(
                                    "retreat_experience_description",
                                    "Un espacio para explorar tu creatividad, descubrir nuevas formas de disfrutar y conectar con otras mujeres."
                                )}
                            </p>
                            </div>
                        </div>

                        <div className="row retreat-activity-grid">
                            {activities.map((activity) => (
                                <article
                                    className="col-4 retreat-activity"
                                    key={activity.id}
                                >
                                    <img {...photoProps(activity.image)} src={activity.image}
                                        alt={activity.title}
                                        loading="lazy"
                                    />

                                    <h3>{activity.title}</h3>
                                    <p>{activity.description}</p>
                                </article>
                            ))}
                        </div>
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
                            02 — {t("retreat_your_pace", "A tu ritmo")}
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
                                    <h4>{item.title}</h4>
                                    <p>{item.description}</p>
                                </div>
                            ))}
                        </div>
                    </div>
                </div>
                    </div>
                </section>

                {/* BENEFITS */}
                <section className="retreat-section retreat-benefits">
                    <div className="container retreat-container">
                        <span className="retreat-eyebrow">
                          03 — {t("retreat_benefits_label", "Mucho más que un viaje")}
                        </span>

                        <h2>
                            {t(
                                "retreat_benefits_title",
                                "Lo que te llevas contigo."
                            )}
                        </h2>

                        <div className="row retreat-benefits-grid gy-4">
                            <div className="col-12 col-md-4">
                                <span>01</span>
                                <h3>{t("retreat_benefit_1", "Inspiración")}</h3>
                                <p>
                                    {t(
                                        "retreat_benefit_1_description",
                                        "Nuevas ideas y herramientas para incorporar la creatividad a tu día a día."
                                    )}
                                </p>
                            </div>

                            <div className="col-12 col-md-4">
                                <span>02</span>
                                <h3>{t("retreat_benefit_2", "Conexión")}</h3>
                                <p>
                                    {t(
                                        "retreat_benefit_2_description",
                                        "Experiencias compartidas con mujeres que también disfrutan creando."
                                    )}
                                </p>
                            </div>

                            <div className="col-12 col-md-4">
                                <span>03</span>
                                <h3>{t("retreat_benefit_3", "Ligereza")}</h3>
                                <p>
                                    {t(
                                        "retreat_benefit_3_description",
                                        "Tiempo para disfrutar, experimentar y hacer cosas simplemente porque te gustan."
                                    )}
                                </p>
                            </div>
                        </div>
                        <img {...photoProps(images.benefits)} src={images.benefits} alt={t("retreat_benefits_title", "Beneficios")} fetchPriority="high" />

                        <div className="retreat-for-whom">
                            <h3>{t("retreat_for_title")}</h3>
                            <p>{t("retreat_for_text")}</p>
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
                                04 — {t("retreat_house_label", "El lugar")}
                            </span>
                            <h2>{t("retreat_destination")}</h2>
                            <p>{t("retreat_destination_text")}</p>
                            <img {...photoProps(images.grancanaria)} src={images.grancanaria} alt={t("retreat_destination", "Gran Canaria")} fetchPriority="high" />

                            <h3 className="retreat-house-name">
                                {retreat.house_name || t("retreat_house_title_generic", "Nuestra casa durante el retiro.")}
                            </h3>

                            <p>
                                {retreat.house_description || t(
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
                                <span className="retreat-eyebrow">05 — The Women’s Ground</span>
                                <h2>{t("retreat_founder_title")}</h2>
                                <p>{t("retreat_founder_text")}</p>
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
                                06 — {t("retreat_rooms_label", "Tu espacio")}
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

                <RetreatIncluded number="07" />
                <RetreatFAQ number="08" />
                {/* FINAL CTA */}
                <section className="retreat-final-cta">
                    <span>Play · Move · Create</span>

                    <h2>
                        {t(
                            "retreat_final_title",
                            "Nos merecemos unos días así."
                        )}
                    </h2>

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
