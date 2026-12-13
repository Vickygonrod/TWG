import React from "react";
import { useTranslation } from "react-i18next";
import "../styles/retreatCopy.css";

export const RetreatFAQ = ({ number }) => {
    const { t } = useTranslation("retreat");
    return (
        <section className="retreat-section retreat-faq">
            <div className="retreat-container">
                {number && <span className="retreat-eyebrow">{number} — FAQ</span>}
                <h2>{t("retreat_faq_title")}</h2>
                <div className="retreat-faq-list">
                    {[1, 2, 3, 4, 5, 6, 7, 8, 9].map(i => (
                        <details key={i}>
                            <summary><span>{t(`retreat_faq_${i}_q`)}</span></summary>
                            <p>{t(`retreat_faq_${i}_a`)}</p>
                        </details>
                    ))}
                </div>
            </div>
        </section>
    );
};
