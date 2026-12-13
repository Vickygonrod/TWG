import React from "react";
import "../styles/loadingScreen.css";




export const LoadingScreen = () => {
    return (
        <div
            className="twg-loading-screen"
            role="status"
            aria-label="Loading"
        >
            <img
                src="/logo.webp"
                alt="The Women's Ground"
                className="twg-loading-logo"
            />

            <span className="twg-loading-claim">
                Play. Move. Create.
            </span>

            <div className="twg-loading-spinner" />
        </div>
    );
};