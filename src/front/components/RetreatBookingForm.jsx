import React, { useState, useRef } from "react";
import axios from "axios";
import { useTranslation } from "react-i18next";
import { Trans } from "react-i18next";
import "../styles/retreatBookingForm.css";

export const RetreatBookingForm = ({
    retreat,
    room,
    paymentOption
}) => {
    const { t, i18n } = useTranslation();

    const [formData, setFormData] = useState({
        firstName: "",
        lastName: "",
        email: "",
        confirmEmail: "",
        phone: "",
        acceptTerms: false,
        marketingConsent: false
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [reservation, setReservation] = useState(null);

    const submitting = useRef(false);

    const formatPrice = (amount) =>
        new Intl.NumberFormat(i18n.language, {
            style: "currency",
            currency: paymentOption.currency || "EUR"
        }).format(amount / 100);

    const installments = paymentOption.installment_amounts || [];
    const amountToday = installments[0] ?? paymentOption.total_price;

    const handleChange = (event) => {
        const { name, value, type, checked } = event.target;

        setFormData(previous => ({
            ...previous,
            [name]: type === "checkbox" ? checked : value
        }));

        setError("");
    };

    const handleSubmit = async (event) => {
        event.preventDefault();

        if (submitting.current || reservation) return;

        setError("");

        if (
            formData.email.trim().toLowerCase() !==
            formData.confirmEmail.trim().toLowerCase()
        ) {
            setError(t(
                "retreat_booking_email_error",
                "Los emails no coinciden."
            ));
            return;
        }

        if (!formData.acceptTerms) {
            setError(t(
                "retreat_booking_terms_error",
                "Debes aceptar las condiciones de reserva."
            ));
            return;
        }

        submitting.current = true;
        setLoading(true);

        try {
            const backendUrl = import.meta.env.VITE_BACKEND_URL;

            if (!backendUrl) {
                throw new Error("Backend URL not configured");
            }

            const response = await axios.post(
                `${backendUrl.replace(/\/$/, "")}/api/retreats/reservations`,
                {
                    ...formData,
                    eventId: retreat.id,
                    roomId: room.id,
                    paymentOptionId: paymentOption.id,
                    language: i18n.language
                }
            );

            if (response.data.checkout_url) {
                try {
                    if (response.data.browser_token) {
                        sessionStorage.setItem(
                            `retreat-browser-${response.data.reservation_id}`,
                            response.data.browser_token
                        );
                    }
                } catch {
                    // El enlace por email sigue disponible.
                }
                window.location.href = response.data.checkout_url;
                return;
            }

            setReservation(response.data);

            // Aquí conectaremos Stripe en el siguiente paso.

        } catch (err) {
            setError(
                i18n.language?.startsWith("es")
                    && err.response?.data?.error
                    ? err.response.data.error
                    : t(
                        "retreat_booking_generic_error",
                        "No hemos podido guardar tu reserva. Inténtalo de nuevo."
                    )
            );
        } finally {
            setLoading(false);
            submitting.current = false;
        }
    };

    return (
        <section
            className="retreat-booking-section"
            id="retreat-booking"
        >
            <div className="retreat-booking-header">
                <span className="retreat-booking-eyebrow">
                    {t(
                        "retreat_booking_eyebrow",
                        "Tu aventura empieza aquí"
                    )}
                </span>

                <h2>
                    {t(
                        "retreat_booking_title",
                        "Reserva tu plaza"
                    )}
                </h2>

                <p>
                    {t(
                        "retreat_booking_description",
                        "¡Estamos deseando compartir estos días contigo!"
                    )}
                </p>
            </div>

            {reservation ? (
                <div
                    className="retreat-booking-success"
                    role="status"
                >
                    <h3> {t( "retreat_booking_success_title", "¡Datos guardados!")} </h3>
                    <p>
                        {t(
                            "retreat_booking_success_description",
                            "Te estamos redirigiendo a la pasarela de pago para completar tu reserva."
                        )}
                    </p>
                  
                </div>
            ) : (
                <form
                    className="retreat-booking-form"
                    onSubmit={handleSubmit}
                >
                    <div className="retreat-booking-fields">

                        <div className="retreat-booking-field">
                            <label htmlFor="booking-firstName">
                                {t("retreat_booking_first_name", "Nombre")} *
                            </label>

                            <input
                                id="booking-firstName"
                                name="firstName"
                                autoComplete="given-name"
                                value={formData.firstName}
                                onChange={handleChange}
                                maxLength={120}
                                required
                            />
                        </div>

                        <div className="retreat-booking-field">
                            <label htmlFor="booking-lastName">
                                {t("retreat_booking_last_name", "Apellidos")} *
                            </label>

                            <input
                                id="booking-lastName"
                                name="lastName"
                                autoComplete="family-name"
                                value={formData.lastName}
                                onChange={handleChange}
                                maxLength={120}
                                required
                            />
                        </div>

                        <div className="retreat-booking-field full-width">
                            <label htmlFor="booking-email">
                                Email *
                            </label>

                            <input
                                id="booking-email"
                                name="email"
                                type="email"
                                autoComplete="email"
                                value={formData.email}
                                onChange={handleChange}
                                maxLength={120}
                                required
                            />
                        </div>

                        <div className="retreat-booking-field full-width">
                            <label htmlFor="booking-confirmEmail">
                                {t(
                                    "retreat_booking_confirm_email",
                                    "Confirma tu email"
                                )} *
                            </label>

                            <input
                                id="booking-confirmEmail"
                                name="confirmEmail"
                                type="email"
                                value={formData.confirmEmail}
                                onChange={handleChange}
                                maxLength={120}
                                required
                            />
                        </div>

                        <div className="retreat-booking-field full-width">
                            <label htmlFor="booking-phone">
                                {t("retreat_booking_phone", "Teléfono")} *
                            </label>

                            <input
                                id="booking-phone"
                                name="phone"
                                type="tel"
                                autoComplete="tel"
                                placeholder="+34 600 000 000"
                                value={formData.phone}
                                onChange={handleChange}
                                maxLength={30}
                                required
                            />

                            <small>
                                {t(
                                    "retreat_booking_phone_hint",
                                    "Incluye el prefijo internacional de tu país."
                                )}
                            </small>
                        </div>
                    </div>

                    <div className="retreat-booking-summary">

                        <h3>
                            {t(
                                "retreat_booking_summary",
                                "Resumen de tu reserva"
                            )}
                        </h3>

                        <div className="retreat-booking-summary-row">
                            <span>
                                {t("retreat_booking_room", "Habitación")}
                            </span>
                            <strong>{room.name}</strong>
                        </div>

                        <div className="retreat-booking-summary-row">
                            <span>
                                {t("retreat_booking_participants", "Participantes")}
                            </span>
                            <strong>1</strong>
                        </div>

                        <div className="retreat-booking-summary-row">
                            <span>
                                {t("retreat_booking_payment_option", "Modalidad de pago")}
                            </span>
                            <strong>
                                {paymentOption.installments === 1
                                    ? t("retreat_payment_single", "Pago único")
                                    : t("retreat_payment_installments", {
                                        count: paymentOption.installments,
                                        defaultValue: "{{count}} cuotas mensuales"
                                    })
                                }
                            </strong>
                        </div>

                        <div className="retreat-booking-summary-row">
                            <span>
                                {t("retreat_booking_total", "Precio total")}
                            </span>
                            <strong>
                                {formatPrice(paymentOption.total_price)}
                            </strong>
                        </div>

                        {installments.slice(1).map((amount, index) => (
                            <div
                                className="retreat-booking-summary-row"
                                key={index}
                            >
                                <span>
                                    {t(
                                        "retreat_booking_installment",
                                        "Cuota"
                                    )} {index + 2}
                                </span>

                                <strong>{formatPrice(amount)}</strong>
                            </div>
                        ))}

                        <div className="retreat-booking-total">
                            <span>
                                {t("retreat_booking_today", "A pagar hoy")}
                            </span>
                            <strong>{formatPrice(amountToday)}</strong>
                        </div>
                    </div>

                    <label className="retreat-booking-consent">
                        <input
                            type="checkbox"
                            name="acceptTerms"
                            checked={formData.acceptTerms}
                            onChange={handleChange}
                            required
                        />

                        <span>
                            <Trans
                                i18nKey="retreat_booking_terms"
                                components={{
                                    terms: (
                                        <a
                                            href="/booking-conditions"
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="retreat-legal-link"
                                        />
                                    ),
                                    privacy: (
                                        <a
                                            href="/privacy"
                                            target="_blank"
                                            rel="noopener noreferrer"
                                            className="retreat-legal-link"
                                        />
                                    )
                                }}
                            />
                        </span>
                    </label>
                    <label className="retreat-booking-consent">
                    <input
                        type="checkbox"
                        name="marketingConsent"
                        checked={formData.marketingConsent}
                        onChange={handleChange}
                    />

                    <span>
                        {t(
                            "retreat_booking_marketing_consent",
                            "Acepto recibir comunicaciones por email de The Women's Ground, incluidos recordatorios sobre mi reserva."
                        )}
                    </span>
                </label>

                    {error && (
                        <div
                            className="retreat-booking-error"
                            role="alert"
                        >
                            {error}
                        </div>
                    )}

                    <button
                        type="submit"
                        className="retreat-button retreat-booking-submit"
                        disabled={loading}
                    >
                        {loading
                            ? t(
                                "retreat_booking_processing",
                                "Procesando..."
                            )
                            : t(
                                "retreat_booking_test_submit",
                                "Continuar al pago seguro"
                            )
                        }
                    </button>

                </form>
            )}
        </section>
    );
};