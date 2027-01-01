#!/usr/bin/env python3
"""Test di fumo di HYDROGEN · Terraferma 1532.

Apre index.html in Chromium headless (Playwright), fa girare la simulazione per
oltre 60 giorni simulati e controlla le meccaniche del comune:
elezioni del sindaco con bilancio, Libro delle Carte, Voci del borgo,
indice di rinascita, scheda Osservatorio «Comune», manutenzione e ordine
pubblico (ronda giorno/notte, furti sventati), bottega con creazioni,
scoperte inattese a catena e mastro visibile al banco in piazza,
desideri del borgo (preghiere in percentuale, grazia concessa e pagina dedicata),
argine della roggia (continuo, angolo chiuso, varco per la strada),
compatibilita' con un salvataggio v3 vecchio e ricarica del salvataggio nuovo.

Uso:
    python tests/test_smoke.py
Serve il pacchetto Python `playwright` con Chromium installato.
"""
import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
URL_NEW = (ROOT / "index.html").as_uri() + "?nuovo"
URL_SAVE = (ROOT / "index.html").as_uri()
SAVE_KEY = "hydrogen-terraferma-v3"
ARGS = ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]

# Neutralizza i draw call WebGL: in headless il rendering e' su CPU (SwiftShader) e
# dopo qualche giorno simulato diventa lentissimo. La logica e il DOM girano identici.
STUB_GL = """
(() => {
  for (const name of ['WebGL2RenderingContext', 'WebGLRenderingContext']) {
    const C = window[name]; if (!C) continue;
    for (const m of ['drawArrays', 'drawElements', 'drawArraysInstanced', 'drawElementsInstanced', 'drawRangeElements']) {
      if (C.prototype[m]) C.prototype[m] = function () {};
    }
  }
})();
"""


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def attach_errors(page, bucket, prefix=""):
    page.on("console", lambda m: bucket.append(prefix + "CONSOLE " + m.text) if m.type == "error" else None)
    page.on("pageerror", lambda e: bucket.append(prefix + "PAGEERROR: " + str(e)))


def advance(page, ticks, chunk=120):
    left = ticks
    while left > 0:
        n = min(chunk, left)
        page.evaluate("(n) => { for (let i = 0; i < n; i++) HYDROGEN.tick(1, 0.1); }", n)
        left -= n


def state(page):
    return page.evaluate("""() => {
        const w = HYDROGEN.world;
        return {
          day: w.hist && w.hist.length ? w.hist[w.hist.length - 1].d : 0,
          hist: (w.hist || []).length,
          elezioni: (w.elezioni || []).length,
          evals: (w.elezioni || []).filter(e => e.eval).length,
          carte: (w.carte || []).length,
          carteAtt: (w.carte || []).filter(c => c.stato === 'attiva').length,
          carteMulte: (w.carte || []).reduce((s, c) => s + (c.multe || 0), 0),
          voci: (w.voci || []).length,
          indice: w.indice,
          traiett: (w.traiett || []).length,
          marigo: (HYDROGEN.people.get(w.marigoId) || {}).name,
          prog: w.marigoProgram,
          pop: HYDROGEN.villagers.length,
          chron: (w.chron || []).length,
          manutPagati: w.manut ? w.manut.giorniPagati : 0,
          manutSaltati: w.manut ? w.manut.giorniSaltati : 0,
          furtiSventati: w.manut ? w.manut.furtiSventati : 0,
          furtiSubiti: w.manut ? w.manut.furtiSubiti : 0,
          oggetti: Object.values(w.oggetti || {}).reduce((s, n) => s + n, 0),
          scoperte: (w.scoperte || []).length,
          creazioni: (w.creazioni || []).length,
        };
    }""")


def wait_game(page):
    page.wait_for_function("() => window.HYDROGEN && window.HYDROGEN.world", timeout=30000)


