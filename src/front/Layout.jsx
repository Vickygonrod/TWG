import { Suspense } from "react";
import { Outlet } from "react-router-dom";

import ScrollToTop from "./components/ScrollToTop";
import { Navbar } from "./components/Navbar";
import { Footer } from "./components/Footer";
import { CookieConsentBanner } from "./components/CookieConsentBanner";
import { LoadingScreen } from "./components/LoadingScreen";

export const Layout = () => {
    return (
        <ScrollToTop>
            <Navbar />

            <Suspense fallback={<LoadingScreen />}>
                <Outlet />
            </Suspense>

            <Footer />
            <CookieConsentBanner />
        </ScrollToTop>
    );
};