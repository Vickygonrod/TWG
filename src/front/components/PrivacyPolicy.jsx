// src/components/PrivacyPolicy.jsx
import React from 'react';
import { useTranslation } from 'react-i18next';

export const PrivacyPolicy = () => {
    const { t } = useTranslation();

    return (
        <div className="content-container">
            <h1>{t('privacy_1')}</h1>
            <p className="text-center">{t('privacy_2')}</p>
            <p>{t('privacy_3')}</p>
            <p>{t('privacy_4')}</p>

            {/* --- Sección 1 --- */}
            <h2>{t('privacy_5')}</h2>
            <p>{t('privacy_6')}</p>

            {/* --- Sección 2 --- */}
            <h2>{t('privacy_7')}</h2>
            <p>{t('privacy_8')}</p>

            <h3>{t('privacy_9')}</h3>
            <p>{t('privacy_10')}</p>

            <h3>{t('privacy_11')}</h3>
            <p>{t('privacy_12')}</p>

            <h3>{t('privacy_13')}</h3>
            <p>{t('privacy_14')}</p>

            <h3>{t('privacy_15')}</h3>
            <p>{t('privacy_16')}</p>
            <p>{t('privacy_17')}</p>

            <h3>{t('privacy_18')}</h3>
            <p>{t('privacy_19')}</p>

            <h3>{t('privacy_20')}</h3>
            <p>{t('privacy_21')}</p>
            <p>{t('privacy_22')}</p>

            <h3>{t('privacy_23')}</h3>
            <p>{t('privacy_24')}</p>

            <h3>{t('privacy_25')}</h3>
            <p>{t('privacy_26')}<a href="/politica-de-cookies">{t('privacy_27')}</a>{t('privacy_28')}</p>

            {/* --- Sección 3 --- */}
            <h2>{t('privacy_29')}</h2>
            <p>{t('privacy_30')}</p>

            {/* --- Sección 4 --- */}
            <h2>{t('privacy_31')}</h2>
            <ul>
                <li>{t('privacy_32')}</li>
                <li>{t('privacy_33')}</li>
                <li>{t('privacy_34')}</li>
                <li>{t('privacy_35')}</li>
                <li>{t('privacy_36')}</li>
                <li>{t('privacy_37')}</li>
            </ul>
            <p>{t('privacy_38')}</p>

            {/* --- Sección 5 --- */}
            <h2>{t('privacy_39')}</h2>
            <p>{t('privacy_40')}</p>
            <ul>
                <li>{t('privacy_41')}</li>
                <li>{t('privacy_42')}</li>
                <li>{t('privacy_43')}</li>
                <li>{t('privacy_44')}</li>
                <li>{t('privacy_45')}</li>
            </ul>
            <p>{t('privacy_46')}</p>

            {/* --- Sección 6 --- */}
            <h2>{t('privacy_47')}</h2>
            <p>{t('privacy_48')}</p>

            {/* --- Sección 7 --- */}
            <h2>{t('privacy_49')}</h2>
            <p>{t('privacy_50')}</p>
            <p>{t('privacy_51')}</p>

            {/* --- Sección 8 --- */}
            <h2>{t('privacy_52')}</h2>
            <p>{t('privacy_53')}</p>
            <ul>
                <li>{t('privacy_54')}</li>
                <li>{t('privacy_55')}</li>
                <li>{t('privacy_56')}</li>
                <li>{t('privacy_57')}</li>
                <li>{t('privacy_58')}</li>
                <li>{t('privacy_59')}</li>
                <li>{t('privacy_60')}</li>
                <li>{t('privacy_61')}</li>
            </ul>
            <p>{t('privacy_62')}</p>
            <p>{t('privacy_63')}</p>
            <p>{t('privacy_64')}<a href="https://www.aepd.es" target="_blank" rel="noopener noreferrer">{t('privacy_65')}</a>{t('privacy_66')}</p>

            {/* --- Sección 9 --- */}
            <h2>{t('privacy_67')}</h2>
            <p>{t('privacy_68')}</p>
            <p>{t('privacy_69')}</p>

            {/* --- Sección 10 --- */}
            <h2>{t('privacy_70')}</h2>
            <p>{t('privacy_71')}</p>

            <p><strong>The Women's Ground</strong></p>
        </div>
    );
};
