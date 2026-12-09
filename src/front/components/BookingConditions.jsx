// src/components/BookingConditions.jsx
import React from 'react';
import { useTranslation } from 'react-i18next';

export const BookingConditions = () => {
    const { t } = useTranslation();

    return (
        <div className="content-container row">
            <div classname="col-10">
            <h1>{t('booking_1')}</h1>
            <p className="text-center">{t('booking_2')}</p>
            <p className="text-center">{t('booking_3')}</p>
            <p>{t('booking_4')}</p>

            {/* --- 1. --- */}
            <h2>{t('booking_5')}</h2>
            <p>{t('booking_6')}</p>
            <p>{t('booking_7')}</p>

            {/* --- 2. --- */}
            <h2>{t('booking_8')}</h2>
            <p>{t('booking_9')}</p>
            <p>{t('booking_10')}</p>
            <p>{t('booking_11')}</p>

            {/* --- 3. --- */}
            <h2>{t('booking_12')}</h2>
            <p>{t('booking_13')}</p>
            <p>{t('booking_14')}</p>

            {/* --- 4. --- */}
            <h2>{t('booking_15')}</h2>
            <p>{t('booking_16')}</p>
            <p>{t('booking_17')}</p>

            <div className="table-responsive">
                <table className="table table-bordered">
                    <thead>
                        <tr>
                            <th scope="col">{t('booking_18')}</th>
                            <th scope="col">{t('booking_19')}</th>
                            <th scope="col">{t('booking_20')}</th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr>
                            <td>{t('booking_21')}</td>
                            <td>{t('booking_22')}</td>
                            <td>{t('booking_23')}</td>
                        </tr>
                        <tr>
                            <td>{t('booking_24')}</td>
                            <td>{t('booking_25')}</td>
                            <td>{t('booking_26')}</td>
                        </tr>
                        <tr>
                            <td>{t('booking_27')}</td>
                            <td>{t('booking_28')}</td>
                            <td>{t('booking_29')}</td>
                        </tr>
                    </tbody>
                </table>
            </div>

            <p>{t('booking_30')}</p>
            <p>{t('booking_31')}</p>
            <p>{t('booking_32')}</p>
            <p>{t('booking_33')}</p>
            <p>{t('booking_34')}</p>

            {/* --- 5. --- */}
            <h2>{t('booking_35')}</h2>
            <p>{t('booking_36')}</p>
            <p>{t('booking_37')}</p>

            {/* --- 6. --- */}
            <h2>{t('booking_38')}</h2>
            <p>{t('booking_39')}</p>
            <p>{t('booking_40')}</p>

            {/* --- 7. --- */}
            <h2>{t('booking_41')}</h2>
            <p>{t('booking_42')}</p>
            <p>{t('booking_43')}</p>

            {/* --- 8. --- */}
            <h2>{t('booking_44')}</h2>
            <p>{t('booking_45')}</p>
            <p>{t('booking_46')}</p>
            <p>{t('booking_47')}</p>

            {/* --- 9. --- */}
            <h2>{t('booking_48')}</h2>
            <ul>
                <li>{t('booking_49')}</li>
                <li>{t('booking_50')}</li>
                <li>{t('booking_51')}</li>
            </ul>
            <p>{t('booking_52')}</p>
            <p>{t('booking_53')}</p>

            {/* --- 10. --- */}
            <h2>{t('booking_54')}</h2>
            <p>{t('booking_55')}</p>
            <p>{t('booking_56')}</p>

            {/* --- 11. --- */}
            <h2>{t('booking_57')}</h2>
            <p>{t('booking_58')}</p>
            <p>{t('booking_59')}</p>

            {/* --- 12. --- */}
            <h2>{t('booking_60')}</h2>
            <p>{t('booking_61')}</p>
            <p>{t('booking_62')}</p>

            {/* --- 13. --- */}
            <h2>{t('booking_63')}</h2>
            <p>{t('booking_64')}</p>
            <p>{t('booking_65')}</p>

            {/* --- 14. --- */}
            <h2>{t('booking_66')}</h2>
            <p>{t('booking_67')}</p>
            <p>{t('booking_68')}</p>

            {/* --- 15. --- */}
            <h2>{t('booking_69')}</h2>
            <p>{t('booking_70')}</p>

            {/* --- 16. --- */}
            <h2>{t('booking_71')}</h2>
            <p>{t('booking_72')}</p>
            <p>{t('booking_73')}</p>

            <p><strong>The Women's Ground</strong></p>
        </div>
        </div>
    );
};