import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';
import LanguageDetector from 'i18next-browser-languagedetector';
import HttpBackend from 'i18next-http-backend';

i18n
  .use(HttpBackend)
  .use(LanguageDetector)
  .use(initReactI18next)
  .init({
    backend: {
      loadPath: '/locales/{{lng}}/{{ns}}.json',
    },

    supportedLngs: ['es', 'en'],
    load: 'languageOnly',
    fallbackLng: 'es',

    debug: import.meta.env.DEV,

    interpolation: {
      escapeValue: false,
    },

    ns: ['translation', 'retreat'],
    defaultNS: 'translation',

    react: {
      useSuspense: true,
    },
  });

export default i18n;