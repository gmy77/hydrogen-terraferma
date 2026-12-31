#!/usr/bin/env python3
"""Test di fumo di HYDROGEN · Terraferma 1532.

Apre index.html in Chromium headless (Playwright), fa girare la simulazione per
oltre 60 giorni simulati e controlla le meccaniche del comune:
elezioni del sindaco con bilancio, Libro delle Carte, Voci del borgo,
indice di rinascita, scheda Osservatorio «Comune», manutenzione e ordine
pubblico (ronda giorno/notte, furti sventati), bottega con creazioni,
scoperte inattese a catena e mastro visibile al banco in piazza,
desideri del borgo (preghiere in percentuale, grazia concessa e pagina dedicata),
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
        for k in ["grazie", "graziaUltima"]:
            check(k in data.get("eco", {}), f"campo {k} (desideri e grazie) assente nel salvataggio")
        check("granted" in data.get("eco", {}).get("prayStats", {}), "contatore grazie assente nelle statistiche delle preghiere")
        old = json.loads(saved)
        for k in ["marigoProgram", "marigoStart", "marigoEval", "votoRecente", "elezioni", "carte", "carteN", "voci", "traiett", "manut", "oggetti", "scoperte", "creazioni", "marigoId", "marigoYear"]:
            old["eco"]["ev"].pop(k, None)
        for k in ["grazie", "graziaUltima", "graziaPioggia", "graziaGuardia"]:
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
            granted: typeof w.prayStats.granted === 'number' }; }""")
        check(st2["carte"] and st2["voci"] and st2["elezioni"] and st2["traiett"], f"campi nuovi non inizializzati caricando un v3 vecchio: {st2}")
        check(st2["manut"] and st2["oggetti"] and st2["scoperte"] and st2["creazioni"], f"manutenzione o bottega non inizializzate col v3 vecchio: {st2}")
        check(st2["grazie"] and st2["graziaUltima"] and st2["desideri"] and st2["granted"], f"desideri o grazie non inizializzati col v3 vecchio: {st2}")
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
        # 5. Preghiere, desideri del borgo e grazie concesse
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
            // 1) preghiere naturali di oggi: ogni fedele prega per cio' che sente, non tutti per lo stesso bisogno
            w.prayers = []; w.ctrl = []; w.grazie = []; w.graziaUltima = -1; w.graziaPioggia = null; w.graziaGuardia = null;
            w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            need.acqua = 70; need.cibo = 80; need.salute = 75; need.riparo = 65; need.sicurezza = 60;
            for (const v of ad) v.faith = 0.9;
            D.daily();
            const nat = { items: w.desideri.items.map(i => ({ need: i.need, n: i.n, quota: i.quota, fede: i.fede })),
                total: w.desideri.total, sumQ: w.desideri.items.reduce((s, i) => s + i.quota, 0), fer: w.desideri.fervore };
            // 2) casi costruiti a mano: si parte sempre da preghiere di oggi pulite
            const mk = (spec) => {
                w.prayers = [];
                let i = 0;
                for (const [needId, n, faith] of spec) {
                    for (let k = 0; k < n; k++) {
                        const v = ad[i % ad.length]; i++;
                        v.faith = faith;
                        w.prayers.push({ who: v.id, need: needId, day, start: need[needId] });
                    }
                }
                return D.aggiorna();
            };
            const diviso = mk([['cibo', 6, 0.8], ['acqua', 6, 0.8], ['sicurezza', 6, 0.8]]);
            const rDiviso = D.concedi('cibo');
            const pochi = mk([['cibo', 4, 0.8], ['acqua', 1, 0.8]]);
            const rPochi = D.concedi('cibo');
            const tiepido = mk([['cibo', 6, 0.3], ['acqua', 1, 0.3]]);
            const rTiepido = D.concedi('cibo');
            // 3) desiderio del borgo pronto: 8 fedeli su 10 per il cibo, fede alta
            need.cibo = 90; need.acqua = 85; need.salute = 85; need.riparo = 85; need.sicurezza = 85;
            const pronto = mk([['cibo', 8, 0.8], ['acqua', 2, 0.8]]);
            const rCibo = D.concedi('cibo');
            const dopoCibo = JSON.parse(JSON.stringify({ D: w.desideri, grazie: w.grazie, cibo: need.cibo, ultima: w.graziaUltima }));
            // 4) cooldown: una seconda grazia nello stesso giorno non si concede
            mk([['acqua', 9, 0.8]]);
            const rCooldown = D.concedi('acqua');
            // 5) acqua: pioggia in grazia per due giorni e bisogno in calo
            w.graziaUltima = -1; need.acqua = 90;
            mk([['acqua', 9, 0.8]]);
            const rAcqua = D.concedi('acqua');
            HYDROGEN.tick(1, 0.1);
            const dopoAcqua = { acqua: need.acqua, pioggia: w.graziaPioggia, weather: HYDROGEN.clock().weather };
            // 6) sicurezza: guardia senza fallo per due notti
            w.graziaUltima = -1; need.sicurezza = 90;
            mk([['sicurezza', 9, 0.8]]);
            const rSic = D.concedi('sicurezza');
            const dopoSic = { sicurezza: need.sicurezza, guardia: w.graziaGuardia };
            // 7) salute con la peste: i malati guariscono e la peste finisce alla giornata
            w.graziaUltima = -1;
            HYDROGEN.ev.startPlague('Prova:');
            const malatiPrima = HYDROGEN.villagers.filter(v => v.sick).length;
            need.salute = 90;
            mk([['salute', 9, 0.8]]);
            const rSalute = D.concedi('salute');
            const malatiDopo = HYDROGEN.villagers.filter(v => v.sick).length;
            const pesteGrazia = !!(w.plague && w.plague.grazia);
            // 8) le preghiere esaudite per grazia restano fuori dalle statistiche naturali
            w.prayStats = { prayed: 0, answered: 0, ctrl: 0, ctrlOk: 0, granted: 0 };
            let graceOra = 0;
            for (const p of w.prayers) if (p.grace) { p.day = day - 2; graceOra++; }
            D.daily();
            const stats = JSON.parse(JSON.stringify(w.prayStats));
            // 9) ripristino: un desiderio pronto per il controllo dell'interfaccia
            w.graziaUltima = -1; w.grazie = []; w.prayStats.granted = 0;
            need.cibo = 90;
            mk([['cibo', 9, 0.85], ['riparo', 1, 0.85]]);
            D.aggiorna();
            return { nat, diviso: { pronto: diviso.pronto, items: diviso.items.length, top: diviso.top },
                rDiviso, pochi: { pronto: pochi.pronto, r: rPochi }, tiepido: { pronto: tiepido.pronto, r: rTiepido },
                pronto: { pronto: pronto.pronto, quota: pronto.items[0].quota, n: pronto.items[0].n, fede: pronto.items[0].fede, r: rCibo },
                dopoCibo, rCooldown, rAcqua, dopoAcqua, rSic, dopoSic,
                salute: { ok: rSalute.ok, malatiPrima, malatiDopo, pesteGrazia, plagueNull: w.plague === null },
                stats, graceOra, day, thanks: w.grazie.length,
                chron: w.chron.slice(0, 6).map(c => c.t) };
        }""")
        check(des["nat"]["total"] >= 8, f"pochi fedeli pregano nel giorno di prova: {des['nat']}")
        check(len(des["nat"]["items"]) >= 2, f"le preghiere non si distribuiscono tra i desideri: {des['nat']}")
        check(90 <= des["nat"]["sumQ"] <= 110, f"le percentuali dei desideri non tornano a 100: {des['nat']}")
        check(des["diviso"]["pronto"] is None and not des["rDiviso"]["ok"] and "50%" in des["rDiviso"].get("why", ""),
              f"grazia concessa senza desiderio unito del borgo: {des['diviso']} {des['rDiviso']}")
        check(not des["pochi"]["r"]["ok"] and "fedeli" in des["pochi"]["r"].get("why", "").lower(),
              f"grazia concessa con troppo pochi fedeli: {des['pochi']}")
        check(not des["tiepido"]["r"]["ok"] and "fervore" in des["tiepido"]["r"].get("why", "").lower(),
              f"grazia concessa con fervore tiepido: {des['tiepido']}")
        check(des["pronto"]["pronto"] == "cibo" and des["pronto"]["quota"] >= 50 and des["pronto"]["n"] >= 5 and des["pronto"]["fede"] >= 45,
              f"desiderio del borgo pronto non riconosciuto: {des['pronto']}")
        check(des["pronto"]["r"]["ok"], f"grazia non concessa al desiderio pronto: {des['pronto']['r']}")
        check(des["dopoCibo"]["cibo"] <= 55, f"la grazia del cibo non ha sfamato il borgo: {des['dopoCibo']['cibo']}")
        check(len(des["dopoCibo"]["grazie"]) == 1 and des["dopoCibo"]["grazie"][0]["need"] == "cibo"
              and des["dopoCibo"]["ultima"] == des["day"], f"grazia non registrata: {des['dopoCibo']}")
        check(not des["rCooldown"]["ok"] and "già" in des["rCooldown"].get("why", ""),
              f"seconda grazia concessa nello stesso giorno: {des['rCooldown']}")
        check(des["rAcqua"]["ok"] and des["dopoAcqua"]["acqua"] <= 58 and des["dopoAcqua"]["pioggia"] == des["day"] + 1
              and des["dopoAcqua"]["weather"] == 2, f"grazia dell'acqua senza pioggia o calo: {des['rAcqua']} {des['dopoAcqua']}")
        check(des["rSic"]["ok"] and des["dopoSic"]["sicurezza"] <= 58 and des["dopoSic"]["guardia"] == des["day"] + 1,
              f"grazia della sicurezza senza effetto o veglia: {des['rSic']} {des['dopoSic']}")
        check(des["salute"]["ok"] and des["salute"]["malatiPrima"] >= 1 and des["salute"]["malatiDopo"] == 0
              and des["salute"]["pesteGrazia"] and not des["salute"]["plagueNull"],
              f"la grazia della salute non ha guarito i malati: {des['salute']}")
        check(des["stats"]["granted"] == des["graceOra"] and des["graceOra"] >= 9 and des["stats"]["prayed"] == 0
              and des["stats"]["answered"] == 0,
              f"le preghiere esaudite per grazia entrano nelle statistiche naturali: {des['stats']} grace={des['graceOra']}")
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
                btns: sec.querySelectorAll('.btn-grazia').length,
                abilitati: [...sec.querySelectorAll('.btn-grazia')].filter(b => !b.disabled).map(b => b.dataset.grazia),
                grazie: sec.querySelectorAll('#ds-grazie .voce').length,
                txt: sec.innerText,
                over: [...sec.querySelectorAll('*')].filter(el => el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0).length,
            };
        }""")
        check(dui["on"], "la scheda Desideri non si e' aperta col pulsante in alto")
        check(all(t.strip() not in ("", "–", "—") for t in dui["tiles"]), f"tile dei Desideri vuote: {dui['tiles']}")
        check(dui["pronto"] == 1 and dui["abilitati"] == ["cibo"] and dui["btns"] >= 2,
              f"pulsante «Concedi grazia» non abilitato solo per il desiderio del borgo: {dui}")
        check(dui["over"] == 0, f"scheda Desideri con elementi che sbordano: {dui['over']}")
        page6.click("#ds-list .btn-grazia:not([disabled])")
        page6.wait_for_timeout(300)
        dui2 = page6.evaluate("""() => {
            const w = HYDROGEN.world, sec = document.getElementById('obs-desideri');
            return { grazie: w.grazie.length, granted: w.prayStats.granted, abilitati: sec.querySelectorAll('.btn-grazia:not([disabled])').length,
                storia: sec.querySelectorAll('#ds-grazie .voce').length, pronto: sec.querySelectorAll('.des.ready').length,
                cibo: HYDROGEN.need.cibo, txt: sec.innerText,
                chron: w.chron.slice(0, 3).map(c => c.t) };
        }""")
        check(dui2["grazie"] == 1 and dui2["cibo"] <= 55 and dui2["abilitati"] == 0,
              f"il pulsante «Concedi grazia» non ha esaudito il desiderio: {dui2}")
        check(dui2["storia"] >= 1 and dui2["pronto"] == 1, f"storico delle grazie o riquadro esaudito mancanti: {dui2}")
        check(any("Una grazia fu concessa" in t for t in dui2["chron"]), "cronaca senza grazia concessa")
        check("esaudito oggi" in dui2["txt"] or "Pane per il borgo" in dui2["txt"], "scheda Desideri senza il desiderio esaudito")
        # il salvataggio automatico (ogni ~8 s di gioco) conserva le grazie concesse
        page6.click("#obs-close")
        page6.wait_for_timeout(150)
        page6.evaluate("() => { for (let i = 0; i < 90; i++) HYDROGEN.tick(1, 0.1); }")
        saved6 = page6.evaluate("(k) => localStorage.getItem(k)", SAVE_KEY)
        check(saved6, "salvataggio automatico assente dopo la grazia")
        eco6 = json.loads(saved6)["eco"]
        check(isinstance(eco6.get("grazie"), list) and len(eco6["grazie"]) == 1 and eco6.get("graziaUltima") == des["day"],
              f"grazie concesse non salvate: {eco6.get('grazie')} ultima={eco6.get('graziaUltima')}")
        check(not errs6, "errori console/pagina nella scheda Desideri: " + "; ".join(errs6[:5]))
        page6.close()
        # ricarica: la grazia concessa resta nel salvataggio
        page7 = ctx6.new_page()
        page7.add_init_script(STUB_GL)
        errs7 = []
        attach_errors(page7, errs7, "ricarica desideri: ")
        page7.goto(URL_SAVE)
        wait_game(page7)
        st7 = page7.evaluate("""() => { const w = HYDROGEN.world; return {
            grazie: (w.grazie || []).length, ultima: w.graziaUltima, desideri: !!(w.desideri && Array.isArray(w.desideri.items)),
            giorno: HYDROGEN.clock().day }; }""")
        check(st7["grazie"] == 1 and st7["desideri"] and st7["giorno"] >= 2, f"grazie perse ricaricando il salvataggio: {st7}")
        page7.close()
        check(not errs7, "errori console/pagina ricaricando le grazie: " + "; ".join(errs7[:5]))

        browser.close()
    print(f"OK: test di fumo superati in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    try:
        run()
    except AssertionError as ex:
        print("FALLITO:", ex, file=sys.stderr)
        sys.exit(1)
