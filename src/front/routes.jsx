import React, { lazy, useEffect } from "react";

import {
    createBrowserRouter,
    createRoutesFromElements,
    Route,
    Navigate,
    useLocation
} from "react-router-dom";
import { useTranslation } from "react-i18next";
import { RETREAT_PATHS } from "./data/retreatPaths.js";

import { Layout } from "./Layout";

// Helper para componentes con named exports
const lazyPage = (importFn, exportName) =>
    lazy(() =>
        importFn().then(module => ({
            default: module[exportName]
        }))
    );

// Páginas principales
const Home = lazyPage(
    () => import("./pages/Home"),
    "Home"
);

const Single = lazyPage(
    () => import("./pages/Single"),
    "Single"
);

const Demo = lazyPage(
    () => import("./pages/Demo"),
    "Demo"
);

const Landing = lazyPage(
    () => import("./pages/Landing"),
    "Landing"
);

const ContactForm = lazyPage(
    () => import("./pages/ContactForm"),
    "ContactForm"
);

const LeadMagnetLanding = lazyPage(
    () => import("./pages/LeadMagnetLanding.jsx"),
    "LeadMagnetLanding"
);

// Compras
const Success = lazyPage(
    () => import("./pages/Success"),
    "Success"
);

const Cancel = lazyPage(
    () => import("./pages/Cancel"),
    "Cancel"
);

// Páginas legales
const Cookies = lazyPage(
    () => import("./pages/Cookies.jsx"),
    "Cookies"
);

const PrivacyPolicy = lazyPage(
    () => import("./components/PrivacyPolicy.jsx"),
    "PrivacyPolicy"
);

const BookingConditions = lazyPage(
    () => import("./components/BookingConditions.jsx"),
    "BookingConditions"
);

// Eventos
const EventRegistration = lazyPage(
    () => import("./pages/EventRegistration.jsx"),
    "EventRegistration"
);

const UpcomingEvents = lazyPage(
    () => import("./components/UpcomingEvents.jsx"),
    "UpcomingEvents"
);

const EventDetails = lazyPage(
    () => import("./components/EventDetails.jsx"),
    "EventDetails"
);

const EventsHub = lazyPage(
    () => import("./pages/EventsHub.jsx"),
    "EventsHub"
);

const EventSuccess = lazyPage(
    () => import("./pages/EventSuccess.jsx"),
    "EventSuccess"
);

const EventsCarousel = lazyPage(
    () => import("./components/EventsCarousel.jsx"),
    "EventsCarousel"
);

const WaitlistLanding = lazyPage(
    () => import("./pages/WaitlistLanding.jsx"),
    "WaitlistLanding"
);

const EventInfoLanding = lazyPage(
    () => import("./pages/EventInfoLanding.jsx"),
    "EventInfoLanding"
);

// Retiros
const RetreatLanding = lazyPage(
    () => import("./pages/RetreatLanding.jsx"),
    "RetreatLanding"
);

const RetreatRoom = lazyPage(
    () => import("./pages/RetreatRoom.jsx"),
    "RetreatRoom"
);

const RetreatConfirmation = lazyPage(
    () => import("./pages/RetreatConfirmation"),
    "RetreatConfirmation"
);

const RetreatWelcome = lazyPage(
    () => import("./pages/RetreatWelcome"),
    "RetreatWelcome"
);

// Blog

const Blog = lazyPage(
    () => import("./pages/Blog.jsx"),
    "Blog"
);

const BlogArticle = lazyPage(
    () => import("./pages/BlogArticle.jsx"),
    "BlogArticle"
);

// Administración
const AdminLogin = lazyPage(
    () => import("./components/AdminLoging.jsx"),
    "AdminLogin"
);

const AdminDashboard = lazyPage(
    () => import("./pages/AdminDashboard.jsx"),
    "AdminDashboard"
);

// Este componente utiliza default export
const UploadPhotoForm = lazy(
    () => import("./pages/UploadPhotoForm.jsx")
);

// Recursos gratuitos
const FreeResources = lazyPage(
    () => import("./pages/FreeResources.jsx"),
    "FreeResources"
);

