import React, { useEffect, useState, useRef } from "react";
import { useTranslation } from "react-i18next";
import "../styles/retreatWelcomeForm.css";

const artisticOptions = [
    { key: "artistic_watercolor", value: "Acuarela" },
    { key: "artistic_acting", value: "Actuación" },
    { key: "artistic_clay", value: "Arcilla" },
    { key: "artistic_dance", value: "Baile" },
    { key: "artistic_embroidery", value: "Bordado" },
    { key: "artistic_singing", value: "Canto" },
    { key: "artistic_ceramics", value: "Cerámica" },
    { key: "artistic_sewing", value: "Costura" },
    { key: "artistic_drawing", value: "Dibujo" },
    { key: "artistic_design", value: "Diseño" },
    { key: "artistic_graphic_design", value: "Diseño Gráfico" },
    { key: "artistic_writing", value: "Escritura" },
    { key: "artistic_sculpture", value: "Escultura" },
    { key: "artistic_photography", value: "Fotografía" },
    { key: "artistic_engraving", value: "Grabado" },
    { key: "artistic_illustration", value: "Ilustración" },
    { key: "artistic_music", value: "Música" },
    { key: "artistic_painting", value: "Pintura" },
    { key: "artistic_poetry", value: "Poesía" },
    { key: "artistic_knitting", value: "Tejer" }
];

const initialForm = {
    howDidYouHear: "",
    selectedArtisticExpressions: [],
    otherArtisticExpression: "",
    whyInterested: "",
    dietaryPreferences: "",
    healthConditions: "",
    additionalComments: "",
    healthConsent: false,
    consentForImage: false,
    subscribeToNewsletter: false
};

const parseComments = (comments = "") => {

    const result = {
        dietaryPreferences: "",
        healthConditions: "",
        additionalComments: ""
    };

    const headings = {
        "RESTRICCIONES O PREFERENCIAS ALIMENTARIAS:":
            "dietaryPreferences",
        "CONDICIONES DE SALUD:":
            "healthConditions",
        "COMENTARIOS ADICIONALES:":
            "additionalComments"
    };

    let currentField = "additionalComments";

    comments.split("\n").forEach(line => {

        if (headings[line.trim()]) {
            currentField = headings[line.trim()];
        } else {
            result[currentField] += line + "\n";
        }

    });

    Object.keys(result).forEach(key => {
        result[key] = result[key].trim();
    });

    return result;
};

