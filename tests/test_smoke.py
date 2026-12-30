#!/usr/bin/env python3
"""Test di fumo di HYDROGEN · Terraferma 1532.

Apre index.html in Chromium headless (Playwright), fa girare la simulazione per
oltre 60 giorni simulati e controlla le meccaniche del comune:
elezioni del sindaco con bilancio, Libro delle Carte, Voci del borgo,
indice di rinascita, scheda Osservatorio «Comune», compatibilita' con un
salvataggio v3 vecchio e ricarica del salvataggio nuovo.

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
                      f"voci={st['voci']} indice={st['indice']} pop={st['pop']}", flush=True)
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
            resLine: document.getElementById('res-line').textContent,
            over: [...document.querySelectorAll('#obs-comune *')].filter(el => el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0).length,
        })""")
        check(com["tabOn"], "la scheda Comune non si e' aperta")
        check(all(t.strip() not in ("", "–", "—") for t in com["tiles"]), f"tile della scheda Comune vuote: {com['tiles']}")
        check(com["carte"] >= 1 and com["voci"] >= 1 and com["storico"] >= 2, f"scheda Comune incompleta: {com}")
        check(com["canvasIndice"] == 1, "grafico indice assente nella scheda Comune")
        check(com["votoRows"] >= 2, "barre dei voti assenti nella scheda Comune")
        check(len(com["resLine"]) > 0 and "🧭" in com["resLine"], "barra risorse senza indice di rinascita")
        for tb in ["borgo", "persone", "sapere", "comune", "registro"]:
            page.click(f"#obs nav button[data-tab='{tb}']")
            page.wait_for_timeout(120)
        page.click("#obs-close")
        check(not errs, "errori console/pagina dopo le schede dell'Osservatorio: " + "; ".join(errs[:5]))

        # ------------------------------------------------------------------
        # 2. Salvataggi: nuovo formato e compatibilita' con un v3 vecchio
        # ------------------------------------------------------------------
        saved = page.evaluate("(k) => localStorage.getItem(k)", SAVE_KEY)
        check(saved, "salvataggio automatico assente")
        data = json.loads(saved)
        check(data.get("v") == 3, "versione del salvataggio diversa da 3")
        ev = data.get("eco", {}).get("ev", {})
        for k in ["marigoProgram", "marigoStart", "marigoEval", "votoRecente", "elezioni", "carte", "carteN", "voci", "traiett"]:
            check(k in ev, f"campo {k} assente nel salvataggio")
        old = json.loads(saved)
        for k in ["marigoProgram", "marigoStart", "marigoEval", "votoRecente", "elezioni", "carte", "carteN", "voci", "traiett", "marigoId", "marigoYear"]:
            old["eco"]["ev"].pop(k, None)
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
            hasIndice: typeof w.hist[w.hist.length - 1].indice === 'number' }; }""")
        check(st2["carte"] and st2["voci"] and st2["elezioni"] and st2["traiett"], f"campi nuovi non inizializzati caricando un v3 vecchio: {st2}")
        check(st2["day"] >= 1, "giorno perso caricando il v3 vecchio")
        page2.evaluate("() => { HYDROGEN.setSpeed(20); }")
        advance(page2, 480)
        st2b = state(page2)
        check(st2b["day"] >= st2["day"] + 8, f"il v3 vecchio non avanza: giorno {st2b['day']}")
        check(st2b["elezioni"] >= 1 and st2b["voci"] > 0 and st2b["indice"] is not None, f"meccaniche non riprese dal v3 vecchio: {st2b}")
        page2.click("#btn-comune")
        page2.wait_for_timeout(300)
        ui2 = page2.evaluate("""() => ({
            tiles: [...document.querySelectorAll('#obs-comune .tile b')].map(e => e.textContent),
            storico: document.querySelectorAll('#cm-storico tr').length,
            canvas: document.querySelectorAll('#cm-indice canvas').length })""")
        check(all(t.strip() not in ("", "–", "—") for t in ui2["tiles"]) and ui2["storico"] >= 1 and ui2["canvas"] == 1, f"scheda Comune vuota dopo il v3 vecchio: {ui2}")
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

        browser.close()
    print(f"OK: test di fumo superati in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    try:
        run()
    except AssertionError as ex:
        print("FALLITO:", ex, file=sys.stderr)
        sys.exit(1)
