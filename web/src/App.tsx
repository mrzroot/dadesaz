import React, { lazy, Suspense, useEffect, useRef, useState } from "react";
import {
  CheckCircle2,
  Database,
  Download,
  FlaskConical,
  Play,
  ShieldAlert,
  Table as TableIcon,
} from "lucide-react";
import { dict, Lang } from "./i18n";
import { RelationalMatrixCanvas } from "./RelationalMatrixCanvas";
import { ThemeToggle, applyThemeAttributes, type ThemeMode } from "./ThemeToggle";

const showcaseOnly = import.meta.env.VITE_SHOWCASE_ONLY === "true";
const SampleWorkshop = lazy(() => import("./SampleWorkshop").then(({ SampleWorkshop }) => ({ default: SampleWorkshop })));

interface TemplateSummary {
  name: string;
  title_fa: string;
  title_en: string;
  tables: string[];
}

const FALLBACK_TEMPLATES: TemplateSummary[] = [
  { name: "ecommerce", title_fa: "تجارت الکترونیک (فروشگاه و سفارش‌ها)", title_en: "E-Commerce", tables: ["customers", "products", "orders"] },
  { name: "inventory", title_fa: "انبارداری و زنجیره تأمین", title_en: "Inventory", tables: ["warehouses", "stock_items"] },
  { name: "crm", title_fa: "مدیریت ارتباط با مشتری (CRM)", title_en: "CRM", tables: ["accounts", "contacts"] },
  { name: "online_shop", title_fa: "فروشگاه اینترنتی و سبد خرید", title_en: "Online Shop", tables: ["shoppers", "invoices"] },
  { name: "customer_support", title_fa: "پشتیبانی مشتریان و تیکت‌ها", title_en: "Customer Support", tables: ["agents", "tickets"] },
  { name: "subscriptions", title_fa: "سامانه اشتراک و تمدید دوره‌ای", title_en: "Subscriptions", tables: ["plans", "subscribers"] },
  { name: "saas", title_fa: "پلتفرم نرم‌افزار ابری (SaaS)", title_en: "SaaS", tables: ["workspaces", "members"] },
  { name: "booking", title_fa: "سامانه رزرواسیون و نوبت‌دهی", title_en: "Booking", tables: ["venues", "reservations"] },
  { name: "education", title_fa: "پلتفرم آموزش آنلاین و دوره‌ها", title_en: "Education", tables: ["courses", "enrollments"] },
  { name: "employees", title_fa: "منابع انسانی و مدیریت کارکنان", title_en: "Employees", tables: ["departments", "staff"] },
];

const FALLBACK_DATA: Record<string, Record<string, unknown>[]> = {
  customers: [
    { id: 1, full_name: "سارا زارع", phone: "0900-000-4182", national_id: "TEST-IR-49182034", city: "تهران", joined_jalali: "1404-08-14" },
    { id: 2, full_name: "امیر محمدی", phone: "0900-000-7721", national_id: "TEST-IR-77201944", city: "مشهد", joined_jalali: "1404-11-02" },
    { id: 3, full_name: "نگار رضایی", phone: "0900-000-1953", national_id: "TEST-IR-19538810", city: "اصفهان", joined_jalali: "1405-02-19" },
  ],
  orders: [
    { id: 1, customer_id: 1, status: "پرداخت‌شده", total_toman: 1450000, payment_card_test: "0000-TEST-4812-9031", order_date_jalali: "1405-04-11" },
    { id: 2, customer_id: 2, status: "در حال ارسال", total_toman: 890000, payment_card_test: "0000-TEST-1182-5540", order_date_jalali: "1405-06-23" },
  ],
};

function DadesazLogo() {
  return (
    <svg width="34" height="34" viewBox="0 0 36 36" fill="none" aria-hidden="true">
      <rect x="3" y="4" width="30" height="28" rx="7" fill="#3730a3" />
      <path d="M10 12h16M10 18h10M10 24h14" stroke="#faf7f2" strokeWidth="2.4" strokeLinecap="round" />
      <circle cx="25" cy="18" r="3" fill="#fb923c" />
    </svg>
  );
}

