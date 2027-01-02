const META_PIXEL_ID = import.meta.env.VITE_META_PIXEL_ID;
const GA_TRACKING_ID = import.meta.env.VITE_GA_TRACKING_ID;

let metaInitialized = false;
let analyticsInitialized = false;

export const COOKIE_CONSENT_KEY = "cookie_consent_v2";

// Leer las preferencias de cookies
export function getCookieConsent() {
    try {
        const stored = JSON.parse(
            localStorage.getItem(COOKIE_CONSENT_KEY)
        );

        if (
            !stored ||
            typeof stored.analytics !== "boolean" ||
            typeof stored.marketing !== "boolean"
        ) {
            return null;
        }

        return stored;

    } catch {
        return null;
    }
}

export function hasMarketingConsent() {
    return getCookieConsent()?.marketing === true;
}

export function hasAnalyticsConsent() {
    return getCookieConsent()?.analytics === true;
}

// Inicializar Meta Pixel
export function initMetaPixel() {

    if (
        !hasMarketingConsent() ||
        !META_PIXEL_ID
    ) {
        return false;
    }

    if (metaInitialized) {
        return true;
    }

    !function(f,b,e,v,n,t,s) {
        if(f.fbq)return;
        n=f.fbq=function(){
            n.callMethod
                ? n.callMethod.apply(n,arguments)
                : n.queue.push(arguments);
        };
        if(!f._fbq)f._fbq=n;
        n.push=n;
        n.loaded=!0;
        n.version='2.0';
        n.queue=[];
        t=b.createElement(e);
        t.async=!0;
        t.src=v;
        s=b.getElementsByTagName(e)[0];
        s.parentNode.insertBefore(t,s);
    }(
        window,
        document,
        'script',
        'https://connect.facebook.net/en_US/fbevents.js'
    );

    window.fbq('set', 'autoConfig', false, META_PIXEL_ID);
    window.fbq('init', META_PIXEL_ID);

    metaInitialized = true;

    return true;
}

// Enviar cualquier evento a Meta
export function trackMetaEvent(
    eventName,
    parameters = {},
    eventId = null
) {

    if (!hasMarketingConsent()) {
        return false;
    }

    if (!initMetaPixel()) {
        return false;
    }

    if (eventId) {

        window.fbq(
            "track",
            eventName,
            parameters,
            { eventID: eventId }
        );

    } else {

        window.fbq(
            "track",
            eventName,
            parameters
        );
    }

    return true;
}

// Inicializar Google Analytics
export function initGoogleAnalytics() {

    if (
        !hasAnalyticsConsent() ||
        !GA_TRACKING_ID ||
        analyticsInitialized
    ) {
        return;
    }

    window.dataLayer = window.dataLayer || [];

    window.gtag = function () {
        window.dataLayer.push(arguments);
    };

    window.gtag("consent", "default", {
        analytics_storage: "denied",
        ad_storage: "denied",
        ad_user_data: "denied",
        ad_personalization: "denied"
    });

    window.gtag("consent", "update", {
        analytics_storage: "granted"
    });

    window.gtag("js", new Date());

    window.gtag("config", GA_TRACKING_ID, {
        send_page_view: false
    });

    const script = document.createElement("script");

    script.async = true;

    script.src =
        `https://www.googletagmanager.com/gtag/js?id=${GA_TRACKING_ID}`;

    document.head.appendChild(script);

    analyticsInitialized = true;
}

export function trackPageView() {

    // Evitar enviar URLs privadas o con tokens
    const url = new URL(window.location.href);

    if (
        /admin|bienvenida|welcome|confirmacion|confirmation|success/i
            .test(url.pathname) ||
        url.searchParams.has("token") ||
        url.searchParams.has("session_id") ||
        url.hash.includes("token=")
    ) {
        return;
    }

    if (hasMarketingConsent()) {
        trackMetaEvent("PageView");
    }

    if (hasAnalyticsConsent()) {

        initGoogleAnalytics();

        window.gtag?.("event", "page_view", {
            page_location: url.href
        });
    }
}