export const RetreatWelcomeForm = ({ token, onClose }) => {

    const { t } = useTranslation();

    const [formData, setFormData] = useState(initialForm);
    const [firstName, setFirstName] = useState("");
    const [loading, setLoading] = useState(true);
    const [saving, setSaving] = useState(false);
    const [completed, setCompleted] = useState(false);
    const [success, setSuccess] = useState(false);
    const [error, setError] = useState("");
    const [accessError, setAccessError] = useState(false);

    const submitting = useRef(false);

    const backendUrl = (
        import.meta.env.VITE_BACKEND_URL || ""
    ).replace(/\/$/, "");

    useEffect(() => {

        const controller = new AbortController();

        setLoading(true);
        setError("");
        setAccessError(false);
        setSuccess(false);
        setCompleted(false);
        setFormData(initialForm);

        const loadProfile = async () => {

            try {

                if (!token || !backendUrl) {
                    throw new Error(
                        "No se ha podido acceder al formulario."
                    );
                }

                const response = await fetch(
                    `${backendUrl}/api/retreats/welcome`,
                    {
                        headers: {
                            Authorization: `Bearer ${token}`
                        },
                        signal: controller.signal,
                        cache: "no-store"
                    }
                );

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.error || "No se pudo cargar el formulario."
                    );
                }

                if (controller.signal.aborted) return;

                const expressions = (
                    data.artisticExpression || ""
                )
                    .split(",")
                    .map(value => value.trim())
                    .filter(Boolean);

                const knownValues = artisticOptions.map(
                    option => option.value
                );

                const selected = expressions.filter(
                    value => knownValues.includes(value)
                );

                const other = expressions.filter(
                    value =>
                        !knownValues.includes(value)
                        && value !== "Otra"
                );

                if (
                    other.length > 0
                    || expressions.includes("Otra")
                ) {
                    selected.push("Otra");
                }

                setFirstName(data.first_name || "");
                setCompleted(data.completed === true);

                setFormData({
                    howDidYouHear: data.howDidYouHear || "",
                    selectedArtisticExpressions: selected,
                    otherArtisticExpression: other.join(", "),
                    whyInterested: data.whyInterested || "",
                    ...parseComments(data.comments || ""),
                    healthConsent: data.healthConsent === true,
                    consentForImage: data.consentForImage === true,
                    subscribeToNewsletter:
                        data.subscribeToNewsletter === true
                });

            } catch (err) {

                if (!controller.signal.aborted) {
                    setError(err.message);
                    setAccessError(true);
                }

            } finally {

                if (!controller.signal.aborted) {
                    setLoading(false);
                }

            }

        };

        loadProfile();

        return () => controller.abort();

    }, [token, backendUrl]);

    const handleChange = (event) => {

        const { name, value, checked, type } = event.target;

        setError("");
        setSuccess(false);

        setFormData(previous => {

            if (name === "artisticExpression") {

                return {
                    ...previous,
                    selectedArtisticExpressions: checked
                        ? [...previous.selectedArtisticExpressions, value]
                        : previous.selectedArtisticExpressions.filter(
                            item => item !== value
                        )
                };

            }

            return {
                ...previous,
                [name]: type === "checkbox" ? checked : value
            };

        });

    };

    const handleSubmit = async (event) => {

        event.preventDefault();

        if (submitting.current) return;

        setError("");
        setSuccess(false);

        const hasCareInformation = [
            formData.dietaryPreferences,
            formData.healthConditions,
            formData.additionalComments
        ].some(value => value.trim());

        if (hasCareInformation && !formData.healthConsent) {

            setError(t(
                "retreat_welcome_health_required",
                "Para guardar la información del apartado de cuidados, debes aceptar el consentimiento correspondiente."
            ));

            return;
        }

        const expressions = [
            ...formData.selectedArtisticExpressions
        ];

        if (expressions.includes("Otra")) {

            if (!formData.otherArtisticExpression.trim()) {

                setError(t(
                    "error_specify_other_artistic_expression",
                    "Especifica qué otra actividad te gusta practicar."
                ));

                return;
            }

            expressions.push(
                formData.otherArtisticExpression.trim()
            );
        }

        const payload = {
            howDidYouHear: formData.howDidYouHear,
            artisticExpression: expressions.join(", "),
            whyInterested: formData.whyInterested,
            dietaryPreferences: formData.dietaryPreferences,
            healthConditions: formData.healthConditions,
            additionalComments: formData.additionalComments,
            healthConsent: formData.healthConsent,
            consentForImage: formData.consentForImage,
            subscribeToNewsletter: formData.subscribeToNewsletter
        };

        submitting.current = true;
        setSaving(true);

        try {

            const response = await fetch(
                `${backendUrl}/api/retreats/welcome`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        Authorization: `Bearer ${token}`
                    },
                    body: JSON.stringify(payload),
                    cache: "no-store"
                }
            );

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.error || "No se pudo guardar el formulario."
                );
            }

            setCompleted(true);
            setSuccess(true);

        } catch (err) {

            setError(err.message);

        } finally {

            submitting.current = false;
            setSaving(false);

        }

    };

    if (loading) {
        return (
            <div className="retreat-welcome-form">
                <p aria-live="polite">
                    {t(
                        "retreat_welcome_loading",
                        "Cargando tu perfil..."
                    )}
                </p>
            </div>
        );
    }

    if (accessError) {
        return (
            <div className="retreat-welcome-form">
                <h2>
                    {t(
                        "retreat_welcome_access_error",
                        "No hemos podido acceder a tu perfil"
                    )}
                </h2>
                <p role="alert">{error}</p>
                <p>
                    {t(
                        "retreat_welcome_access_help",
                        "Contacta con nosotras si necesitas un nuevo enlace."
                    )}
                </p>
            </div>
        );
    }

    return (

        <div className="retreat-welcome-form">

            <header className="welcome-form-header">

                <span className="welcome-eyebrow">
                    {t(
                        "retreat_welcome_eyebrow",
                        "QUEREMOS CONOCERTE"
                    )}
                </span>

                <h2>
                    {firstName
                        ? t(
                            "retreat_welcome_greeting",
                            "¡Hola, {{name}}!",
                            { name: firstName }
                        )
                        : t(
                            "retreat_welcome_title",
                            "¡Conozcámonos un poquito más!"
                        )
                    }
                </h2>

                <p>
                    {t(
                        "retreat_welcome_intro",
                        "Cuéntanos un poquito sobre ti para que podamos preparar una experiencia muy especial. Todas las preguntas son opcionales."
                    )}
                </p>

                {completed && (
                    <div className="welcome-completed">
                        {t(
                            "retreat_welcome_already_completed",
                            "✓ Tu perfil está completado. Puedes actualizar tus respuestas cuando quieras."
                        )}
                    </div>
                )}

            </header>

            <form onSubmit={handleSubmit}>

                <fieldset disabled={saving}>

                    {/* BLOQUE 1 */}

                    <section className="welcome-form-section">

                        <div className="welcome-section-heading">
                            <span>01</span>
                            <h3>
                                {t(
                                    "retreat_welcome_creative",
                                    "Tu lado creativo"
                                )}
                            </h3>
                        </div>

                        <div className="welcome-field">

                            <label htmlFor="welcome-hear">
                                {t(
                                    "how_did_you_hear_label",
                                    "¿Cómo nos conociste?"
                                )}
                            </label>

                            <input
                                id="welcome-hear"
                                type="text"
                                name="howDidYouHear"
                                maxLength={255}
                                value={formData.howDidYouHear}
                                onChange={handleChange}
                                placeholder={t(
                                    "how_did_you_hear_placeholder",
                                    "Instagram, una amiga..."
                                )}
                            />

                        </div>

                        <fieldset className="welcome-field">

                            <legend>
                                {t(
                                    "artistic_expression_label",
                                    "¿Qué expresiones artísticas te gusta practicar?"
                                )}
                            </legend>

                            <div className="welcome-artistic-grid">

                                {[...artisticOptions, {
                                    key: "artistic_other",
                                    value: "Otra"
                                }].map(option => (

                                    <label
                                        key={option.key}
                                        className={`welcome-artistic-option ${
                                            formData.selectedArtisticExpressions
                                                .includes(option.value)
                                                ? "selected"
                                                : ""
                                        }`}
                                    >

                                        <input
                                            type="checkbox"
                                            name="artisticExpression"
                                            value={option.value}
                                            checked={
                                                formData.selectedArtisticExpressions
                                                    .includes(option.value)
                                            }
                                            onChange={handleChange}
                                        />

                                        <span>
                                            {t(option.key, option.value)}
                                        </span>

                                    </label>

                                ))}

                            </div>

                            {formData.selectedArtisticExpressions
                                .includes("Otra") && (

                                <input
                                    type="text"
                                    name="otherArtisticExpression"
                                    aria-label={t(
                                        "artistic_other",
                                        "Otra actividad"
                                    )}
                                    value={
                                        formData.otherArtisticExpression
                                    }
                                    onChange={handleChange}
                                    maxLength={1000}
                                    placeholder={t(
                                        "artistic_other_placeholder",
                                        "¿Qué otra actividad te gusta?"
                                    )}
                                    required
                                />

                            )}

                        </fieldset>

                        <div className="welcome-field">

                            <label htmlFor="welcome-why">
                                {t(
                                    "why_interested_label",
                                    "¿Qué te animó a apuntarte a este retiro?"
                                )}
                            </label>

                            <textarea
                                id="welcome-why"
                                name="whyInterested"
                                rows={4}
                                maxLength={3000}
                                value={formData.whyInterested}
                                onChange={handleChange}
                                placeholder={t(
                                    "why_interested_placeholder",
                                    "Cuéntanos..."
                                )}
                            />

                        </div>

                    </section>

                    {/* BLOQUE 2 */}

                    <section className="welcome-form-section welcome-care-section">

                        <div className="welcome-section-heading">
                            <span>02</span>
                            <h3>
                                {t(
                                    "retreat_welcome_care",
                                    "Queremos cuidarte"
                                )}
                            </h3>
                        </div>

                        <p className="welcome-section-description">
                            {t(
                                "retreat_welcome_care_description",
                                "Queremos asegurarnos de que tu experiencia sea la mejor posible. Comparte únicamente la información que consideres necesaria."
                            )}
                        </p>

                        {[
                            {
                                name: "dietaryPreferences",
                                key: "retreat_welcome_dietary",
                                label: "¿Tienes alguna restricción o preferencia alimentaria?",
                                placeholder: "Alergias, intolerancias, preferencias..."
                            },
                            {
                                name: "healthConditions",
                                key: "retreat_welcome_health",
                                label: "¿Tienes alguna condición de salud que quieras mencionar?",
                                placeholder: "Cuéntanos solo aquello que quieras compartir."
                            },
                            {
                                name: "additionalComments",
                                key: "comments_label",
                                label: "¿Hay algo más que te gustaría contarnos?",
                                placeholder: "Este espacio es para ti..."
                            }
                        ].map(field => (

                            <div
                                className="welcome-field"
                                key={field.name}
                            >

                                <label htmlFor={`welcome-${field.name}`}>
                                    {t(field.key, field.label)}
                                </label>

                                <textarea
                                    id={`welcome-${field.name}`}
                                    name={field.name}
                                    value={formData[field.name]}
                                    onChange={handleChange}
                                    rows={3}
                                    maxLength={3000}
                                    placeholder={t(
                                        `${field.key}_placeholder`,
                                        field.placeholder
                                    )}
                                />

                            </div>

                        ))}

                        <label className="welcome-consent">

                            <input
                                type="checkbox"
                                name="healthConsent"
                                checked={formData.healthConsent}
                                onChange={handleChange}
                            />

                            <span>
                                {t(
                                    "retreat_welcome_health_consent",
                                    "Consiento expresamente el tratamiento de los datos de salud que decida compartir para adaptar mi experiencia durante el retiro."
                                )}
                            </span>

                        </label>

                        <small className="welcome-privacy-note">
                            {t(
                                "retreat_welcome_privacy_note",
                                "Puedes retirar tu consentimiento borrando las respuestas de este apartado, desmarcando la casilla y guardando nuevamente el formulario."
                            )}
                        </small>

                    </section>

                    {/* BLOQUE 3 */}

                    <section className="welcome-form-section">

                        <div className="welcome-section-heading">
                            <span>03</span>
                            <h3>
                                {t(
                                    "retreat_welcome_connected",
                                    "Sigamos conectadas"
                                )}
                            </h3>
                        </div>

                        <label className="welcome-consent">

                            <input
                                type="checkbox"
                                name="consentForImage"
                                checked={formData.consentForImage}
                                onChange={handleChange}
                            />

                            <span>
                                <strong>
                                    {t(
                                        "consent_for_image_label",
                                        "Consentimiento de imagen"
                                    )}
                                </strong>

                                <small>
                                    {t(
                                        "consent_for_image_description",
                                        "Acepto aparecer en fotografías y vídeos del retiro para su uso promocional."
                                    )}
                                </small>
                            </span>

                        </label>

                        <label className="welcome-consent">

                            <input
                                type="checkbox"
                                name="subscribeToNewsletter"
                                checked={formData.subscribeToNewsletter}
                                onChange={handleChange}
                            />

                            <span>
                                <strong>
                                    {t(
                                        "subscribe_newsletter_question",
                                        "¿Seguimos en contacto?"
                                    )}
                                </strong>

                                <small>
                                    {t(
                                        "subscribe_newsletter_description",
                                        "Quiero recibir novedades, actividades e inspiración de The Women's Ground."
                                    )}
                                </small>
                            </span>

                        </label>

                    </section>

                </fieldset>

                {error && (
                    <div className="welcome-error" role="alert">
                        {error}
                    </div>
                )}

                {success && (
                    <div className="welcome-success" role="status">

                        <h3>
                            {t(
                                "retreat_welcome_success",
                                "¡Gracias por compartir un poquito de ti!"
                            )}
                        </h3>

                        <p>
                            {t(
                                "retreat_welcome_success_description",
                                "Tu perfil se ha guardado correctamente. ¡Qué ganas de compartir esta aventura contigo!"
                            )}
                        </p>

                    </div>
                )}

                <div className="welcome-form-actions">

                    <button
                        type="submit"
                        className="welcome-submit"
                        disabled={saving}
                    >
                        {saving
                            ? t(
                                "retreat_welcome_saving",
                                "Guardando..."
                            )
                            : completed
                                ? t(
                                    "retreat_welcome_update",
                                    "Actualizar mi perfil"
                                )
                                : t(
                                    "retreat_welcome_save",
                                    "Guardar mi perfil"
                                )
                        }
                    </button>

                    {onClose && (
                        <button
                            type="button"
                            className="welcome-close"
                            onClick={onClose}
                            disabled={saving}
                        >
                            {completed
                                ? t(
                                    "retreat_welcome_close",
                                    "Cerrar formulario"
                                )
                                : t(
                                    "retreat_welcome_later",
                                    "Lo completaré más tarde"
                                )
                            }
                        </button>
                    )}

                </div>

            </form>

        </div>

    );
};