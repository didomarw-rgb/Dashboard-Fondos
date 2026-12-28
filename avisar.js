// Aviso semanal por correo: compara la última semana cerrada con la anterior.
// Publica una "issue" que menciona a AVISAR_A y GitHub se la envía por correo.
// Usa la misma función de señales que la página (la lee de index.html).
const fs = require("fs"), { spawnSync } = require("child_process");
const AVISAR_A = "didomarw-rgb";
const WEB = "https://didomarw-rgb.github.io/Dashboard-Fondos/";
const NOM = { entrada: "Entrada", seguimiento: "Seguimiento", salida: "Salida", mantener_alerta: "Mantener", vigilar: "Vigilar", sin_datos: "Sin datos" };

const html = fs.readFileSync("index.html", "utf8");
const ini = html.indexOf("function calcMA("), fin = html.indexOf("const S={entrada");
if (ini < 0 || fin < 0) throw new Error("No encuentro calcSignal en index.html");
const { calcSignal, estadoMA30 } = new Function(html.slice(ini, fin) + ";return{calcSignal,estadoMA30};")();

const iso = d => d.toISOString().slice(0, 10);
const mas = (s, n) => { const d = new Date(s + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return iso(d); };
const fecha = s => s.slice(8, 10) + "/" + s.slice(5, 7);
const hoyS = process.env.HOY || iso(new Date());
const domingo = mas(hoyS, -new Date(hoyS + "T12:00:00Z").getUTCDay());
const semana = mas(domingo, -7), previa = mas(semana, -7), viernes = mas(semana, 5);

const fondos = JSON.parse(fs.readFileSync("fondos.json", "utf8"));
const val = JSON.parse(fs.readFileSync("valores.json", "utf8")).fondos;
const filas = [], sin = [], faltaViernes = [];
for (const f of fondos) {
  const v = val[f.codigo], h = v ? v.semanas.map(([date, price]) => ({ date, price })) : [];
  const hasta = s => h.filter(x => x.date <= s);
  if (!h.some(x => x.date === semana)) { sin.push(f.nombre); continue; }
  if (v.ultimo < viernes) faltaViernes.push(f.nombre);
  const a = hasta(semana), b = hasta(previa);
  filas.push({ n: f.nombre, b: f.bloque, s: calcSignal(a).signal, ma: estadoMA30(a, domingo), p: calcSignal(b).signal, r: (a[a.length - 1].price / b[b.length - 1].price - 1) * 100 });
}
const pc = r => (r >= 0 ? "+" : "−") + Math.abs(r).toFixed(1).replace(".", ",") + "%";
const cuenta = (k, s) => filas.filter(f => f[k] === s).length;
const nuevos = s => filas.filter(f => f.s === s && f.p !== s).sort((x, y) => y.r - x.r);
const lineas = l => l.map(f => `- **${f.n}** (${f.b}) · ${pc(f.r)} en la semana · antes: ${NOM[f.p]}`).join("\n");
const ent = nuevos("entrada"), sal = nuevos("salida"), fuera = filas.filter(f => f.p === "entrada" && f.s !== "entrada");

const m = [`**Semana del ${fecha(mas(semana, 1))} al ${fecha(viernes)}**`, "",
  "| Señal | Ahora | Semana anterior |", "| --- | --- | --- |",
  ...["entrada", "seguimiento", "salida", "mantener_alerta"].map(s => `| ${NOM[s]} | ${cuenta("s", s)} | ${cuenta("p", s)} |`), "",
  "### Nuevos en Entrada", "", ent.length ? lineas(ent) : "Ninguno.", "",
  "### Nuevos en Salida", "", sal.length ? lineas(sal) : "Ninguno."];
const pierden = filas.filter(f => f.ma.pierde).sort((x, y) => x.ma.pct - y.ma.pct), debajo = filas.filter(f => f.ma.debajo).length;
m.push("", "### ⬇ Pierden la MA30", "", pierden.length ? pierden.map(f => `- **${f.n}** (${f.b}) · ${pc(f.r)} en la semana · ${pc(f.ma.pct)} respecto a su media`).join("\n") : "Ninguno.",
  "", `En total hay ${debajo} por debajo de su MA30. Si tienes alguno, revisa tu regla de salida. Muchos la recuperan en pocas semanas.`);
if (fuera.length) m.push("", "### Dejan de estar en Entrada", "", fuera.map(f => `- ${f.n} · ahora: ${NOM[f.s]}`).join("\n"));
if (faltaViernes.length) m.push("", `Sin el valor del viernes en ${faltaViernes.length} fondos (festivo o publicación tardía). Su señal puede cambiar${faltaViernes.length <= 8 ? ": " + faltaViernes.join(", ") : ""}.`);
if (sin.length) m.push("", `⚠️ Sin ningún valor de esa semana: ${sin.join(", ")}.`);
m.push("", `[Ver los gráficos](${WEB})`, "", "Las señales orientan, no son una orden de compra.", "", `@${AVISAR_A}`);

const prueba = process.argv.includes("--prueba"), ver = process.argv.includes("--ver");
const titulo = `Fondos, semana del ${mas(semana, 1).split("-").reverse().join("/")} · ${ent.length} a entrada, ${sal.length} a salida, ${pierden.length} pierden la MA30`;
console.log(titulo + "\n\n" + m.join("\n"));
if (!ver) {
  const gh = (a, input) => spawnSync("gh", a, { input, encoding: "utf8" });
  if (!prueba) {
    const l = gh(["issue", "list", "--state", "all", "--limit", "30", "--json", "title"]);
    if (l.status !== 0) { console.error(l.stderr); process.exit(1); }
    if (JSON.parse(l.stdout).some(x => x.title.startsWith(titulo.split(" · ")[0]))) { console.log("Esa semana ya se avisó."); process.exit(0); }
  }
  const r = gh(["issue", "create", "--title", (prueba ? "[Prueba] " : "") + titulo, "--body-file", "-"], m.join("\n"));
  console.log(r.stdout || r.stderr);
  process.exit(r.status === 0 ? 0 : 1);
}
