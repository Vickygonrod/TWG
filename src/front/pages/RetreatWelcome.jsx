import React, { useState } from "react";
import { Link } from "react-router-dom";
import { useTranslation } from "react-i18next";

import { RetreatWelcomeForm } from "../components/RetreatWelcomeForm";
import { RetreatContact } from "../components/RetreatContact.jsx";
import { getRetreatPath } from "../data/retreatPaths.js";

import "../styles/retreatStyle.css";
import "../styles/retreatWelcomeForm.css";

export const RetreatWelcome = () => {

    const { t, i18n } = useTranslation("retreat");

    const [token] = useState(() => {

        const params = new URLSearchParams(
            window.location.hash.slice(1)
        );

        return params.get("token");

    });

    const [closed, setClosed] = useState(false);

    return (

        <main className="retreat-page">

            <section className="retreat-welcome-page">

                {!closed ? (

                    <RetreatWelcomeForm
                        token={token}
                        onClose={() => setClosed(true)}
                    />

                ) : (

                    <div className="text-center">

                        <h2>
                            {t("retreat_welcome_closed_title")}
                        </h2>

                        <p>
                            {t("retreat_welcome_closed_description")}
                        </p>

                        <Link to={getRetreatPath(i18n.language)}>
                            {t("retreat_back")}
                        </Link>

                    </div>

                )}

            </section>

            <RetreatContact />

        </main>

    );
};

export default RetreatWelcome;