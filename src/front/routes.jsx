import { lazy } from "react";

import {
    createBrowserRouter,
    createRoutesFromElements,
    Route,
} from "react-router-dom";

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
            <Route path="/eBook" element={<Landing />} />
            <Route path="/success" element={<Success />} />
            <Route path="/cancel" element={<Cancel />} />
            <Route path="/contact" element={<ContactForm />} />
            <Route path="/cookies" element={<Cookies />} />
            <Route path="/privacy" element={<PrivacyPolicy />} />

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

            <Route
                path="/retiro"
                element={<RetreatLanding />}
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

        </Route>
    )
);
