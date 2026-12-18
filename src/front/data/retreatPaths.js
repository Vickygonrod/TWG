export const RETREAT_PATHS = {
    es: "/retiro-creativo-para-mujeres",
    en: "/en/creative-retreat-for-women"
};

export const getRetreatPath = (language = "es") => {

    const isEnglish = language.toLowerCase().startsWith("en");

    return isEnglish
        ? RETREAT_PATHS.en
        : RETREAT_PATHS.es;

};