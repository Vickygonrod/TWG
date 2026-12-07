import React from "react";
import { useTranslation } from "react-i18next";
import "../styles/retreatCopy.css";

export const RetreatIncluded = ({ number }) => {
    const { t } = useTranslation("retreat");
    const groups = [
        ["included", ["lodging", "meals", "activities", "materials"]],
        ["excluded", ["flights", "transfers", "insurance"]]
    ];
    return (
        <section className="retreat-section retreat-inclusions">
            <div className="retreat-container">
                <div className="retreat-section-heading">{number && <span className="retreat-eyebrow">{number} — {t("retreat_included")}</span>}<h2>{t("retreat_included_title")}</h2></div>
                <div className="row gy-4">
                    {groups.map(([group, items]) => (
                        <div className="col-12 col-md-6" key={group}>
                            <div className={`retreat-inclusion-card retreat-${group}-card`}>
                                <h3>{t("retreat_" + group)}</h3>
                                <ul>{items.map(item => <li key={item}><span className="retreat-list-icon" aria-hidden="true">{group === "included" ? "+" : "−"}</span><span>{t("retreat_" + group + "_" + item)}</span></li>)}</ul>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
};
