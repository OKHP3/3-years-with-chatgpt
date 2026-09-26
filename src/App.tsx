import { useEffect, useState } from "react";
import { ArrowDown, ArrowUpRight, BookOpen, Download, Menu, X } from "lucide-react";
import { initializeAnalytics } from "./analytics";
import content from "./generated/content.json";
import pdfUrl from "../docs/publication/linkedin-series-3-years-with-chatgpt.pdf?url";
import docxUrl from "../docs/publication/linkedin-series-3-years-with-chatgpt.docx?url";

const base = import.meta.env.BASE_URL.replace(/\/$/, "");

function App() {
  const [menuOpen, setMenuOpen] = useState(false);

  useEffect(() => {
    const stopAnalytics = initializeAnalytics();
    const onKey = (event: KeyboardEvent) => event.key === "Escape" && setMenuOpen(false);
    window.addEventListener("keydown", onKey);
    return () => {
      window.removeEventListener("keydown", onKey);
      stopAnalytics();
    };
  }, []);

  return (
    <>
      <header className="site-header">
        <a className="brand" href="#top" aria-label="Back to top">
          <span className="brand-mark">OKH</span>
          <span>OverKill{"\u00a0"}Hill{"\u00a0"}P³</span>
        </a>
        <nav className={menuOpen ? "nav open" : "nav"} aria-label="Primary navigation">
          <a href="#story" onClick={() => setMenuOpen(false)}>The story</a>
          <a href="#chapters" onClick={() => setMenuOpen(false)}>8 chapters</a>
          <a href="#read" onClick={() => setMenuOpen(false)}>Read the paper</a>
        </nav>
        <button className="menu-button" onClick={() => setMenuOpen(!menuOpen)} aria-label="Toggle navigation" aria-expanded={menuOpen}>
          {menuOpen ? <X /> : <Menu />}
        </button>
      </header>

      <main>
      <section className="hero" id="top">
        <div className="hero-copy">
          <p className="eyebrow">A field note from the AI shift · 2022—2025</p>
          <h1>Three years<br />with <em>ChatGPT.</em></h1>
          <p className="dek">The chatbot was only the beginning. This is a plainspoken tour through the models, tools, tensions, and human choices that followed.</p>
          <div className="hero-actions">
            <a className="button primary" href="#chapters">Explore the series <ArrowDown size={17} /></a>
            <a className="text-link" href={pdfUrl} target="_blank" rel="noreferrer">Open the full paper <ArrowUpRight size={16} /></a>
          </div>
        </div>
        <div className="hero-art" aria-hidden="true">
          <span className="orbit orbit-one" />
          <span className="orbit orbit-two" />
          <div className="year-stack"><span>20</span><span>22</span><i>→</i><span>25</span></div>
          <p>People<br />+ prompts<br />+ possibility</p>
        </div>
      </section>

      <section className="manifesto" id="story">
        <p className="section-label">01 / The premise</p>
        <div>
          <h2>We did not just get a new tool.<br /><span>We got a new way to think out loud.</span></h2>
          <div className="manifesto-copy">
            <p>ChatGPT put a powerful language model behind a text box and invited everyone in. The years since have been noisy, astonishing, useful, imperfect, and deeply human.</p>
            <p>This series strips away the jargon. It follows the technology from autocomplete to custom assistants, while keeping a clear eye on what machines still cannot do for us.</p>
          </div>
        </div>
      </section>

      <section className="chapters" id="chapters">
        <div className="section-heading">
          <p className="section-label">02 / The visual series</p>
          <h2>Eight stops through<br />a fast-moving story.</h2>
        </div>
        <div className="chapter-grid">
          {content.chapters.map((chapter, index) => (
            <article className="chapter-card" key={chapter.number}>
              <div className="image-wrap">
                <img src={`${base}${chapter.image}`} alt={`Part ${chapter.number}: ${chapter.title}`} loading={index > 1 ? "lazy" : "eager"} />
                <span className="part-number">{chapter.number}</span>
              </div>
              <div className="card-copy">
                <h3>{chapter.title}</h3>
                <p>{chapter.summary}</p>
              </div>
            </article>
          ))}
        </div>
      </section>

      <section className="read-section" id="read">
        <div className="read-kicker"><BookOpen size={24} /><span>26 pages · long-form edition</span></div>
        <h2>Go beyond<br />the scroll.</h2>
        <p>Read the complete essay for the history, comparisons, hard questions, and the OverKill Hill point of view.</p>
        <div className="download-row">
          <a className="button light" href={pdfUrl} download><Download size={17} /> Download PDF</a>
          <a className="button outline" href={docxUrl} download><Download size={17} /> Download DOCX</a>
        </div>
      </section>
      </main>

      <footer>
        <div className="brand"><span className="brand-mark">OKH</span><span>OverKill{"\u00a0"}Hill{"\u00a0"}P³</span></div>
        <p>Revolutionizing AI architecture for the future of systems.</p>
        <a href="https://overkillhill.com" target="_blank" rel="noreferrer">overkillhill.com <ArrowUpRight size={14} /></a>
      </footer>
    </>
  );
}

export default App;