export function App() {
  const [lang, setLang] = useState<Lang>(() => {
    const saved = document.documentElement.lang;
    if (saved === "fa" || saved === "en") return saved;
    return /^fa/i.test(navigator.language || "") ? "fa" : "en";
  });
  const [theme, setTheme] = useState<ThemeMode>(() => {
    try {
      const m = localStorage.getItem("mrz-theme");
      if (m === "light" || m === "dark") return m;
    } catch { /* browser storage unavailable */ }
    return "auto";
  });
  const [view, setView] = useState<"intro" | "app">("intro");
  const heroHostRef = useRef<HTMLElement | null>(null);
  const erCardRef = useRef<HTMLDivElement | null>(null);
  const [online, setOnline] = useState(false);
  const [operationError, setOperationError] = useState(false);

  const [templates, setTemplates] = useState<TemplateSummary[]>(FALLBACK_TEMPLATES);
  const [selectedTpl, setSelectedTpl] = useState("ecommerce");
  const [count, setCount] = useState(12);
  const [seed, setSeed] = useState(42);
  const [tables, setTables] = useState<Record<string, Record<string, unknown>[]>>(FALLBACK_DATA);
  const [activeTable, setActiveTable] = useState<string>("customers");
  const [busy, setBusy] = useState(false);

  const t = dict[lang];

  useEffect(() => {
    document.documentElement.lang = lang;
    document.documentElement.dir = lang === "fa" ? "rtl" : "ltr";
    try { localStorage.setItem("mrz-lang", lang); } catch { /* browser storage unavailable */ }
    const url = new URL(window.location.href);
    if (url.searchParams.get("lang") && url.searchParams.get("lang") !== lang) {
      url.searchParams.set("lang", lang);
      history.replaceState(history.state, "", url);
    }
  }, [lang]);

  useEffect(() => {
    applyThemeAttributes(theme);
    try { localStorage.setItem("mrz-theme", theme === "auto" ? "system" : theme); } catch { /* browser storage unavailable */ }
  }, [theme]);

  useEffect(() => {
    if (showcaseOnly) return;
    (async () => {
      try {
        const res = await fetch("/api/templates");
        if (!res.ok) return;
        const json = await res.json();
        if (!Array.isArray(json.templates)) return;
        setTemplates(json.templates);
        setOnline(true);
      } catch {
        setOnline(false);
      }
    })();
  }, []);

  const handleGenerate = async () => {
    setBusy(true);
    setOperationError(false);
    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ template: selectedTpl, count, seed }),
      });
      if (!res.ok) throw new Error("generation failed");
      const json = await res.json();
      setTables(json.tables);
      const first = Object.keys(json.tables)[0];
      if (first) setActiveTable(first);
    } catch {
      setOperationError(true);
    } finally {
      setBusy(false);
    }
  };

  const handleDownload = async (fmt: "jsonl" | "sql") => {
    if (!online) return;
    setOperationError(false);
    try {
      const res = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ template: selectedTpl, count, seed, format: fmt }),
      });
      if (!res.ok) throw new Error("export failed");
      const url = URL.createObjectURL(await res.blob());
      const link = document.createElement("a");
      link.href = url;
      link.download = `${selectedTpl}.${fmt}`;
      link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    } catch {
      setOperationError(true);
    }
  };

  const tableNames = Object.keys(tables);
  const currentRows = tables[activeTable] || (tableNames[0] ? tables[tableNames[0]] : []);
  const columns = currentRows.length > 0 ? Object.keys(currentRows[0]) : [];

  return (
    <div className="ds-shell">
      <nav className="ds-nav">
        <div className="ds-brand">
          <DadesazLogo />
          <div>
            <div>{t.brand}</div>
            <div style={{ fontSize: "0.75rem", color: "var(--muted)", fontWeight: 400 }}>{t.tagline}</div>
          </div>
        </div>
        <div className="ds-nav-actions">
          <button className={`ds-btn ${view === "intro" ? "ds-btn-primary" : ""}`} onClick={() => setView("intro")}>
            <FlaskConical size={16} /> {t.navIntro}
          </button>
          <button className={`ds-btn ${view === "app" ? "ds-btn-primary" : ""}`} onClick={() => setView("app")}>
            <Database size={16} /> {t.navApp}
          </button>
          <ThemeToggle lang={lang} mode={theme} onChange={setTheme} />
          <button
            type="button"
            className="mrz-lang-pill"
            dir="ltr"
            onClick={() => setLang(lang === "fa" ? "en" : "fa")}
            aria-label={lang === "fa" ? "Switch language to English" : "تغییر زبان به فارسی"}
          >
            <span className={lang === "fa" ? "on" : ""}>فا</span>
            <span className={lang === "en" ? "on" : ""}>EN</span>
          </button>
          <a className="ds-btn ds-gh" href="https://github.com/mrzroot/dadesaz" target="_blank" rel="noreferrer" aria-label="GitHub repository">
            <svg width="15" height="15" viewBox="0 0 16 16" aria-hidden="true">
              <path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z" />
            </svg>
            <span>GitHub</span>
          </a>
        </div>
      </nav>

      {view === "intro" ? (
        <>
          <section className="ds-hero-stage" ref={heroHostRef}>
            <RelationalMatrixCanvas hostRef={heroHostRef} targetRef={erCardRef} />
            <div className="ds-hero">
              <div>
                <span className="ds-pill">{t.heroBadge}</span>
                <h1 style={{ fontSize: "clamp(1.85rem, 3.4vw, 2.7rem)", lineHeight: 1.35, margin: "14px 0" }}>
                  {t.heroTitle}
                </h1>
                <p style={{ color: "var(--muted)", fontSize: "1.02rem", marginBottom: 20 }}>{t.heroDesc}</p>
                <div style={{ display: "flex", flexWrap: "wrap", gap: 10 }}>
                  <button className="ds-btn ds-btn-primary" onClick={() => setView("app")}>
                    <Play size={16} /> {t.openApp}
                  </button>
                </div>
                <p style={{ marginTop: 12, fontSize: "0.84rem", color: "var(--muted)" }}>
                  {lang === "fa"
                    ? "برای پاشش موج بذر seed=42 در گراف روابط، روی پس‌زمینه کلیک کنید."
                    : "Click anywhere in the backdrop to ripple a deterministic seed=42 batch into the ER graph."}
                </p>
                <div className="ds-card" style={{ marginTop: 16, borderColor: "var(--terracotta)" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8, fontWeight: 700, color: "var(--terracotta)" }}>
                    <ShieldAlert size={17} /> {t.safetyTitle}
                  </div>
                  <p style={{ margin: "6px 0 0", fontSize: "0.88rem", color: "var(--muted)" }}>{t.safetyDesc}</p>
                </div>
              </div>

              <div className="ds-card" ref={erCardRef} style={{ position: "relative", zIndex: 1 }}>
                <strong style={{ display: "block", marginBottom: 12 }}>{t.erTitle}</strong>
                <svg viewBox="0 0 540 230" width="100%" aria-label="Relational Persian Schema Diagram">
                  <rect x="16" y="20" width="150" height="88" rx="10" fill="var(--surface-alt)" stroke="var(--indigo)" strokeWidth="2" />
                  <text x="91" y="45" textAnchor="middle" fill="var(--indigo)" fontSize="13" fontWeight="700">customers</text>
                  <text x="91" y="66" textAnchor="middle" fill="var(--text)" fontSize="10">id • full_name (FA)</text>
                  <text x="91" y="83" textAnchor="middle" fill="var(--muted)" fontSize="10">0900-000-XXXX • TEST-IR</text>

                  <rect x="366" y="20" width="154" height="88" rx="10" fill="var(--surface-alt)" stroke="var(--teal)" strokeWidth="2" />
                  <text x="443" y="45" textAnchor="middle" fill="var(--teal)" fontSize="13" fontWeight="700">products</text>
                  <text x="443" y="66" textAnchor="middle" fill="var(--text)" fontSize="10">id • title (FA)</text>
                  <text x="443" y="83" textAnchor="middle" fill="var(--muted)" fontSize="10">price_toman • in_stock</text>

                  <rect x="172" y="132" width="196" height="86" rx="12" fill="var(--surface-alt)" stroke="var(--terracotta)" strokeWidth="2" />
                  <text x="270" y="158" textAnchor="middle" fill="var(--terracotta)" fontSize="13" fontWeight="700">orders (Seed=42)</text>
                  <text x="270" y="178" textAnchor="middle" fill="var(--text)" fontSize="10">customer_id (1:N FK) • product_ids (M:N)</text>
                  <text x="270" y="196" textAnchor="middle" fill="var(--muted)" fontSize="10">jalali_date: 1405-04-11</text>

                  <path d="M91 108 L215 132" stroke="var(--indigo)" strokeWidth="2.2" className="er-flow" fill="none" />
                  <path d="M443 108 L325 132" stroke="var(--teal)" strokeWidth="2.2" className="er-flow" fill="none" />
                </svg>
              </div>
            </div>
          </section>

          <section className="grid-3" style={{ marginBottom: 28 }}>
            {t.features.map((f) => (
              <div className="ds-card" key={f.title}>
                <h3 style={{ marginTop: 0, color: "var(--indigo)" }}>{f.title}</h3>
                <p style={{ margin: 0, color: "var(--muted)", fontSize: "0.9rem" }}>{f.desc}</p>
              </div>
            ))}
          </section>

          <section style={{ marginBottom: 28 }}>
            <h2>{t.templatesTitle}</h2>
            <div className="grid-3">
              {templates.map((tpl) => (
                <div className="ds-card" key={tpl.name}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <strong className="mono" style={{ color: "var(--terracotta)" }}>{tpl.name}</strong>
                    <button
                      className="ds-btn"
                      style={{ padding: "4px 10px", fontSize: "0.78rem" }}
                      onClick={() => {
                        setSelectedTpl(tpl.name);
                        setView("app");
                      }}
                    >
                      {lang === "fa" ? "اجرا" : "Try"}
                    </button>
                  </div>
                  <div style={{ margin: "6px 0", fontWeight: 600 }}>{lang === "fa" ? tpl.title_fa : tpl.title_en}</div>
                  <div className="mono" style={{ fontSize: "0.78rem", color: "var(--muted)" }}>{tpl.tables.join(" → ")}</div>
                </div>
              ))}
            </div>
          </section>

          <section className="ds-card">
            <h2 style={{ marginTop: 0 }}>{t.installTitle}</h2>
            <p><a href="https://github.com/mrzroot/dadesaz/blob/main/docs/INSTALL.md">{lang === "fa" ? "راهنمای نصب و محیط مجازی پایتون" : "Installation and Python virtual environment guide"}</a></p>
            <pre className="code-box" tabIndex={0} aria-label={t.installTitle}>
{`git clone https://github.com/mrzroot/dadesaz.git
cd dadesaz
python -m pip install -e .

dadesaz init
dadesaz templates list
dadesaz schema validate ./schema.yaml
dadesaz generate --schema ./schema.yaml --count 10000 --seed 42 --format jsonl
dadesaz export --input ./dataset.jsonl --format sql
dadesaz inspect ./dataset.jsonl
dadesaz benchmark`}
            </pre>
          </section>
        </>
      ) : !online ? (
        <Suspense fallback={<p role="status">{lang === "fa" ? "در حال بارگذاری نمونه" : "Loading sample"}</p>}>
          <SampleWorkshop lang={lang} selectedTemplate={selectedTpl} onTemplate={setSelectedTpl} />
        </Suspense>
      ) : (
        <main style={{ paddingTop: 24 }}>
          <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: 10, marginBottom: 18 }}>
            <div>
              <h1 style={{ margin: 0, fontSize: "1.6rem" }}>{t.labTitle}</h1>
              <div style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.86rem", color: online ? "var(--teal)" : "var(--terracotta)" }}>
                <CheckCircle2 size={15} /> {online ? t.daemonOnline : t.daemonPreview}
              </div>
            </div>
            <div style={{ display: "flex", gap: 8 }}>
              <button className="ds-btn" onClick={() => handleDownload("jsonl")} disabled={!online}>
                <Download size={15} /> {t.exportJsonl}
              </button>
              <button className="ds-btn ds-btn-accent" onClick={() => handleDownload("sql")} disabled={!online}>
                <Download size={15} /> {t.exportSql}
              </button>
            </div>
          </div>

          {operationError && <p role="alert">{lang === "fa" ? "عملیات انجام نشد. تنظیمات و دسترسی به سرویس محلی را بررسی کنید." : "The request failed. Check the settings and the local service."}</p>}
          <section className="ds-card" style={{ marginBottom: 20 }}>
            <div className="grid-3" style={{ alignItems: "end" }}>
              <label>
                <div style={{ fontSize: "0.85rem", fontWeight: 600, marginBottom: 6 }}>{t.selectTemplate}</div>
                <select
                  value={selectedTpl}
                  onChange={(e) => setSelectedTpl(e.target.value)}
                  style={{ width: "100%", padding: "9px 12px", borderRadius: 8, border: "1px solid var(--border)", background: "var(--bg)", color: "var(--text)", fontFamily: "inherit" }}
                >
                  {templates.map((tpl) => (
                    <option key={tpl.name} value={tpl.name}>
                      {tpl.name} — {lang === "fa" ? tpl.title_fa : tpl.title_en}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                <div style={{ fontSize: "0.85rem", fontWeight: 600, marginBottom: 6 }}>{t.rowCount}</div>
                <input
                  type="number"
                  min={1}
                  max={5000}
                  value={count}
                  onChange={(e) => setCount(Number(e.target.value) || 10)}
                  style={{ width: "100%", padding: "9px 12px", borderRadius: 8, border: "1px solid var(--border)", background: "var(--bg)", color: "var(--text)", fontFamily: "inherit" }}
                />
              </label>

              <div style={{ display: "flex", gap: 10, alignItems: "end" }}>
                <label style={{ flex: 1 }}>
                  <div style={{ fontSize: "0.85rem", fontWeight: 600, marginBottom: 6 }}>{t.seedLabel}</div>
                  <input
                    type="number"
                    value={seed}
                    onChange={(e) => setSeed(e.target.valueAsNumber || 0)}
                    style={{ width: "100%", padding: "9px 12px", borderRadius: 8, border: "1px solid var(--border)", background: "var(--bg)", color: "var(--text)", fontFamily: "inherit" }}
                  />
                </label>
                <button className="ds-btn ds-btn-primary" onClick={handleGenerate} disabled={busy || count < 1 || count > 5000 || !Number.isInteger(count)}>
                  <Play size={15} /> {t.generateBtn}
                </button>
              </div>
            </div>
          </section>

          <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginBottom: 14 }}>
            {tableNames.map((tn) => (
              <button key={tn} className={`ds-btn ${activeTable === tn ? "ds-btn-primary" : ""}`} onClick={() => setActiveTable(tn)}>
                <TableIcon size={14} /> <span className="mono">{tn}</span> ({tables[tn].length})
              </button>
            ))}
          </div>

          <div className="ds-table-wrap" tabIndex={0} role="region" aria-label={activeTable}>
            <table>
              <thead>
                <tr>
                  {columns.map((col) => (
                    <th key={col} className="mono">{col}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {currentRows.slice(0, 25).map((row, idx) => (
                  <tr key={idx}>
                    {columns.map((col) => {
                      const val = row[col];
                      const rendered = Array.isArray(val) || (typeof val === "object" && val !== null) ? JSON.stringify(val) : String(val ?? "NULL");
                      return <td key={col} dir="auto">{rendered}</td>;
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </main>
      )}
    </div>
  );
}
