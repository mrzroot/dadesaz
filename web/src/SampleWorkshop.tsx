import { useState } from "react";
import { Database, Download, Link2 } from "lucide-react";
import type { Lang } from "./i18n";
import sample from "./sample-data";

interface Relationship {
  fromTable: string;
  fromField: string;
  toTable: string;
  toField: string;
  cardinality: string;
}

interface Example {
  summary: { name: string; title_fa: string; title_en: string };
  tables: Record<string, Record<string, unknown>[]>;
  relationships: Relationship[];
}

const examples: Record<string, Example> = sample.examples;

export function SampleWorkshop({ lang, selectedTemplate, onTemplate }: {
  lang: Lang;
  selectedTemplate: string;
  onTemplate: (name: string) => void;
}) {
  const fa = lang === "fa";
  const [selectedTable, setSelectedTable] = useState("");
  const example = examples[selectedTemplate] ?? examples.ecommerce;
  const tables = Object.entries(example.tables);
  const [tableName, rows] = tables.find(([name]) => name === selectedTable) ?? tables[0];
  const columns = Object.keys(rows[0] ?? {});
  const number = new Intl.NumberFormat(fa ? "fa-IR" : "en");

  function download() {
    const jsonl = tables.flatMap(([name, records]) => records.map((row) => JSON.stringify(
      tables.length === 1 ? row : { _table: name, ...row },
    ))).join("\n") + "\n";
    const url = URL.createObjectURL(new Blob([jsonl], { type: "application/x-ndjson" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = `${example.summary.name}-seed-${sample.seed}.jsonl`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <main className="sample-workshop">
      <div className="sample-header">
        <div>
          <h1>{fa ? "کارگاه دادهٔ نمونه" : "Sample data workshop"}</h1>
          <p>{fa
            ? <>این رکوردهای مصنوعی با موتور پایتون داده‌ساز و بذر {number.format(sample.seed)} تولید شده‌اند. برای تولید داده با بذر و تعداد دلخواه، فرمان <code dir="ltr">dadesaz serve</code> را اجرا کنید.</>
            : <>These synthetic records were generated with the DADEHSAZ Python engine at seed {sample.seed}. Run <code dir="ltr">dadesaz serve</code> to generate a custom dataset.</>}</p>
        </div>
        <button type="button" className="ds-btn ds-btn-primary" onClick={download}>
          <Download size={17} aria-hidden="true" /> {fa ? "دانلود نمونهٔ JSONL" : "Download sample JSONL"}
        </button>
      </div>
      <div className="workshop-board">
        <aside>
          <label>
            {fa ? "قالب داده" : "Dataset template"}
            <select value={example.summary.name} onChange={(event) => { onTemplate(event.target.value); setSelectedTable(""); }}>
              {Object.values(examples).map(({ summary }) => (
                <option key={summary.name} value={summary.name}>{fa ? summary.title_fa : summary.title_en}</option>
              ))}
            </select>
          </label>
          <div className="workshop-tables" role="group" aria-label={fa ? "جدول‌های نمونه" : "Sample tables"}>
            {tables.map(([name, records]) => (
              <button key={name} type="button" className="ds-btn" onClick={() => setSelectedTable(name)} aria-pressed={name === tableName}>
                <Database size={16} aria-hidden="true" /><bdi className="mono">{name}</bdi><span>{number.format(records.length)}</span>
              </button>
            ))}
          </div>
        </aside>
        <section key={tableName} className="workshop-records" aria-labelledby="workshop-table">
          <h2 id="workshop-table"><bdi className="mono">{tableName}</bdi></h2>
          <div className="ds-table-wrap" tabIndex={0} role="region" aria-labelledby="workshop-table">
            <table>
              <thead><tr>{columns.map((column) => <th scope="col" key={column} className="mono" dir="ltr">{column}</th>)}</tr></thead>
              <tbody>{rows.map((row, index) => (
                <tr key={index}>{columns.map((column) => (
                  <td key={column} dir="auto">{typeof row[column] === "object" ? JSON.stringify(row[column]) : String(row[column] ?? "NULL")}</td>
                ))}</tr>
              ))}</tbody>
            </table>
          </div>
          {example.relationships.length > 0 && <section className="workshop-relations">
            <h3><Link2 size={17} aria-hidden="true" /> {fa ? "کلیدهای خارجی اسکیما" : "Schema foreign keys"}</h3>
            <ul>
              {example.relationships.map((relation) => (
                <li key={`${relation.fromTable}.${relation.fromField}`}>
                  <bdi className="mono" dir="ltr">{relation.fromTable}.{relation.fromField} → {relation.toTable}.{relation.toField}</bdi>
                  <bdi className="mono" dir="ltr">{relation.cardinality === "many_to_many" ? "M:N" : "1:N"}</bdi>
                </li>
              ))}
            </ul>
          </section>}
        </section>
      </div>
    </main>
  );
}
