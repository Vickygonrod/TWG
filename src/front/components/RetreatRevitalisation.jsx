import React from "react";
import { useTranslation } from "react-i18next";
import "../styles/retreatRevitalisation.css";

export const RetreatIntegrate = () => {
    const { t } = useTranslation("retreat");
    return (
        <div className="rt-integrate">
            <p className="rt-equation">PLAY + MOVE + CREATE</p>
            <span className="rt-equals" aria-hidden="true">=</span>
            <p className="rt-integrate-word">INTEGRATE.</p>
            <h3>{t("retreat_integrate_title")}</h3>
            <p>{t("retreat_integrate_text")}</p>
            <strong>{t("retreat_integrate_close")}</strong>
        </div>
    );
};

export const RetreatRoomExperience = () => {
    const { t } = useTranslation("retreat");
    return (
        <section className="retreat-section rt-room-experience">
            <div className="container retreat-container">
                <div className="rt-room-experience-content">
                    <span className="retreat-eyebrow">{t("retreat_label")}</span>
                    <h2>{t("retreat_room_revitalisation_title")}</h2>
                    <p>{t("retreat_room_revitalisation_text")}</p>
                    <RetreatIntegrate />
                    <a className="retreat-button" href="#room-prices">
                        {t("retreat_room_revitalisation_cta")}
                    </a>
                </div>
            </div>
        </section>
    );
};