def run():
    t0 = time.time()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=ARGS)

        # ------------------------------------------------------------------
        # 1. Borgo nuovo: 60+ giorni simulati
        # ------------------------------------------------------------------
        ctx = browser.new_context(viewport={"width": 1280, "height": 720})
        page = ctx.new_page()
        page.add_init_script(STUB_GL)
        errs = []
        attach_errors(page, errs, "nuovo: ")
        page.goto(URL_NEW)
        wait_game(page)
        page.evaluate("() => { HYDROGEN.setSpeed(20); }")
        last_day = 0
        while True:
            advance(page, 480)
            st = state(page)
            if st["day"] - last_day >= 15:
                print(f"  [nuovo] t={time.time() - t0:4.1f}s giorno={st['day']:3d} "
                      f"elezioni={st['elezioni']} carte={st['carteAtt']}/{st['carte']} "
                      f"voci={st['voci']} indice={st['indice']} pop={st['pop']} "
                      f"manut={st['manutPagati']}/{st['manutSaltati']} furti={st['furtiSventati']}/{st['furtiSubiti']} "
                      f"creati={st['oggetti']} scoperte={st['scoperte']}", flush=True)
                last_day = st["day"]
            if st["day"] >= 61 or time.time() - t0 > 90:
                break
        st = state(page)
        check(not errs, "errori console/pagina nel borgo nuovo: " + "; ".join(errs[:5]))
        check(st["day"] >= 55, f"la simulazione non e' avanzata: giorno {st['day']}")
        check(st["elezioni"] >= 2, f"attese almeno 2 elezioni, trovate {st['elezioni']}")
        check(st["evals"] >= 1, "manca il bilancio del sindaco uscente")
        check(st["carte"] >= 1 and st["carteAtt"] >= 1, f"Libro delle Carte vuoto o senza carte attive: {st}")
        check(st["carteMulte"] > 0, "nessuna multa inflitta per carte non rispettate")
        check(st["voci"] > 0, "nessuna voce del borgo registrata")
        check(st["indice"] is not None and 0 <= st["indice"] <= 100, f"indice non valido: {st['indice']}")
        check(st["traiett"] >= st["day"] - 2, f"traiettoria incompleta: {st['traiett']} su {st['day']} giorni")
        check(st["manutPagati"] >= 40, f"manutenzione pagata troppo poco: {st['manutPagati']} giorni")
        check(st["furtiSventati"] >= 2, f"la ronda non ha sventato furti: {st['furtiSventati']}")
        check(st["oggetti"] >= 2 and st["creazioni"] >= 2, f"bottega ferma: oggetti={st['oggetti']} creazioni={st['creazioni']}")
        check(st["scoperte"] >= 1, f"nessuna scoperta inattesa in bottega: {st['scoperte']}")

        det = page.evaluate("""() => {
            const w = HYDROGEN.world;
            return {
              elez: w.elezioni.map(e => ({
                yr: e.yr, winner: e.winner, votes: e.votes, total: e.total,
                program: e.program, nCands: e.candidates.length,
                candsOk: e.candidates.every(c => typeof c.votes === 'number' && c.votes >= 0),
                evalOk: e.eval ? !!e.eval.giudizio : null,
              })),
              carte: w.carte.map(c => ({ n: c.n, titolo: c.titolo, obbligo: c.obbligo, stato: c.stato, signers: c.signers.length })),
              vociOk: w.voci.every(v => v.an && v.text && v.d),
              histOk: w.hist.every(h => typeof h.indice === 'number' && typeof h.pop === 'number'),
              traiettOk: w.traiett.every(t => Array.isArray(t) && t.length === 2 && t[1] >= 0 && t[1] <= 100),
              voto: w.votoRecente,
              eval: w.marigoEval,
              chron: w.chron.map(c => c.t),
              manutVoci: Object.keys(w.manut.voci),
              manutEffOk: Object.values(w.manut.voci).every(v => typeof v.eff === 'number' && v.eff >= 0 && v.eff <= 1),
              manutGiri: w.manut.ronda.giri,
              scoperteOk: w.scoperte.every(s => HYDROGEN.manut.scoperte.some(q => q.id === s)),
              ricetteOk: HYDROGEN.manut.ricette.length >= 10 && HYDROGEN.manut.scoperte.length >= 7,
              creazioniOk: w.creazioni.every(c => c.nome && c.testo && c.d && (c.esito === 'creato' || c.esito === 'scoperta')),
              evCatOk: ['manutenzione', 'guardia', 'creazione', 'invenzione'].every(k => (w.evCount[k] || 0) >= 1),
            };
        }""")
        check(all(e["candsOk"] for e in det["elez"]), "voti dei candidati non validi")
        check(all(e["total"] >= 10 for e in det["elez"]), "elettori troppo pochi: il voto non e' di tutti gli adulti")
        check(sum(1 for e in det["elez"] if e["evalOk"] is not None) >= 1, "nessuna elezione con bilancio")
        check(all(c["titolo"] and c["obbligo"] for c in det["carte"]), "carta senza titolo o obbligo")
        check(det["vociOk"], "voce del borgo malformata")
        check(det["histOk"], "world.hist senza indice di rinascita")
        check(det["traiettOk"], "traiettoria malformata")
        check(any("elessero sindaco" in t for t in det["chron"]), "cronaca senza elezione del sindaco")
        check(any("Libro delle Carte" in t for t in det["chron"]), "cronaca senza Libro delle Carte")
        check(any("Bilancio del sindaco" in t for t in det["chron"]), "cronaca senza bilancio del sindaco")
        check(det["manutVoci"] == ["acqua", "fogne", "strade", "guardia"], f"voci di manutenzione mancanti: {det['manutVoci']}")
        check(det["manutEffOk"], "efficienza di manutenzione fuori da 0..1")
        check(det["manutGiri"] >= 10, f"la guardia non ha girato abbastanza di ronda: {det['manutGiri']} giri")
        check(det["scoperteOk"] and det["creazioniOk"], "scoperte o creazioni malformate")
        check(det["ricetteOk"], "ricette o scoperte del borgo troppo poche")
        check(det["evCatOk"], "nel Registro mancano categorie di manutenzione, guardia, creazioni o invenzioni")
        check(any("manutenzione" in t.lower() for t in det["chron"]), "cronaca senza manutenzione")
        check(any("ronda" in t or "ladri" in t for t in det["chron"]), "cronaca senza ronda o furti sventati")
        check(any("scoprì per prova" in t for t in det["chron"]), "cronaca senza scoperte inattese")

        # --- interfaccia: scheda Comune e ciclo di tutte le schede ---
        page.click("#btn-comune")
        page.wait_for_timeout(400)
        com = page.evaluate("""() => ({
            tabOn: document.getElementById('obs-comune').classList.contains('on'),
            tiles: [...document.querySelectorAll('#obs-comune .tile b')].map(e => e.textContent),
            carte: document.querySelectorAll('#obs-comune .carta').length,
            voci: document.querySelectorAll('#obs-comune .voce').length,
            storico: document.querySelectorAll('#cm-storico tr').length,
            canvasIndice: document.querySelectorAll('#cm-indice canvas').length,
            votoRows: document.querySelectorAll('#cm-voto-list .vrow').length,
            manutRows: document.querySelectorAll('#cm-manut .mrow').length,
            manutSub: (document.getElementById('cm-manut-sub') || {}).textContent || '',
            creazioni: document.querySelectorAll('#cm-creazioni .voce').length,
            creSub: (document.getElementById('cm-cre-sub') || {}).textContent || '',
            resLine: document.getElementById('res-line').textContent,
            over: [...document.querySelectorAll('#obs-comune *')].filter(el => el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0).length,
        })""")
        check(com["tabOn"], "la scheda Comune non si e' aperta")
        check(all(t.strip() not in ("", "–", "—") for t in com["tiles"]), f"tile della scheda Comune vuote: {com['tiles']}")
        check(com["carte"] >= 1 and com["voci"] >= 1 and com["storico"] >= 2, f"scheda Comune incompleta: {com}")
        check(com["canvasIndice"] == 1, "grafico indice assente nella scheda Comune")
        check(com["votoRows"] >= 2, "barre dei voti assenti nella scheda Comune")
        check(com["manutRows"] == 4, f"righe di manutenzione mancanti nella scheda Comune: {com['manutRows']}")
        check("ducati" in com["manutSub"] and "furti" in com["manutSub"], f"riepilogo manutenzione incompleto: {com['manutSub']}")
        check(com["creazioni"] >= 1 and "scoperte" in com["creSub"] and "bottega" in com["creSub"], f"creazioni assenti nella scheda Comune: {com}")
        check(len(com["resLine"]) > 0 and "🧭" in com["resLine"] and "🛠" in com["resLine"], "barra risorse senza indice o manutenzione")
        check(com["over"] == 0, f"scheda Comune con elementi che sbordano: {com['over']}")
        for tb in ["borgo", "persone", "sapere", "comune", "desideri", "registro"]:
            page.click(f"#obs nav button[data-tab='{tb}']")
            page.wait_for_timeout(120)
        page.click("#obs-close")
        check(not errs, "errori console/pagina dopo le schede dell'Osservatorio: " + "; ".join(errs[:5]))

        # --- la guardia fa la ronda anche di notte, con la lanterna ---
        ronda = page.evaluate("""() => {
            const w = HYDROGEN.world;
            let g = HYDROGEN.villagers.find(v => v.kind === 'guard');
            for (let i = 0; i < 300 && !w.manut.ronda.night; i++) HYDROGEN.tick(1, 0.1);
            const notte = w.manut.ronda.night;
            const p1 = { x: g.x, z: g.z, vis: g.visible !== false, xr: w.manut.ronda.x, zr: w.manut.ronda.z };
            for (let i = 0; i < 6; i++) HYDROGEN.tick(1, 0.1);
            const p2 = { x: g.x, z: g.z, vis: g.visible !== false };
            return { notte, p1, p2, mosso: Math.hypot(p2.x - p1.x, p2.z - p1.z) > 0.05,
                     coerente: Math.hypot(p1.x - p1.xr, p1.z - p1.zr) < 0.05 };
        }""")
        check(ronda["notte"], "la simulazione non e' arrivata alla notte per la ronda")
        check(ronda["p1"]["vis"] and ronda["p2"]["vis"], "la guardia non e' visibile di notte in ronda")
        check(ronda["mosso"], "la guardia di notte sta ferma invece di pattugliare")
        check(ronda["coerente"], "la posizione della ronda non coincide con la guardia")

        # ------------------------------------------------------------------
        # 2. Salvataggi: nuovo formato e compatibilita' con un v3 vecchio
        # ------------------------------------------------------------------
        saved = page.evaluate("(k) => localStorage.getItem(k)", SAVE_KEY)
        check(saved, "salvataggio automatico assente")
        data = json.loads(saved)
        check(data.get("v") == 3, "versione del salvataggio diversa da 3")
        ev = data.get("eco", {}).get("ev", {})
        for k in ["marigoProgram", "marigoStart", "marigoEval", "votoRecente", "elezioni", "carte", "carteN", "voci", "traiett", "manut", "oggetti", "scoperte", "creazioni"]:
            check(k in ev, f"campo {k} assente nel salvataggio")
        check(ev.get("manut", {}).get("voci", {}).get("guardia", {}).get("eff") is not None, "manutenzione non salvata")
        for k in ["grazie", "graziaUltima", "ultimaFesta", "festaProvvidenza", "lettura"]:
            check(k in data.get("eco", {}), f"campo {k} (desideri, provvista e lettura) assente nel salvataggio")
        check("granted" in data.get("eco", {}).get("prayStats", {}), "contatore grazie assente nelle statistiche delle preghiere")
        old = json.loads(saved)
        for k in ["marigoProgram", "marigoStart", "marigoEval", "votoRecente", "elezioni", "carte", "carteN", "voci", "traiett", "manut", "oggetti", "scoperte", "creazioni", "marigoId", "marigoYear"]:
            old["eco"]["ev"].pop(k, None)
        for k in ["grazie", "graziaUltima", "graziaPioggia", "graziaGuardia", "ultimaFesta", "festaProvvidenza", "lettura"]:
            old["eco"].pop(k, None)
        old["eco"].get("prayStats", {}).pop("granted", None)
        for h in old.get("hist", []):
            h.pop("indice", None)
            h.pop("carte", None)
        old_json = json.dumps(old)
        page.close()

        page2 = ctx.new_page()
        page2.add_init_script(STUB_GL)
        errs2 = []
        attach_errors(page2, errs2, "vecchio save: ")
        page2.goto(URL_NEW)
        wait_game(page2)
        page2.evaluate("(s) => { localStorage.setItem('hydrogen-terraferma-v3', s); localStorage.setItem('hydrogen-velocita', '0.5'); }", old_json)
        page2.goto(URL_SAVE)
        wait_game(page2)
        st2 = page2.evaluate("""() => { const w = HYDROGEN.world; return {
            carte: Array.isArray(w.carte), voci: Array.isArray(w.voci), elezioni: Array.isArray(w.elezioni),
            traiett: Array.isArray(w.traiett), marigo: w.marigoId, day: w.hist[w.hist.length - 1].d,
            hasIndice: typeof w.hist[w.hist.length - 1].indice === 'number',
            manut: !!(w.manut && w.manut.voci && w.manut.voci.guardia && typeof w.manut.voci.guardia.eff === 'number'),
            oggetti: !!w.oggetti && typeof w.oggetti === 'object',
            scoperte: Array.isArray(w.scoperte), creazioni: Array.isArray(w.creazioni),
            grazie: Array.isArray(w.grazie), graziaUltima: typeof w.graziaUltima === 'number',
            desideri: !!(w.desideri && Array.isArray(w.desideri.items)),
            ultimaFesta: typeof w.ultimaFesta === 'number', lettura: w.lettura === null || typeof w.lettura === 'object',
            granted: typeof w.prayStats.granted === 'number' }; }""")
        check(st2["carte"] and st2["voci"] and st2["elezioni"] and st2["traiett"], f"campi nuovi non inizializzati caricando un v3 vecchio: {st2}")
        check(st2["manut"] and st2["oggetti"] and st2["scoperte"] and st2["creazioni"], f"manutenzione o bottega non inizializzate col v3 vecchio: {st2}")
        check(st2["grazie"] and st2["graziaUltima"] and st2["desideri"] and st2["granted"] and st2["ultimaFesta"] and st2["lettura"],
              f"desideri, provvista o lettura non inizializzati col v3 vecchio: {st2}")
        check(st2["day"] >= 1, "giorno perso caricando il v3 vecchio")
        page2.evaluate("() => { HYDROGEN.setSpeed(20); }")
        advance(page2, 480)
        st2b = state(page2)
        check(st2b["day"] >= st2["day"] + 8, f"il v3 vecchio non avanza: giorno {st2b['day']}")
        check(st2b["elezioni"] >= 1 and st2b["voci"] > 0 and st2b["indice"] is not None, f"meccaniche non riprese dal v3 vecchio: {st2b}")
        check(st2b["manutPagati"] >= 1, f"manutenzione non pagata dopo il v3 vecchio: {st2b['manutPagati']}")
        page2.click("#btn-comune")
        page2.wait_for_timeout(300)
        ui2 = page2.evaluate("""() => ({
            tiles: [...document.querySelectorAll('#obs-comune .tile b')].map(e => e.textContent),
            storico: document.querySelectorAll('#cm-storico tr').length,
            canvas: document.querySelectorAll('#cm-indice canvas').length,
            manutRows: document.querySelectorAll('#cm-manut .mrow').length })""")
        check(all(t.strip() not in ("", "–", "—") for t in ui2["tiles"]) and ui2["storico"] >= 1 and ui2["canvas"] == 1, f"scheda Comune vuota dopo il v3 vecchio: {ui2}")
        check(ui2["manutRows"] == 4, f"sezione manutenzione assente dopo il v3 vecchio: {ui2}")
        page2.click("#obs-close")
        page2.click("#btn-obs")
        page2.wait_for_timeout(200)
        page2.click("#obs nav button[data-tab='borgo']")
        page2.wait_for_timeout(400)
        borgo = page2.evaluate("""() => ({
            obsOpen: document.getElementById('obs').classList.contains('visible'),
            indiceCanvas: document.querySelectorAll('#ob-indice canvas').length,
            testo: document.querySelector('#obs-borgo').innerText.includes('Indice di rinascita') })""")
        check(borgo["obsOpen"] and borgo["indiceCanvas"] == 1 and borgo["testo"], f"grafico indice assente nella scheda Borgo: {borgo}")
        page2.close()
        check(not errs2, "errori console/pagina col v3 vecchio: " + "; ".join(errs2[:5]))

        # ricarica del salvataggio nuovo
        page3 = ctx.new_page()
        page3.add_init_script(STUB_GL)
        errs3 = []
        attach_errors(page3, errs3, "save nuovo: ")
        page3.goto(URL_SAVE)
        wait_game(page3)
        st3 = page3.evaluate("""() => { const w = HYDROGEN.world; return {
            carte: w.carte.length, elez: w.elezioni.length, voci: w.voci.length,
            traiett: w.traiett.length, day: w.hist[w.hist.length - 1].d }; }""")
        check(st3["carte"] >= 1 and st3["elez"] >= 1 and st3["voci"] >= 1 and st3["day"] >= 2, f"salvataggio nuovo non ricaricato bene: {st3}")
        page3.close()
        check(not errs3, "errori console/pagina ricaricando il save nuovo: " + "; ".join(errs3[:5]))

        # ------------------------------------------------------------------
        # 3. Comune senza soldi: la manutenzione resta in arretrato e peggiora
        # ------------------------------------------------------------------
        ctx4 = browser.new_context(viewport={"width": 1280, "height": 720})
        page4 = ctx4.new_page()
        page4.add_init_script(STUB_GL)
        errs4 = []
        attach_errors(page4, errs4, "comune povero: ")
        page4.goto(URL_NEW)
        wait_game(page4)
        delta = page4.evaluate("""() => {
            const w = HYDROGEN.world;
            HYDROGEN.setSpeed(20);
            w.cassa = -50;
            for (const k of Object.keys(w.manut.voci)) { w.manut.voci[k].eff = 0.5; w.manut.voci[k].arretrato = 0; }
            HYDROGEN.need.acqua = 20; HYDROGEN.need.salute = 20;
            const d0 = w.hist[w.hist.length - 1].d;
            for (let i = 0; i < 600; i++) {
                const a0 = HYDROGEN.need.acqua, s0 = HYDROGEN.need.salute;
                HYDROGEN.tick(1, 0.1);
                if (w.hist[w.hist.length - 1].d !== d0) {
                    return { dAcqua: HYDROGEN.need.acqua - a0, dSalute: HYDROGEN.need.salute - s0 };
                }
            }
            return { dAcqua: 0, dSalute: 0 };
        }""")
        advance(page4, 144)   # ~3 giorni simulati
        pov = page4.evaluate("""() => { const w = HYDROGEN.world; return {
            saltati: w.manut.giorniSaltati, eff: w.manut.voci.guardia.eff, arretrato: w.manut.voci.guardia.arretrato,
            acqua: HYDROGEN.need.acqua, allarme: w.manut.voci.guardia.allarme,
            chron: w.chron.map(c => c.t).join(' | ') }; }""")
        check(pov["saltati"] >= 2, f"manutenzione non andata in arretrato senza cassa: {pov}")
        check(pov["eff"] < 0.8 and pov["arretrato"] > 0, f"efficienza non calata senza pagamento: {pov}")
        check(pov["allarme"], "nessun allarme per manutenzione trascurata")
        check("Manutenzione trascurata" in pov["chron"] and "manutenzione" in pov["chron"].lower(), "cronaca senza allarme di manutenzione")
        check(delta["dAcqua"] > 1 and delta["dSalute"] > 1, f"i bisogni non peggiorano con la manutenzione trascurata: {delta}")
        check(not errs4, "errori console/pagina col comune povero: " + "; ".join(errs4[:5]))
        page4.close()

        # ------------------------------------------------------------------
        # 4. Bottega: ricette nuove, scoperte a catena, mastro al banco in piazza
        # ------------------------------------------------------------------
        ctx5 = browser.new_context(viewport={"width": 1280, "height": 720})
        page5 = ctx5.new_page()
        page5.add_init_script(STUB_GL)
        errs5 = []
        attach_errors(page5, errs5, "bottega: ")
        page5.goto(URL_NEW)
        wait_game(page5)
        # porta il borgo al giorno 2 (bottegaDaily lavora dal giorno 2 in poi)
        page5.evaluate("() => { HYDROGEN.setSpeed(20); for (let i = 0; i < 48; i++) HYDROGEN.tick(1, 0.1); }")
        bot = page5.evaluate("""() => {
            const w = HYDROGEN.world, M = HYDROGEN.manut;
            const ids = M.ricette.map(r => r.id);
            const ha = (id) => w.scoperte.includes(id);
            // 1) senza mulino né cisterna le scoperte a catena non possono nascere
            w.legna = 300; w.cassa = 300; w.built = {}; w.oggetti = {}; w.scoperte = []; w.creazioni = []; w.bottega = null;
            for (let i = 0; i < 120; i++) { w.legna = 300; w.cassa = 300; M.bottegaDaily(); }
            const senzaOpere = { maglio: ha('maglio_idraulico'), fontana: ha('fontana_pubblica'), n: w.scoperte.length };
            // 2) con i requisiti (ruota dentata + mulino, acquedotto + cisterna) arrivano il maglio e la fontana
            const riempi = () => {
                w.built = { mulino: { day: 1 }, cisterna: { day: 1 } };
                w.scoperte = ['ruota_dentata', 'acquedotto_legno', 'lume_vetro', 'sapone'];
                w.oggetti = { carriola: 2, botte: 2, tegole: 2, secchio: 3, pala: 3, lanterna: 2, cesto: 4, aratro: 2, campanella: 2, vigna: 3 };
                w.creazioni = [];
                w.legna = 300; w.cassa = 300;
            };
            riempi();
            for (let i = 0; i < 120 && !(ha('maglio_idraulico') && ha('fontana_pubblica') && ha('vetro_finestre')); i++) {
                w.oggetti.cesto = 0;   // lascia sempre un lavoro in bottega
                w.legna = 300; w.cassa = 300;
                M.bottegaDaily();
            }
            const conOpere = { maglio: ha('maglio_idraulico'), fontana: ha('fontana_pubblica'), vetro: ha('vetro_finestre'),
                catena: w.chron.some(c => c.t.includes('partendo da') && c.t.includes('scoprì per prova')) };
            // 3) effetti: la fontana abbassa la spesa dell'acqua, i manufatti scontano la manutenzione
            const vAcqua = M.voci.find(v => v.id === 'acqua');
            w.scoperte = w.scoperte.filter(x => x !== 'fontana_pubblica');
            const costoAcqNo = M.costo(vAcqua);
            w.scoperte.push('fontana_pubblica');
            const costoAcqSi = M.costo(vAcqua);
            const oggPrima = w.oggetti;
            w.oggetti = {}; w.scoperte = [];
            const costoSenzaOgg = M.costo(vAcqua);
            w.oggetti = { secchio: 3, botte: 4 }; w.scoperte = ['acquedotto_legno'];
            const costoConOgg = M.costo(vAcqua);
            w.oggetti = oggPrima; w.scoperte = ['ruota_dentata', 'acquedotto_legno', 'sapone', 'lume_vetro', 'maglio_idraulico', 'fontana_pubblica', 'vetro_finestre'];
            // 4) il mastro del giorno lavora al banco della bottega in piazza
            let B = null;
            for (let i = 0; i < 40 && !B; i++) {
                w.legna = 300; w.cassa = 300; w.oggetti.cesto = 0;
                M.bottegaDaily();
                if (w.bottega && w.bottega.d === HYDROGEN.clock().day) B = w.bottega;
            }
            let seen = null;
            if (B) {
                for (let i = 0; i < 12; i++) {
                    HYDROGEN.tick(1, 0.1);
                    const c = HYDROGEN.clock();
                    if (c.day !== B.d) break;
                    if (c.hour >= 8.4 && c.hour <= 8.9) {
                        const v = HYDROGEN.villagers.find(x => x.id === B.chi);
                        if (v) { seen = { hour: c.hour, attivo: !!B.attivo, vis: v.visible !== false,
                            dx: Math.abs(v.x - B.x), dz: Math.abs(v.z - M.bottegaSpot.crafterZ) }; }
                        break;
                    }
                }
            }
            const creTxt = w.creazioni.map(c => c.testo).join(' | ');
            // 5) il programma del sindaco orienta la bottega (programma «cibo» -> aratro o attrezzi da vigna)
            w.marigoProgram = 'cibo'; w.marigoYear = 1532; w.bottegaProg = null;
            w.oggetti = {}; w.creazioni = []; w.chron = [];
            let primoId = null;
            for (let i = 0; i < 40 && !primoId; i++) {
                w.legna = 300; w.cassa = 300;
                M.bottegaDaily();
                if (w.creazioni.length) primoId = w.creazioni[w.creazioni.length - 1].id;
            }
            const progChron = w.chron.some(c => c.t.includes('Pane per il borgo') && c.t.includes('programma'));
            // 6) il sindaco propone la Carta della bottega nel Libro delle Carte
            const M2 = HYDROGEN.villagers.find(v => v.age >= 25 && v.age <= 65 && v.kind !== 'priest' && v.kind !== 'guard');
            w.carte = []; w.carteN = 0; w.marigoId = M2.id; w.marigoProgram = 'cibo'; w.marigoYear = 1532;
            const cB = HYDROGEN.carte.proponi('bottega', M2);
            const cartaB = cB ? { rule: cB.rule, titolo: cB.titolo, obbligo: cB.obbligo, stato: cB.stato, inLibro: w.carte.some(c => c.rule === 'bottega') } : null;
            return { ids, senzaOpere, conOpere, costoAcqNo, costoAcqSi, costoSenzaOgg, costoConOgg,
                B: B ? { id: B.id, chi: B.chi, d: B.d } : null, seen, creTxt, primoId, progChron, cartaB,
                ricetteUsate: Object.keys(oggPrima).filter(k => (oggPrima[k] || 0) > 0) };
        }""")
        check(bot["conOpere"]["maglio"] and bot["conOpere"]["fontana"] and bot["conOpere"]["vetro"],
              f"scoperte a catena non comparse con i requisiti: {bot['conOpere']}")
        check(not bot["senzaOpere"]["maglio"] and not bot["senzaOpere"]["fontana"],
              f"scoperte a catena comparse senza mulino/cisterna: {bot['senzaOpere']}")
        check(bot["conOpere"]["catena"], "la cronaca non racconta le scoperte a catena («partendo da»)")
        check(bot["costoAcqSi"] < bot["costoAcqNo"] * 0.9,
              f"la fontana pubblica non sconta l'acqua: {bot['costoAcqSi']} vs {bot['costoAcqNo']}")
        check(bot["costoConOgg"] < bot["costoSenzaOgg"] * 0.8,
              f"i manufatti non scontano la manutenzione: {bot['costoConOgg']} vs {bot['costoSenzaOgg']}")
        check(bot["B"] is not None and bot["seen"] is not None, f"il mastro non va al banco della bottega: {bot['B']} {bot['seen']}")
        check(bot["seen"]["vis"] and bot["seen"]["attivo"] and bot["seen"]["dx"] < 0.01 and bot["seen"]["dz"] < 0.01,
              f"il mastro non e' al banco o non lavora: {bot['seen']}")
        check("al banco della bottega" in bot["creTxt"], "le creazioni non raccontano il banco della bottega")
        check(len(bot["ids"]) >= 10 and any(x in bot["ricetteUsate"] for x in ["aratro", "vigna", "botte", "campanella", "tegole", "cesto"]),
              f"ricette nuove non usate dalla bottega: {bot['ricetteUsate']}")
        check(bot["primoId"] in ("aratro", "vigna") and bot["progChron"],
              f"il programma del sindaco non orienta la bottega: {bot['primoId']} {bot['progChron']}")
        cb = bot["cartaB"]
        check(cb and cb["rule"] == "bottega" and cb["titolo"] == "Carta della bottega" and "bottega" in cb["obbligo"]
              and cb["stato"] in ("attiva", "bocciata") and cb["inLibro"],
              f"Carta della bottega non proposta dal sindaco: {cb}")
        page5.close()
        check(not errs5, "errori console/pagina nella bottega: " + "; ".join(errs5[:5]))

        # ------------------------------------------------------------------
        # 5. Preghiere, desideri del borgo, provvista automatica, rovesci e Bibbia
        # ------------------------------------------------------------------
        ctx6 = browser.new_context(viewport={"width": 1280, "height": 720})
        page6 = ctx6.new_page()
        page6.add_init_script(STUB_GL)
        errs6 = []
        attach_errors(page6, errs6, "desideri: ")
        page6.goto(URL_NEW)
        wait_game(page6)
        page6.evaluate("() => { HYDROGEN.setSpeed(20); HYDROGEN.tick(1, 0.1); }")
        des = page6.evaluate("""() => {
            const w = HYDROGEN.world, need = HYDROGEN.need, D = HYDROGEN.desideri;
            const day = HYDROGEN.clock().day;
            const ad = HYDROGEN.villagers.filter(v => v.age >= 12);
            // 1) preghiere naturali di oggi e lettura del giorno in canonica
            w.prayers = []; w.ctrl = []; w.grazie = []; w.graziaUltima = -1; w.graziaPioggia = null; w.graziaGuardia = null;
            w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            need.acqua = 70; need.cibo = 80; need.salute = 75; need.riparo = 65; need.sicurezza = 60;
            for (const v of ad) v.faith = 0.9;
            D.daily();
            const nat = { items: w.desideri.items.map(i => ({ need: i.need, n: i.n, quota: i.quota, fede: i.fede })),
                total: w.desideri.total, sumQ: w.desideri.items.reduce((s, i) => s + i.quota, 0), fer: w.desideri.fervore,
                lettura: w.lettura ? JSON.parse(JSON.stringify(w.lettura)) : null };
            // 2) gli otto desideri: cinque bisogni più giustizia, festa, lavoro
            const bis = { giustizia: D.bisogno('giustizia'), festa: D.bisogno('festa'), lavoro: D.bisogno('lavoro') };
            const etichette = ['giustizia', 'festa', 'lavoro'].map(id => D.label(id));
            // 3) casi costruiti a mano: si parte sempre da preghiere di oggi pulite
            const mk = (spec) => {
                w.prayers = [];
                let i = 0;
                for (const [needId, n, faith] of spec) {
                    for (let k = 0; k < n; k++) {
                        const v = ad[i % ad.length]; i++;
                        v.faith = faith;
                        w.prayers.push({ who: v.id, need: needId, day, start: D.bisogno(needId) });
                    }
                }
                return D.aggiorna();
            };
            // 4) il borgo non fa la sua parte: niente provvista, anche se prega unito
            delete w.built.granaio; delete w.built.mulino; delete w.built.roggia; delete w.built.aratro;
            w.oggetti = w.oggetti || {}; w.oggetti.aratro = 0;
            w.graziaUltima = -1; need.cibo = 90;
            const senzaSforzo = mk([['cibo', 9, 0.85], ['acqua', 1, 0.85]]);
            const rSenza = D.provvidenza('cibo');
            const sfCiboNo = D.sforzo('cibo');
            w.built.granaio = { day: 1, by: 'Prova' };
            const sfCiboSi = D.sforzo('cibo');
            // 5) non unito / pochi fedeli / fervore tiepido
            const diviso = mk([['cibo', 6, 0.8], ['acqua', 6, 0.8], ['sicurezza', 6, 0.8]]);
            const rDiviso = D.provvidenza('cibo');
            const pochi = mk([['cibo', 4, 0.8], ['acqua', 1, 0.8]]);
            const rPochi = D.provvidenza('cibo');
            const tiepido = mk([['cibo', 6, 0.3], ['acqua', 1, 0.3]]);
            const rTiepido = D.provvidenza('cibo');
            // 6) cibo: provvista + rovescio (topi: salute +4)
            need.cibo = 90; need.salute = 20;
            w.graziaUltima = -1;
            const pronto = mk([['cibo', 9, 0.85]]);
            const salutePrima = need.salute;
            const rCibo = D.provvidenza('cibo');
            const dopoCibo = JSON.parse(JSON.stringify({ D: w.desideri, grazie: w.grazie, cibo: need.cibo, salute: need.salute, salutePrima, ultima: w.graziaUltima }));
            // 7) cooldown: una seconda provvista nello stesso giorno non arriva
            mk([['acqua', 9, 0.85]]);
            const rCooldown = D.provvidenza('acqua');
            // 8) provvista automatica: preghiere di oggi già tutte registrate per il cibo unito,
            //    D.daily() aggiorna i desideri e fa arrivare la provvista da sé (senza pulsanti)
            w.graziaUltima = -1; w.grazie = []; w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            need.cibo = 90; need.salute = 20; need.acqua = 70; need.riparo = 65; need.sicurezza = 60;
            w.manut.voci.acqua.eff = 1; w.manut.voci.fogne.eff = 1; w.manut.voci.guardia.eff = 1; w.manut.voci.strade.eff = 1;
            mk([['cibo', 9, 0.9], ['acqua', 1, 0.9]]);
            D.daily();
            const auto = { cibo: need.cibo, salute: need.salute, grazie: w.grazie.length, ultima: w.graziaUltima, day,
                rec: w.grazie.length ? JSON.parse(JSON.stringify(w.grazie[w.grazie.length - 1])) : null,
                chron: w.chron.slice(0, 2).map(c => c.t), lettura: w.lettura ? JSON.parse(JSON.stringify(w.lettura)) : null };
            // 8b) preghiera di due giorni fa per un desiderio nuovo: il controllo naturale usa desBisogno
            w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            w.prayers = [{ who: ad[0].id, need: 'festa', day: day - 2, start: 0 }];
            ad[0].faith = 0.9;
            D.daily();
            const natNuovi = { prayed: w.prayStats.prayed, answered: w.prayStats.answered };
            // 9) tutte e otto le provviste: effetto, rovescio registrato e «parte del borgo»
            const prova = (id, setup) => {
                w.graziaUltima = -1; w.grazie = [];
                w.cassa = 30; w.legna = 10;
                need.acqua = 90; need.cibo = 90; need.salute = 90; need.riparo = 90; need.sicurezza = 90;
                if (setup) setup();
                const prima = { cassa: w.cassa, legna: w.legna, need: JSON.parse(JSON.stringify(need)),
                    malocchio: ad.reduce((s, v) => s + ((v.sup && v.sup.malocchio) || 0), 0),
                    energia: ad.reduce((s, v) => s + (v.energy || 0), 0),
                    pregiudizio: ad.reduce((s, v) => s + (v.prejudice || 0), 0),
                    mediated: w.justice.mediated, rel: ad[0].id !== ad[1].id ? ((ad[0].rel && ad[0].rel[ad[1].id]) || 0) : 0 };
                const D0 = mk([[id, 10, 0.9]]);
                const r = D.provvidenza(id);
                const rec = w.grazie[w.grazie.length - 1] || null;
                const dopo = { cassa: w.cassa, legna: w.legna, need: JSON.parse(JSON.stringify(need)),
                    malocchio: ad.reduce((s, v) => s + ((v.sup && v.sup.malocchio) || 0), 0),
                    energia: ad.reduce((s, v) => s + (v.energy || 0), 0),
                    pregiudizio: ad.reduce((s, v) => s + (v.prejudice || 0), 0),
                    mediated: w.justice.mediated, rel: ad[0].id !== ad[1].id ? ((ad[0].rel && ad[0].rel[ad[1].id]) || 0) : 0,
                    pioggia: w.graziaPioggia, guardia: w.graziaGuardia,
                    festa: w.festaProvvidenza, ultimaFesta: w.ultimaFesta, brawlsRecenti: w.justice.brawlsRecenti };
                return { pronto: D0.pronto, ok: r.ok, why: r.why || '', rec: rec ? { need: rec.need, testo: rec.testo, contra: rec.contra } : null, prima, dopo };
            };
            const coppia = () => { const a = ad[0], b = ad[1]; a.rel = a.rel || {}; b.rel = b.rel || {}; a.rel[b.id] = -0.6; b.rel[a.id] = -0.6; return [a, b]; };
            const otto = {
                acqua: prova('acqua', () => { w.manut.voci.acqua.eff = 1; }),
                cibo: prova('cibo', () => { w.built.granaio = { day: 1, by: 'Prova' }; }),
                salute: prova('salute', () => { w.manut.voci.fogne.eff = 1; }),
                sicurezza: prova('sicurezza', () => { w.manut.voci.guardia.eff = 1; }),
                riparo: prova('riparo', () => { w.manut.voci.strade.eff = 1; }),
                giustizia: prova('giustizia', () => { w.justice.mediated = Math.max(1, w.justice.mediated || 0); w.justice.brawlsRecenti = 2; coppia(); }),
                festa: prova('festa', () => { w.cassa = 30; w.legna = 10; }),
                lavoro: prova('lavoro', () => { w.legna = 10; }),
            };
            // 10) ripristino: un desiderio pronto per il controllo dell'interfaccia
            w.graziaUltima = -1; w.grazie = []; w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            w.cassa = 30; w.legna = 10; w.manut.voci.acqua.eff = 1; w.built.granaio = { day: 1, by: 'Prova' };
            need.cibo = 90; need.salute = 20; need.acqua = 70; need.riparo = 65; need.sicurezza = 60;
            mk([['cibo', 9, 0.85], ['riparo', 1, 0.85]]);
            const Dfin = D.aggiorna();
            return { nat, bis, etichette, senzaSforzo: { pronto: senzaSforzo.pronto, r: rSenza, ok: sfCiboNo.ok, why: sfCiboNo.why }, sfCiboSi: sfCiboSi.ok,
                diviso: { pronto: diviso.pronto, items: diviso.items.length, top: diviso.top },
                rDiviso, pochi: { pronto: pochi.pronto, r: rPochi }, tiepido: { pronto: tiepido.pronto, r: rTiepido },
                pronto: { pronto: pronto.pronto, quota: pronto.items[0].quota, n: pronto.items[0].n, fede: pronto.items[0].fede, r: rCibo },
                dopoCibo, rCooldown, auto, natNuovi, otto, day,
                fin: { pronto: Dfin.pronto, top: Dfin.top, totale: w.grazie.length },
                chron: w.chron.slice(0, 6).map(c => c.t) };
        }""")
        check(des["nat"]["total"] >= 8, f"pochi fedeli pregano nel giorno di prova: {des['nat']}")
        check(len(des["nat"]["items"]) >= 2, f"le preghiere non si distribuiscono tra i desideri: {des['nat']}")
        check(90 <= des["nat"]["sumQ"] <= 110, f"le percentuali dei desideri non tornano a 100: {des['nat']}")
        check(des["nat"]["lettura"] and des["nat"]["lettura"]["day"] == des["day"] and des["nat"]["lettura"]["titolo"],
              f"la lettura del giorno non viene scelta: {des['nat'].get('lettura')}")
        check(all(isinstance(v, (int, float)) and 0 <= v <= 100 for v in des["bis"].values())
              and all(lbl and lbl != _id for _id, lbl in zip(["giustizia", "festa", "lavoro"], des["etichette"])),
              f"nuovi desideri (giustizia, festa, lavoro) senza bisogno o etichetta: {des['bis']} {des['etichette']}")
        check(des["senzaSforzo"]["pronto"] is None and not des["senzaSforzo"]["r"]["ok"] and not des["senzaSforzo"]["ok"]
              and "parte" in des["senzaSforzo"]["r"].get("why", "") and des["sfCiboSi"],
              f"provvista concessa senza lo sforzo del borgo: {des['senzaSforzo']} {des['sfCiboSi']}")
        check(des["diviso"]["pronto"] is None and not des["rDiviso"]["ok"] and "50%" in des["rDiviso"].get("why", ""),
              f"provvista concessa senza desiderio unito del borgo: {des['diviso']} {des['rDiviso']}")
        check(not des["pochi"]["r"]["ok"] and "fedeli" in des["pochi"]["r"].get("why", "").lower(),
              f"provvista concessa con troppo pochi fedeli: {des['pochi']}")
        check(not des["tiepido"]["r"]["ok"] and "fervore" in des["tiepido"]["r"].get("why", "").lower(),
              f"provvista concessa con fervore tiepido: {des['tiepido']}")
        check(des["pronto"]["pronto"] == "cibo" and des["pronto"]["quota"] >= 50 and des["pronto"]["n"] >= 5 and des["pronto"]["fede"] >= 45,
              f"desiderio del borgo pronto non riconosciuto: {des['pronto']}")
        check(des["pronto"]["r"]["ok"], f"provvista non arrivata al desiderio pronto: {des['pronto']['r']}")
        check(des["dopoCibo"]["cibo"] <= 55, f"la provvista del cibo non ha sfamato il borgo: {des['dopoCibo']['cibo']}")
        check(des["dopoCibo"]["salute"] == des["dopoCibo"]["salutePrima"] + 4,
              f"contraindicazione del cibo assente (topi: salute +4): {des['dopoCibo']}")
        check(len(des["dopoCibo"]["grazie"]) == 1 and des["dopoCibo"]["grazie"][0]["need"] == "cibo"
              and des["dopoCibo"]["grazie"][0].get("contra") and des["dopoCibo"]["ultima"] == des["day"],
              f"provvista o rovescio non registrati: {des['dopoCibo']}")
        check(not des["rCooldown"]["ok"] and "già" in des["rCooldown"].get("why", ""),
              f"seconda provvista nello stesso giorno: {des['rCooldown']}")
        check(des["auto"]["grazie"] == 1 and des["auto"]["cibo"] <= 55 and des["auto"]["ultima"] == des["day"]
              and des["auto"]["rec"] and des["auto"]["rec"]["need"] == "cibo" and des["auto"]["rec"].get("contra")
              and des["auto"]["salute"] == 24,
              f"la provvista non arriva da sé pregando unito e facendo la propria parte: {des['auto']}")
        check(any("faceva la sua parte" in t for t in des["auto"]["chron"]) and any("tetti" in t or "topi" in t or "sole" in t for t in des["auto"]["chron"]),
              f"cronaca della provvista o del rovescio mancante: {des['auto']['chron']}")
        check(not any("concessa" in t.lower() or "grazia" in t.lower() for t in des["auto"]["chron"]),
              f"la provvista è ancora raccontata come grazia concessa: {des['auto']['chron']}")
        check(des["auto"]["lettura"] and des["auto"]["lettura"]["day"] == des["auto"]["day"], f"lettura del giorno assente: {des['auto']['lettura']}")
        check(des["natNuovi"]["prayed"] == 1 and des["natNuovi"]["answered"] == 0,
              f"il controllo naturale delle preghiere non regge i desideri nuovi: {des['natNuovi']}")
        O = des["otto"]
        for k, v in O.items():
            check(v["ok"] and v["pronto"] == k and v["rec"] and v["rec"]["need"] == k and v["rec"].get("contra") and v["rec"].get("testo"),
                  f"provvista {k} non riuscita o senza rovescio: {v}")
        check(O["acqua"]["dopo"]["need"]["acqua"] <= 58 and O["acqua"]["dopo"]["pioggia"] == des["day"] + 1
              and O["acqua"]["dopo"]["need"]["riparo"] > O["acqua"]["prima"]["need"]["riparo"] and O["acqua"]["dopo"]["legna"] == O["acqua"]["prima"]["legna"] - 2,
              f"acqua: pioggia o rovescio (riparo +6, legna -2) non tornano: {O['acqua']}")
        check(O["cibo"]["dopo"]["need"]["cibo"] <= 55 and O["cibo"]["dopo"]["need"]["salute"] == O["cibo"]["prima"]["need"]["salute"] + 4,
              f"cibo: effetto o topi non tornano: {O['cibo']}")
        check(O["salute"]["dopo"]["need"]["salute"] <= 55 and O["salute"]["dopo"]["malocchio"] > O["salute"]["prima"]["malocchio"]
              and O["salute"]["dopo"]["energia"] < O["salute"]["prima"]["energia"],
              f"salute: effetto o malocchio/stanchezza non tornano: {O['salute']}")
        check(O["sicurezza"]["dopo"]["need"]["sicurezza"] <= 58 and O["sicurezza"]["dopo"]["guardia"] == des["day"] + 1
              and O["sicurezza"]["dopo"]["pregiudizio"] > O["sicurezza"]["prima"]["pregiudizio"],
              f"sicurezza: veglia o pregiudizio non tornano: {O['sicurezza']}")
        check(O["riparo"]["dopo"]["need"]["riparo"] <= 58 and O["riparo"]["dopo"]["legna"] == O["riparo"]["prima"]["legna"] - 3
              and O["riparo"]["dopo"]["need"]["sicurezza"] > O["riparo"]["prima"]["need"]["sicurezza"],
              f"riparo: effetto o rovescio (legna -3, sicurezza +3) non tornano: {O['riparo']}")
        check(O["giustizia"]["dopo"]["mediated"] > O["giustizia"]["prima"]["mediated"] and O["giustizia"]["dopo"]["brawlsRecenti"] == 0
              and O["giustizia"]["dopo"]["rel"] > O["giustizia"]["prima"]["rel"],
              f"giustizia: paci o rancore non tornano: {O['giustizia']}")
        check(O["festa"]["dopo"]["festa"] == des["day"] and O["festa"]["dopo"]["ultimaFesta"] == des["day"]
              and O["festa"]["dopo"]["cassa"] == O["festa"]["prima"]["cassa"] - 2
              and O["festa"]["dopo"]["need"]["cibo"] == O["festa"]["prima"]["need"]["cibo"] + 8,
              f"festa: effetto o rovescio (cibo +8, cassa -2) non tornano: {O['festa']}")
        check(O["lavoro"]["dopo"]["cassa"] == O["lavoro"]["prima"]["cassa"] + 6 and O["lavoro"]["dopo"]["legna"] == O["lavoro"]["prima"]["legna"] + 4
              and O["lavoro"]["dopo"]["energia"] < O["lavoro"]["prima"]["energia"],
              f"lavoro: cassa/legna o stanchezza non tornano: {O['lavoro']}")
        check(des["fin"]["pronto"] == "cibo" and des["fin"]["totale"] == 0, f"ripristino per l'interfaccia fallito: {des['fin']}")
        check(not errs6, "errori console/pagina nella logica dei desideri: " + "; ".join(errs6[:5]))

        page6.click("#btn-desideri")
        page6.wait_for_timeout(400)
        dui = page6.evaluate("""() => {
            const sec = document.getElementById('obs-desideri');
            return {
                on: sec.classList.contains('on'),
                tiles: [...sec.querySelectorAll('.tile b')].map(e => e.textContent),
                des: sec.querySelectorAll('.des').length,
                pronto: sec.querySelectorAll('.des.ready').length,
                btnGrazia: sec.querySelectorAll('.btn-grazia').length,
                contras: sec.querySelectorAll('.des .contra').length,
                sforzi: [...sec.querySelectorAll('.des .sforzo')].map(e => e.textContent),
                lettura: (sec.querySelector('#ds-lettura') || {}).innerText || '',
                grazie: sec.querySelectorAll('#ds-grazie .voce').length,
                txt: sec.innerText,
                over: [...sec.querySelectorAll('*')].filter(el => el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0).length,
            };
        }""")
        check(dui["on"], "la scheda Desideri non si e' aperta col pulsante in alto")
        check(len(dui["tiles"]) == 6 and all(t.strip() not in ("", "–", "—") for t in dui["tiles"]), f"tile dei Desideri vuote: {dui['tiles']}")
        check(dui["pronto"] == 1 and dui["btnGrazia"] == 0 and dui["des"] >= 2,
              f"la scheda Desideri ha ancora il pulsante «Concedi grazia» o non segna il desiderio pronto: {dui}")
        check(dui["contras"] == dui["des"] and len(dui["sforzi"]) == dui["des"] and all(s.strip() for s in dui["sforzi"]),
              f"controindicazioni o «parte del borgo» mancanti nelle schede: {dui['contras']} {len(dui['sforzi'])} {dui['sforzi']}")
        check("Lettura del giorno" in dui["lettura"] and "Bibbia" in dui["lettura"], f"lettura del giorno assente dalla scheda Desideri: {dui['lettura']}")
        check("provvista" in dui["txt"].lower() and "Concedi grazia" not in dui["txt"] and "può concedere" not in dui["txt"],
              "testi della scheda Desideri ancora legati alla grazia concessa dal giocatore")
        check(dui["over"] == 0, f"scheda Desideri con elementi che sbordano: {dui['over']}")
        # la provvista non ha pulsanti: arriva dalla simulazione, e la cronaca la racconta con il rovescio
        page6.evaluate("() => { HYDROGEN.desideri.provvidenza('cibo'); }")
        page6.wait_for_timeout(1300)
        dui2 = page6.evaluate("""() => {
            const w = HYDROGEN.world, sec = document.getElementById('obs-desideri');
            const g = (w.grazie || []).slice(-1)[0] || {};
            return { grazie: w.grazie.length, granted: w.prayStats.granted, rec: { need: g.need, contra: g.contra || '', testo: g.testo || '' },
                storia: sec.querySelectorAll('#ds-grazie .voce').length, pronto: sec.querySelectorAll('.des.ready').length,
                cibo: HYDROGEN.need.cibo, txt: sec.innerText,
                chron: w.chron.filter(c => /faceva la sua parte/.test(c.t)).slice(0, 4).map(c => c.t) };
        }""")
        check(dui2["grazie"] == 1 and dui2["cibo"] <= 55 and dui2["rec"]["need"] == "cibo" and dui2["rec"]["contra"],
              f"la provvista non ha esaudito il desiderio o non ha il rovescio: {dui2}")
        check(dui2["storia"] >= 1 and dui2["pronto"] == 1 and "Rovescio" in dui2["txt"],
              f"storico delle provviste o rovescio mancanti: {dui2}")
        check(any("faceva la sua parte" in t for t in dui2["chron"]), "cronaca senza la provvista del borgo")
        # la Bibbia in volgare: dalla scheda Desideri e dal pulsante in alto
        page6.click("#ds-lettura button[data-bb]")
        page6.wait_for_timeout(250)
        bb = page6.evaluate("""() => {
            const el = document.getElementById('bibbia');
            return { vis: el.classList.contains('visible'),
                tabs: [...el.querySelectorAll('#bb-tabs button')].map(b => b.textContent),
                toc: el.querySelectorAll('#bb-toc button').length,
                testo: document.getElementById('bb-text').innerText,
                titolo: (el.querySelector('#bb-text h4') || {}).textContent || '',
                over: [...el.querySelectorAll('*')].filter(x => x.scrollWidth > x.clientWidth + 2 && x.clientWidth > 0).length };
        }""")
        check(bb["vis"] and len(bb["tabs"]) >= 4 and bb["toc"] >= 1 and len(bb["testo"]) > 80 and "Tema:" in bb["testo"],
              f"la Bibbia in volgare non si apre o è vuota: {bb}")
        check(bb["titolo"] == des["auto"]["lettura"]["titolo"] or "è la lettura di oggi" in bb["testo"],
              f"la Bibbia non apre la lettura del giorno: {bb['titolo']} vs {des['auto']['lettura']['titolo']}")
        page6.click("#bb-tabs button[data-bbl='salmi']")
        page6.wait_for_timeout(150)
        bb2 = page6.evaluate("""() => ({
            on: [...document.querySelectorAll('#bb-tabs button.on')].map(b => b.dataset.bbl),
            toc: document.querySelectorAll('#bb-toc button').length,
            testo: document.getElementById('bb-text').innerText })""")
        check(bb2["on"] == ["salmi"] and bb2["toc"] >= 4 and "Salmo" in bb2["testo"],
              f"il tab dei Salmi non mostra i salmi in volgare: {bb2}")
        page6.click("#bb-close")
        page6.click("#obs-close")
        page6.wait_for_timeout(150)
        page6.click("#btn-bibbia")
        page6.wait_for_timeout(200)
        bb3 = page6.evaluate("""() => ({ vis: document.getElementById('bibbia').classList.contains('visible'),
            tabs: document.querySelectorAll('#bb-tabs button').length })""")
        check(bb3["vis"] and bb3["tabs"] >= 4, f"il pulsante «Bibbia» in alto non apre il libro: {bb3}")
        page6.click("#bb-close")
        bib = page6.evaluate("""() => {
            const B = HYDROGEN.bibbia, voci = B.voci;
            const temi = new Set(voci.map(v => v.tema));
            const ids = new Set(voci.map(v => v.id));
            const infos = HYDROGEN.places.map(p => { try { return p.info ? String(p.info()) : ''; } catch (e) { return ''; } });
            const chiesa = infos.find(t => t.includes('Vi officia')) || '';
            return { n: voci.length, temi: [...temi], idsOk: ids.size === voci.length,
                testiOk: voci.every(v => v.testo && v.testo.length > 50 && v.titolo && v.fonte),
                libri: B.libri.map(l => l.id), oggi: B.today(),
                prima: B.primaFrase ? B.primaFrase(voci[0].testo) : '',
                chiesa: chiesa, altreGrazie: infos.filter(t => /può concedere una grazia|Concedi grazia/i.test(t)).length };
        }""")
        check(bib["n"] >= 20 and bib["idsOk"] and bib["testiOk"] and len(bib["temi"]) == 8 and len(bib["libri"]) == 4,
              f"Bibbia in volgare incompleta (servono almeno 20 passi, 4 libri, gli 8 temi): {bib['n']} {bib['temi']} {bib['libri']}")
        check(isinstance(bib["oggi"], dict) and bib["oggi"].get("titolo") and bib["oggi"].get("tema"),
              f"lettura del giorno non esposta da HYDROGEN.bibbia: {bib['oggi']}")
        check("Lettura del giorno" in bib["chiesa"] and "Apri la Bibbia" in bib["chiesa"] and "provvista" in bib["chiesa"]
              and "può concedere una grazia" not in bib["chiesa"] and "Concedi grazia" not in bib["chiesa"],
              f"la scheda della chiesa non cita la lettura o parla ancora di grazie concesse: {bib['chiesa'][:300]}")
        check(bib["altreGrazie"] == 0, "altre schede del borgo parlano ancora di grazia concessa dal giocatore")
        # il salvataggio automatico (ogni ~8 s di gioco) conserva provviste, rovesci, festa e lettura
        page6.evaluate("() => { for (let i = 0; i < 90; i++) HYDROGEN.tick(1, 0.1); }")
        saved6 = page6.evaluate("(k) => localStorage.getItem(k)", SAVE_KEY)
        check(saved6, "salvataggio automatico assente dopo la provvista")
        eco6 = json.loads(saved6)["eco"]
        check(isinstance(eco6.get("grazie"), list) and len(eco6["grazie"]) >= 1 and eco6["grazie"][0].get("contra")
              and isinstance(eco6.get("graziaUltima"), int) and eco6["graziaUltima"] >= des["day"],
              f"provviste o rovesci non salvati: {eco6.get('grazie')} ultima={eco6.get('graziaUltima')}")
        check(all(g.get("need") and g.get("contra") for g in eco6["grazie"]), "provviste salvate senza rovescio")
        check(isinstance(eco6.get("ultimaFesta"), (int, float)) and "festaProvvidenza" in eco6 and eco6.get("lettura"),
              f"festa o lettura del giorno non salvate: {eco6.get('ultimaFesta')} {eco6.get('festaProvvidenza')} {eco6.get('lettura')}")
        check(not errs6, "errori console/pagina nella scheda Desideri o nella Bibbia: " + "; ".join(errs6[:5]))
        page6.close()
        # ricarica: provviste, rovesci e lettura restano nel salvataggio
        page7 = ctx6.new_page()
        page7.add_init_script(STUB_GL)
        errs7 = []
        attach_errors(page7, errs7, "ricarica desideri: ")
        page7.goto(URL_SAVE)
        wait_game(page7)
        st7 = page7.evaluate("""() => { const w = HYDROGEN.world; return {
            grazie: (w.grazie || []).length, ultima: w.graziaUltima, desideri: !!(w.desideri && Array.isArray(w.desideri.items)),
            lettura: w.lettura && w.lettura.titolo ? w.lettura.titolo : null,
            giorno: HYDROGEN.clock().day }; }""")
        check(st7["grazie"] >= len(eco6["grazie"]) and st7["grazie"] >= 1 and st7["desideri"] and st7["giorno"] >= 2 and st7["lettura"],
              f"provviste o lettura perse ricaricando il salvataggio: {st7}")
        page7.close()
        check(not errs7, "errori console/pagina ricaricando le provviste: " + "; ".join(errs7[:5]))

        # ------------------------------------------------------------------
        # 6. Argine della roggia: continuo, angolo chiuso, varco per la strada
        # ------------------------------------------------------------------
        page8 = ctx.new_page()
        page8.add_init_script(STUB_GL)
        errs8 = []
        attach_errors(page8, errs8, "argini: ")
        page8.goto(URL_NEW)
        wait_game(page8)
        boxes = page8.evaluate("() => HYDROGEN.argini.boxes()")
        page8.close()
        check(not errs8, "errori console/pagina con l'argine della roggia: " + "; ".join(errs8[:5]))
        check(len(boxes) >= 50, f"argine della roggia assente o troppo corto: {len(boxes)} blocchi")

        def _unisci(intervals):
            out = []
            for a, b in sorted(intervals):
                if out and a <= out[-1][1] + 1e-6:
                    out[-1][1] = max(out[-1][1], b)
                else:
                    out.append([a, b])
            return out

        strada_min, strada_max = -1.7, -0.5   # strada da Porta Padova al mare (addBox x -1.1, larghezza 1.2)
        for b in boxes:
            x0, x1 = b["x"] - b["w"] / 2, b["x"] + b["w"] / 2
            check(not (x0 < strada_max - 1e-6 and x1 > strada_min + 1e-6),
                  f"l'argine attraversa la strada: blocco x {x0:.2f}..{x1:.2f} a z={b['z']}")
        oriz = [b for b in boxes if abs(b["z"] - 25.5) < 0.01]
        vert = [b for b in boxes if abs(b["x"] - 15.95) < 0.01]
        check(len(oriz) > 0 and len(vert) > 0, "mancano i tratti dell'argine a sud o a est")
        sud = _unisci((b["x"] - b["w"] / 2, b["x"] + b["w"] / 2) for b in oriz)
        est = _unisci((b["z"] - b["d"] / 2, b["z"] + b["d"] / 2) for b in vert)
        check(len(sud) == 2, f"l'argine a sud deve fermarsi ai due lati della strada: {sud}")
        check(sud[0][0] <= -13.08 and -1.76 <= sud[0][1] <= strada_min,
              f"troncone ovest dell'argine sbagliato: {sud[0]}")
        check(strada_max <= sud[1][0] <= -0.44 and sud[1][1] >= 16.08,
              f"troncone est dell'argine sbagliato: {sud[1]}")
        check(len(est) == 1 and est[0][0] <= -18.68 and est[0][1] >= 25.34,
              f"l'argine a est ha buchi o non arriva all'angolo: {est}")
        z_oriz = _unisci((b["z"] - b["d"] / 2, b["z"] + b["d"] / 2) for b in oriz)
        check(len(z_oriz) == 1 and z_oriz[0][0] <= 25.36 and z_oriz[0][1] >= 25.64,
              f"angolo sud-est non chiuso (spessore tratto sud): {z_oriz}")
        check(est[0][1] >= 25.34 and sud[1][1] >= 16.08,
              f"angolo sud-est non chiuso: est fino a z={est[0][1]:.2f}, sud fino a x={sud[1][1]:.2f}")

        browser.close()
    print(f"OK: test di fumo superati in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    try:
        run()
    except AssertionError as ex:
        print("FALLITO:", ex, file=sys.stderr)
        sys.exit(1)
