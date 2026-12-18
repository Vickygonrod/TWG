
import React, { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useTranslation } from "react-i18next";
import { RetreatContact } from "../components/RetreatContact.jsx";
import { RetreatWelcomeForm } from "../components/RetreatWelcomeForm.jsx";
import "../styles/retreatStyle.css";
import "../styles/retreatConfirmationStyle.css";
import { getRetreatPath } from "../data/retreatPaths.js";

export const RetreatConfirmation = () => {

    const { t, i18n } = useTranslation();
    const [searchParams] = useSearchParams();
    const sessionId = searchParams.get("session_id");

    const [reservation, setReservation] = useState(null);
    const [status, setStatus] = useState("loading");
    const [retry, setRetry] = useState(0);
    const [showWelcome, setShowWelcome] = useState(false);
    const [browserToken, setBrowserToken] = useState(null);

    useEffect(() => {
        setShowWelcome(false);
        setBrowserToken(null);
    }, [sessionId]);

    useEffect(() => {

        const controller = new AbortController();
        let timer;
        let attempts = 0;

        setStatus("loading");
        setReservation(null);

        if (!sessionId) {
            setStatus("not_found");
            return;
        }

        const checkReservation = async () => {

            try {

                const backendUrl = import.meta.env.VITE_BACKEND_URL
                    .replace(/\/$/, "");

                const response = await fetch(
                    `${backendUrl}/api/retreats/confirmation?session_id=${encodeURIComponent(sessionId)}`,
                    {
                        signal: controller.signal,
                        cache: "no-store"
                    }
                );

                if (response.status === 404 || response.status === 400) {
                    setStatus("not_found");
                    return;
                }

                if (!response.ok) {
                    throw new Error("Error loading reservation");
                }

                const data = await response.json();

                if (controller.signal.aborted) return;

                if (data.status === "confirmed") {
                    try {
                        setBrowserToken(sessionStorage.getItem(
                            `retreat-browser-${data.reservation_id}`
                        ));
                    } catch {
                        setBrowserToken(null);
                    }

                    setReservation(data);
                    setStatus("confirmed");
                    return;
                }

                if (data.status !== "pending") {
                    setStatus("unavailable");
                    return;
                }

                attempts++;

                if (attempts < 20) {
                    timer = setTimeout(checkReservation, 3000);
                } else {
                    setStatus("pending");
                }

            } catch (error) {

                if (!controller.signal.aborted) {
                    setStatus("error");
                }

            }

        };

        checkReservation();

        return () => {
            controller.abort();
            clearTimeout(timer);
        };

    }, [sessionId, retry]);

    const formatPrice = (amount, currency) => {

        return new Intl.NumberFormat(i18n.language, {
            style: "currency",
            currency: currency || "EUR"
        }).format(amount / 100);

    };

    const formatDate = (date) => {

        if (!date) return "";

        return new Intl.DateTimeFormat(i18n.language, {
            day: "numeric",
            month: "long",
            year: "numeric",
            timeZone: "UTC"
        }).format(new Date(date.slice(0, 10) + "T00:00:00Z"));

    };

    const statusMessages = {
        loading: {
            title: t(
                "retreat_confirmation_loading",
                "Estamos confirmando tu reserva..."
            ),
            description: t(
                "retreat_confirmation_loading_description",
                "Danos unos segundos. Tu aventura está a punto de comenzar."
            )
        },
        pending: {
            title: t(
                "retreat_confirmation_pending",
                "Tu reserva está pendiente de confirmación"
            ),
            description: t(
                "retreat_confirmation_pending_description",
                "No necesitas volver a pagar. Puedes comprobar nuevamente el estado de tu reserva o contactar con nosotras."
            )
        },
        not_found: {
            title: t(
                "retreat_confirmation_not_found",
                "No hemos podido localizar tu reserva"
            ),
            description: t(
                "retreat_confirmation_not_found_description",
                "Si has completado el pago, contacta con nosotras para que podamos ayudarte."
            )
        },
        unavailable: {
            title: t(
                "retreat_confirmation_unavailable",
                "Tu reserva necesita revisión"
            ),
            description: t(
                "retreat_confirmation_unavailable_description",
                "Contacta con nosotras para comprobar el estado de tu reserva."
            )
        },
        error: {
            title: t(
                "retreat_confirmation_error",
                "No hemos podido consultar tu reserva"
            ),
            description: t(
                "retreat_confirmation_error_description",
                "Inténtalo nuevamente en unos segundos. No necesitas realizar otro pago."
            )
        }
    };

    if (status !== "confirmed") {

        const message = statusMessages[status];

        return (
            <main className="retreat-page retreat-confirmation-page">

                <section
                    className="retreat-confirmation-status"
                    aria-live="polite"
                >

                    {status === "loading" && (
                        <div className="retreat-confirmation-spinner" />
                    )}

                    <h1>{message.title}</h1>

                    <p>{message.description}</p>

                    {["pending", "error"].includes(status) && (
                        <button
                            className="confirmation-button"
                            onClick={() => setRetry(value => value + 1)}
                        >
                            {t(
                                "retreat_confirmation_retry",
                                "Comprobar mi reserva"
                            )}
                        </button>
                    )}

                </section>

                {status !== "loading" && <RetreatContact />}

            </main>
        );
    }

    const { event, room, payment } = reservation;

    // TRADUCCIONES DE LOS DATOS DEL BACKEND

    const isEnglish = (i18n.language || "es")
        .toLowerCase()
        .startsWith("en");

    const roomName = isEnglish
        ? room.name_en || t(
            `retreat_room_${room.slug}_name`,
            { defaultValue: room.name }
        )
        : room.name;

    const defaultPaymentName = payment.installments === 1
        ? t("retreat_payment_single", "Pago único")
        : t("retreat_payment_installments", {
            count: payment.installments,
            defaultValue: "{{count}} cuotas mensuales"
        });

    const paymentName = isEnglish
        ? payment.name_en || defaultPaymentName
        : payment.name || defaultPaymentName;

    return (

        <main className="retreat-page retreat-confirmation-page">

            {/* HERO */}

            <section className="retreat-confirmation-hero">

                <div className="retreat-confirmation-check">
                    ✓
                </div>

                <span className="confirmation-eyebrow">
                    {t(
                        "retreat_confirmation_eyebrow",
                        "TU AVENTURA EMPIEZA AQUÍ"
                    )}
                </span>

                <h1>
                    {t(
                        "retreat_confirmation_title",
                        "¡Nos vamos de retiro!"
                    )}
                </h1>

                <p>
                    {t(
                        "retreat_confirmation_description",
                        "Tu plaza está oficialmente reservada. ¡Qué ilusión compartir esta aventura contigo!"
                    )}
                </p>

            </section>

            {/* RESUMEN DE LA RESERVA */}

            <section className="retreat-confirmation-details">

                <h2>
                    {t(
                        "retreat_confirmation_details",
                        "Los detalles de tu aventura"
                    )}
                </h2>

                <div className="confirmation-reservation-card">

                    {room.image_url && (
                        <img
                            className="confirmation-room-image"
                            src={room.image_url}
                            alt={roomName}
                        />
                    )}

                    <div className="confirmation-reservation-content">

                        <div className="confirmation-reference">
                            {t(
                                "retreat_confirmation_reference",
                                "RESERVA"
                            )} {reservation.booking_reference}
                        </div>

                        <div className="confirmation-detail-row">
                            <span>📍</span>
                            <div>
                                <h3>{event.location}</h3>
                                <p>{event.house_name}</p>
                            </div>
                        </div>

                        <div className="confirmation-detail-row">
                            <span>📅</span>
                            <div>
                                <h3>
                                    {formatDate(event.start_date)}
                                    {" – "}
                                    {formatDate(event.end_date)}
                                </h3>
                                <p>
                                    {event.duration_days}{" "}
                                    {t("retreat_days", "días")}
                                    {" · "}
                                    {event.nights}{" "}
                                    {t("retreat_nights", "noches")}
                                </p>
                            </div>
                        </div>

                        <div className="confirmation-detail-row">
                            <span>🛏️</span>
                            <div>
                                <h3>{roomName}</h3>
                                <p>
                                    {reservation.participants_count}{" "}
                                    {t(
                                        "retreat_confirmation_participant",
                                        "participante"
                                    )}
                                </p>
                            </div>
                        </div>

                        <div className="confirmation-detail-row">
                            <span>💳</span>
                            <div>
                                <h3>{paymentName}</h3>
                                <p>
                                    {t(
                                        "retreat_confirmation_paid",
                                        "Importe pagado"
                                    )}:{" "}
                                    {formatPrice(
                                        payment.amount_paid,
                                        payment.currency
                                    )}
                                </p>
                            </div>
                        </div>

                        <div className="confirmation-payment-status">

                            {reservation.payment_status === "paid"
                                ? t(
                                    "retreat_confirmation_payment_complete",
                                    "✓ Pago completado"
                                )
                                : t(
                                    "retreat_confirmation_payment_registered",
                                    "✓ Reserva confirmada"
                                )
                            }

                        </div>

                        {payment.remaining_amount > 0 && (
                            <p className="confirmation-remaining">
                                {t(
                                    "retreat_confirmation_remaining",
                                    "Importe pendiente"
                                )}:{" "}
                                {formatPrice(
                                    payment.remaining_amount,
                                    payment.currency
                                )}
                            </p>
                        )}

                    </div>

                </div>

            </section>

            {/* BIENVENIDA */}

            <section className="retreat-confirmation-welcome">

                <span className="confirmation-eyebrow">
                    {t(
                        "retreat_confirmation_next_step",
                        "EL SIGUIENTE PASO"
                    )}
                </span>

                <h2>
                    {t(
                        "retreat_confirmation_welcome_title",
                        "¡Conozcámonos un poquito más!"
                    )}
                </h2>

                <p>
                    {t(
                        "retreat_confirmation_welcome_description",
                        "Queremos que disfrutes al máximo de estos días. Cuéntanos un poquito sobre ti, qué te gusta hacer y qué necesitas para sentirte como en casa."
                    )}
                </p>

                {browserToken && !showWelcome && (
                    <button
                        type="button"
                        className="confirmation-button"
                        onClick={() => setShowWelcome(true)}
                    >
                        {t(
                            "retreat_confirmation_complete_profile",
                            "Completar mi perfil"
                        )}
                    </button>
                )}

                {!showWelcome && (
                    <p style={{ marginTop: "20px" }}>
                        {t(
                            "retreat_confirmation_email_link",
                            "También puedes completar tu perfil más adelante desde el enlace personal de tu email de confirmación."
                        )}
                    </p>
                )}

                {showWelcome && browserToken ? (
                    <RetreatWelcomeForm
                        token={browserToken}
                        onClose={() => setShowWelcome(false)}
                    />
                ) : (
                    <Link to={getRetreatPath(i18n.language)} className="confirmation-button">
                        {t(
                            "retreat_confirmation_back",
                            "Volver al retiro"
                        )}
                    </Link>
                )}

            </section>

            <RetreatContact />

        </main>

    );

};

export default RetreatConfirmation;
