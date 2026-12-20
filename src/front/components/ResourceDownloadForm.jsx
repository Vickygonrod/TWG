import React, { useState } from "react";
import { resourceApi, resourceText } from "../data/freeResourcePaths.js";

export const ResourceDownloadForm = ({ resource, language }) => {
    const t = (es, en) => resourceText(language, es, en);
    const [form, setForm] = useState({ firstName: "", lastName: "", email: "", privacyConsent: false, newsletterConsent: false });
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState("");
    const [url, setUrl] = useState("");
    const update = (e) => setForm(old => ({ ...old, [e.target.name]: e.target.type === "checkbox" ? e.target.checked : e.target.value }));
    const submit = async (e) => {
        e.preventDefault();
        if (busy) return;
        setBusy(true); setError(""); setUrl("");
        try {
            const response = await fetch(resourceApi + "/" + resource.id + "/download", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ ...form, language })
            });
            const data = await response.json();
            if (!response.ok || !data.download_url) throw new Error("download");
            setUrl(data.download_url);
        } catch {
            setError(t("No hemos podido preparar tu descarga. Inténtalo de nuevo.", "We couldn't prepare your download. Please try again."));
        } finally { setBusy(false); }
    };
    return <form className="fr-form" onSubmit={submit}>
        <h2>{t("Consigue tu recurso gratuito", "Get your free resource")}</h2>
        {[["firstName", t("Nombre", "First name"), "text"], ["lastName", t("Apellidos", "Last name"), "text"], ["email", "Email", "email"]].map(([name,label,type]) =>
            <label key={name}>{label}<input required maxLength={120} name={name} type={type} value={form[name]} onChange={update} disabled={busy}/></label>
        )}
        <label className="fr-check"><input name="privacyConsent" type="checkbox" required checked={form.privacyConsent} onChange={update} disabled={busy}/><span>{t("He leído la", "I have read the")} <a href="/privacy" target="_blank" rel="noopener noreferrer">{t("política de privacidad", "privacy policy")}</a>.</span></label>
        <label className="fr-check"><input name="newsletterConsent" type="checkbox" checked={form.newsletterConsent} onChange={update} disabled={busy}/><span>{t("Quiero recibir recursos, inspiración y novedades de The Women's Ground por email.", "I'd like to receive resources, inspiration and news from The Women's Ground by email.")}</span></label>
        {error && <p role="alert">{error}</p>}
        {url ? <div role="status"><p>{t("¡Tu PDF está listo! El enlace caduca en 10 minutos.", "Your PDF is ready! The link expires in 10 minutes.")}</p><a className="fr-button" href={url}>{t("Descargar PDF", "Download PDF")}</a><button type="submit" className="fr-text-button" disabled={busy}>{t("Renovar enlace", "Renew link")}</button></div> :
        <button className="fr-button" type="submit" disabled={busy || !form.privacyConsent}>{busy ? t("Preparando…", "Preparing…") : t("Conseguir mi PDF", "Get my PDF")}</button>}
    </form>;
};