const FreeResourceDetail = lazyPage(
    () => import("./pages/FreeResourceDetail.jsx"),
    "FreeResourceDetail"
);

const LocalizedRetreatLanding = ({ language }) => {

    const { i18n } = useTranslation();

    useEffect(() => {

        const currentLanguage =
            i18n.language?.split("-")[0];

        if (currentLanguage !== language) {
            i18n.changeLanguage(language);
        }

    }, [language, i18n]);

    return <RetreatLanding />;

};

const LegacyRetreatRedirect = () => {

    const { search, hash } = useLocation();

    return (

        <Navigate
            to={`${RETREAT_PATHS.es}${search}${hash}`}
            replace
        />

    );

};

export const router = createBrowserRouter(
    createRoutesFromElements(

        <Route
            path="/"
            element={<Layout />}
            errorElement={<h1>Not found!</h1>}
        >

            <Route path="/" element={<Home />} />

            <Route
                path="/single/:theId"
                element={<Single />}
            />

            <Route path="/demo" element={<Demo />} />
            <Route
                path="/juega-a-crear"
                element={<Landing language="es" />}
            />

            <Route
                path="/en/play-and-create"
                element={<Landing language="en" />}
            />

            <Route
                path="/ebook"
                element={<Navigate to="/juega-a-crear" replace />}
            />
            <Route path="/success" element={<Success />} />
            <Route path="/cancel" element={<Cancel />} />
            <Route path="/contact" element={<ContactForm />} />
            <Route path="/cookies" element={<Cookies />} />
            <Route path="/privacy" element={<PrivacyPolicy />} />
            <Route path="/blog" element={<Blog language="es" />} />
            <Route path="/blog/:slug" element={<BlogArticle language="es" />} />
            <Route path="/en/blog" element={<Blog language="en" />} />
            <Route path="/en/blog/:slug" element={<BlogArticle language="en" />} />
            

            <Route
                path="/eventregistration"
                element={<EventRegistration />}
            />

            <Route path="/adminlogin" element={<AdminLogin />} />

            <Route
                path="/quickguide"
                element={<LeadMagnetLanding />}
            />

            <Route
                path="/upcomingevents"
                element={<UpcomingEvents />}
            />

            <Route
                path="/events/:id"
                element={<EventDetails />}
            />

            <Route path="/eventshub" element={<EventsHub />} />

            <Route
                path="/uploadphotos/:id"
                element={<UploadPhotoForm />}
            />

            <Route
                path="/admin-dashboard"
                element={<AdminDashboard />}
            />

            <Route
                path="/event-success"
                element={<EventSuccess />}
            />

            <Route
                path="/carrousel"
                element={<EventsCarousel />}
            />

            <Route
                path="/listaespera"
                element={<WaitlistLanding />}
            />

            <Route
                path="/informacion"
                element={<EventInfoLanding />}
            />

            {/* RETIRO ESPAÑOL */}

            <Route
                path={RETREAT_PATHS.es}
                element={<LocalizedRetreatLanding language="es" />}
            />

            {/* RETIRO INGLÉS */}

            <Route
                path={RETREAT_PATHS.en}
                element={<LocalizedRetreatLanding language="en" />}
            />

            {/* ANTIGUA URL */}

            <Route
                path="/retiro"
                element={<LegacyRetreatRedirect />}
            />

            <Route
                path="/retiro/room/:roomId"
                element={<RetreatRoom />}
            />

            <Route
                path="/retiro/confirmacion"
                element={<RetreatConfirmation />}
            />

            <Route
                path="/retiro/bienvenida"
                element={<RetreatWelcome />}
            />

            <Route
                path="/booking-conditions"
                element={<BookingConditions />}
            />

            <Route
                path="/recursos-gratuitos"
                element={<FreeResources language="es" />}
            />

            <Route
                path="/recursos-gratuitos/:slug"
                element={<FreeResourceDetail language="es" />}
            />

            <Route
                path="/en/free-resources"
                element={<FreeResources language="en" />}
            />

            <Route
                path="/en/free-resources/:slug"
                element={<FreeResourceDetail language="en" />}
            />

        </Route>
    )
);

