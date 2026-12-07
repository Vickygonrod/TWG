import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";

function translateFields(data, fields, language) {
    if (!data) return data;

    const translated = { ...data };

    if (language?.startsWith("en")) {
        fields.forEach(field => {
            translated[field] =
                data[`${field}_en`]?.trim() || data[field];
        });
    }

    return translated;
}

export const useRetreat = () => {
    const [retreat, setRetreat] = useState(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);
    const { i18n } = useTranslation();

    useEffect(() => {
        const loadRetreat = async () => {
            try {
                const url = `${import.meta.env.VITE_BACKEND_URL}/api/retreats/current`;

                console.log("Retreat API URL:", url);

                const response = await fetch(url);

                console.log("Retreat response:", response.status);

                if (!response.ok) {
                    throw new Error(`HTTP Error: ${response.status}`);
                }

                const data = await response.json();

                console.log("Retreat data:", data);

                setRetreat(data);

            } catch (err) {
                console.error("Retreat fetch error:", err);
                setError(err.message);
            } finally {
                setLoading(false);
            }
        };

        loadRetreat();
    }, []);

    const language = i18n.resolvedLanguage || i18n.language;

const translatedRetreat = retreat
    ? {
        ...translateFields(
            retreat,
            [
                "name",
                "short_description",
                "long_description",
                "location",
                "house_description"
            ],
            language
        ),
        rooms: (retreat.rooms || []).map(room =>
            translateFields(
                room,
                [
                    "name",
                    "subtitle",
                    "description",
                    "bed_type"
                ],
                language
            )
        )
    }
    : null;

return {
    retreat: translatedRetreat,
    loading,
    error
};
};