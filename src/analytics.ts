type Gtag = (...args: unknown[]) => void;

declare global {
  interface Window {
    dataLayer?: unknown[];
    gtag?: Gtag;
  }
}

const measurementId = import.meta.env.VITE_GA_MEASUREMENT_ID?.trim();
const basePageTitle = "3 Years with ChatGPT | OverKill Hill P³";

function pageTitleForHash(): string {
  const sectionId = window.location.hash.slice(1);
  if (!sectionId) return document.title || basePageTitle;

  const heading = document
    .getElementById(sectionId)
    ?.querySelector("h1, h2, h3")
    ?.textContent?.replace(/\s+/g, " ")
    .trim();

  return heading ? `${heading} | ${basePageTitle}` : document.title || basePageTitle;
}

export function initializeAnalytics(): () => void {
  if (!import.meta.env.PROD) return () => {};

  if (!measurementId) {
    console.warn(
      "Google Analytics is not configured. Set VITE_GA_MEASUREMENT_ID in the production build environment.",
    );
    return () => {};
  }

  window.dataLayer ??= [];
  window.gtag ??= (...args: unknown[]) => {
    window.dataLayer?.push(args);
  };

  window.gtag("js", new Date());
  window.gtag("config", measurementId, { send_page_view: false });

  const scriptAlreadyLoaded = Array.from(
    document.querySelectorAll<HTMLScriptElement>("script[data-ga4-measurement-id]"),
  ).some((script) => script.dataset.ga4MeasurementId === measurementId);

  if (!scriptAlreadyLoaded) {
    const script = document.createElement("script");
    script.async = true;
    script.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(measurementId)}`;
    script.dataset.ga4MeasurementId = measurementId;
    document.head.append(script);
  }

  const sendPageView = () => {
    window.gtag?.("event", "page_view", {
      page_title: pageTitleForHash(),
      page_location: window.location.href,
      page_path: `${window.location.pathname}${window.location.search}${window.location.hash}`,
    });
  };

  sendPageView();
  window.addEventListener("hashchange", sendPageView);
  return () => window.removeEventListener("hashchange", sendPageView);
}