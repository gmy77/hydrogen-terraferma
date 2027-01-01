# HYDROGEN · Terraferma 1532

Simulazione di un borgo murato vicentino del Cinquecento, in un solo file HTML (WebGL2, nessuna dipendenza).

I paesani vivono la giornata, sbagliano, **imparano dai propri errori** e **si insegnano le cose** tra loro.
Quando un bisogno del borgo diventa pressante si riunisce la **vicinia** in piazza: chi conosce un rimedio lo propone,
il parroco propone la sua devozione, tutti votano con le ballotte e poi si apre il **cantiere**.

## Come si avvia

**Gioca online:** https://gmy77.github.io/hydrogen-terraferma/

Oppure scarica il repo e apri `index.html` con un browser recente (Chrome, Edge o Firefox).
Il borgo si salva da solo nel browser: riaprendo la pagina la cronaca riprende da dove era rimasta.
Per ricominciare usa il pulsante **Nuovo borgo** oppure apri `index.html?nuovo`.

Sul desktop c'è la scorciatoia **HYDROGEN Terraferma 1532** (icona `icona/hydrogen.ico`): lancia `launch.bat` e apre la versione online,
così ritrovi sempre lo stesso salvataggio del browser. Per giocare in locale senza rete apri direttamente `index.html`.

**💾 Salvataggi**: oltre al salvataggio automatico puoi tenere fino a 8 momenti precisi della storia (con un nome) e ripartire da lì con **Carica**,
oppure **esportare** la storia in un file `.json` e **importarla** su un altro computer o passarla ad altri: si riprende dallo stesso istante.
(HYDROGEN 3 usa un salvataggio nuovo: i borghi salvati con la versione 2 ripartono da capo.)

## Il ciclo bisogno → idea → vicinia → cantiere → verifica

| Bisogno | Opere pratiche (servono il sapere giusto) | Devozione (proposta dal parroco) |
|---|---|---|
| Acqua | Pozzo-cisterna alla veneziana, Roggia dal torrente | Capitello votivo della Madonna |
| Riparo | Portico coperto della Contrada Bassa | — |
| Sicurezza | Lanterne di ferro, Barchessa fuori le mura | Croce votiva |
| Cibo | Granaio pubblico (fontego), Filare di gelsi con abbeveratoio, Mulino ad acqua (dopo la roggia) | — |
| Salute | Orto dei Semplici, Filtro di sabbia della cisterna | Edicola di San Rocco |

- **Il sapere si conquista.** Il fabbro sa forgiare lanterne, il mugnaio conosce i mulini, la fornaia i granai,
  l'erborista le erbe, muratori e tagliapietre sanno murare. Il resto si impara sbagliando
  (il pozzo che si secca, le viti bruciate, il grano marcito, i buoi chiusi fuori dalle mura)
  o ascoltando chi l'ha imparato.
- **Fede contro pratica.** Un'opera di devozione conforta ma non risolve: se il bisogno non cala, chi l'ha votata
  impara la lezione e perde un po' di fede. Se invece il tempo cambia per caso, i devoti gridano al miracolo.
- **Anche le opere possono sbagliare.** La prima cisterna nasce senza filtro di sabbia: l'acqua è torbida,
  arrivano le febbri, lo speziale capisce perché e la vicinia vota il rifacimento.
- **I cantieri sono vivi.** Ponteggi, gru a ruota, paesani che portano pietre e travi, polvere, martelli;
  all'inaugurazione suonano le campane e parte la girandola di fuochi.
- **Cronaca del Borgo.** Ogni fatto importante viene annotato con la data («Adì 7 maggio 1532 …»).

## Stagioni e generazioni (HYDROGEN 3)

- **Calendario lungo.** Ogni giorno simulato vale 15 giorni del calendario. Dal menu **Velocità** si sceglie quanto corre il tempo:
  a **Normale** un giorno del borgo dura poco più di 3 minuti (un anno circa 78 minuti), c'è anche **Lenta** per guardare con calma,
  e salendo fino ad **Anni (60×)** e **Secoli (200×)** passano decenni in pochi minuti. La velocità scelta resta memorizzata.
- **Quattro stagioni.** L'erba ingiallisce d'estate e si arrossa d'autunno; d'inverno nevica e la neve si posa su tetti e campi.
  Il meteo segue la stagione (estati secche, autunni piovosi), d'inverno non si ara, il freddo pesa sulla salute e la fame sul granaio.
- **Famiglie vere.** Ogni paesano ha nome, cognome, età e sesso. Ci si sposa, nascono figli, si invecchia (capelli bianchi, bastone) e si muore,
  con una mortalità simile a quella delle campagne del Cinquecento, che cresce con febbri, fame e inverni duri.
- **Il sapere passa di generazione in generazione.** A 14 anni i figli prendono il mestiere del genitore e ne ereditano parte del sapere.
  I segreti di mestiere (murare, mulino, lanterne, erbe…) si passano solo in famiglia, tra colleghi o lavorando insieme al cantiere.
  Ciò che si è solo sentito dire si può dimenticare; ciò che si è imparato sbagliando resta.
  Se muore l'ultimo che sapeva una cosa, quel sapere si perde: la cronaca lo annota.
- **I ruoli passano di mano.** Quando muore il bifolco, la lavandaia, lo speziale o il parroco, il posto va a un figlio o a un altro paesano;
  se non c'è nessuno arriva qualcuno da Vicenza. Quando il borgo si svuota, arriva gente dalla campagna dei colli Berici.

## Osservatorio del Borgo

Il pulsante **📊 Osservatorio** (o `index.html#osservatorio`) apre una pagina di grafici:

- **Borgo:** popolazione e bambini, **indice di rinascita**, piramide delle età, nascite e morti, età media, fede media, regole apprese,
  regole conosciute, i cinque bisogni e le opere costruite, giorno per giorno.
- **Persone:** l'elenco di tutti, vivi e defunti, ordinabile e con ricerca. Per ognuno: gli aspetti di oggi (energia, sete, fede, prudenza,
  regole sapute, errori, regole dimenticate), la famiglia (genitori, coniuge, figli), la sua storia in grafico e una
  **simulazione di 1000 vite possibili** da oggi, con probabilità di essere vivo a ogni età, età attesa alla morte,
  rischio di morire entro un anno e probabilità di sposarsi o avere un figlio.
- **Sapere:** come si diffonde ogni regola nel tempo, chi l'ha scoperta per primo e quanti la sanno oggi.
- **Desideri** (anche dal pulsante **🙏 Desideri**): i desideri del borgo pregati oggi — quota in percentuale, fedeli, fervore medio —
  con la **provvista** che arriva da sé quando il borgo prega unito e fa la sua parte, il rovescio (controindicazione) di ogni provvista,
  la lettura del giorno con il collegamento alla **Bibbia in volgare**, lo storico di provviste e rovesci e il confronto onesto
  fra preghiere naturali e provvista.
- **Comune** (anche dal pulsante **🎖 Comune**): il sindaco in carica e il suo programma, l'**indice di rinascita** nel tempo,
  l'ultima elezione con i voti di ogni candidato, il **Libro delle Carte** (carte attive, bocciate, sciolte, firmatari, rispetto e multe),
  le **voci del borgo** (che cosa si dicono i paesani), lo storico delle elezioni con il bilancio di ogni mandato e la sezione
  **Ordine pubblico e manutenzioni**: guardia in ronda, giri fatti, spesa giornaliera del comune, efficienza delle quattro voci
  (acqua da bere, fognature, strade e mura, guardia), furti sventati e subiti, e la **bottega del borgo** con creazioni e scoperte.

- **Registro** (anche dal pulsante **🧮 Registro**): ogni cosa che accade riceve un numero progressivo, con data, ora,
  giorno simulato e i valori del borgo in quell'istante (abitanti, i cinque bisogni, regole conosciute).
  Grafici: la **linea del tempo** con ogni evento come un punto sulla riga della sua categoria, il ritmo degli eventi,
  il totale progressivo, il conteggio per categoria (quota e frequenza per anno) e l'andamento di ogni categoria nel tempo.
  Sotto c'è la tabella completa, con filtri, ricerca ed **esportazione CSV**.

Dalla scheda di un paesano nel borgo, il pulsante **📊 Scheda completa** apre direttamente la sua pagina.

## Il borgo che cresce: case, mura, licenze, tasse e legna

- **Il paese**: il borgo è fondato ai piedi del **monte a nord**, con il Bosco del Comune sulle pendici.
  A sud ci sono la porta e i campi; più giù la **strada bianca** scende fino alla **città nuova sul grande mare**,
  con moli, navi, un campanile altissimo e la chiesa con la cupola.
- **Spazio per le famiglie**: ogni casa ha posto per una famiglia. Quando gli abitanti superano i posti comodi
  nasce il bisogno **Case** e le nascite rallentano. La vicinia costruisce prima negli **ultimi lotti dentro le mura**,
  poi vota l'**allargamento delle mura** verso ovest: il **Borgo Nuovo**, con la Porta Nuova e tre file di case.
- **Licenza e tassa**: per allargare le mura la comunità manda una **supplica al Podestà di Vicenza**, che risponde dopo un mese.
  La licenza costa una tassa: se in cassa non ci sono i soldi, la supplica è respinta e si riprova più avanti.
- **Cassa della comunità** (ducati): entrano il lavoro dei paesani, la vendemmia, il mulino e il granaio;
  escono la **taglia alla Serenissima**, pagata a **San Martino** per ogni focolare, le licenze, i mastri dei cantieri e la legna comprata.
- **Legna**: serve ai cantieri e per scaldarsi d'inverno (senza legna le case gelano e arrivano le febbri).
  Si **taglia nel Bosco del Comune**, dove i boscaioli lavorano con l'ascia e gli alberi ricrescono dalle ceppaie in qualche anno,
  oppure si **compra dal mercante della città sul mare**. Chi taglia quasi tutto il bosco impara a farlo a turno (il «ceduo»).
- **Nozze con chi viene da fuori**: se in paese non c'è nessuno libero, ci si sposa con qualcuno dei paesi vicini,
  che viene a vivere nel borgo.

## Generazioni, pelle e pregiudizio

- **Camposanto** accanto alla chiesa: le ultime sepolture con la croce, le ossa più vecchie nell'**ossario**, come si faceva davvero.
  Cliccandolo si vedono gli ultimi sepolti e l'età media alla morte degli adulti (con le regole attuali, intorno ai 50-60 anni).
- **Colore della pelle ereditato**: ogni persona ha la sua tonalità e i figli nascono con una via di mezzo tra quella dei genitori.
  Dalla città sul mare arriva gente di ogni colore, e ci si sposa anche con chi viene da fuori.
- **Il pregiudizio è una credenza falsa.** All'inizio, come è verosimile nel 1532, qualcuno diffida di chi ha la pelle diversa:
  a volte non lo ascolta, gli dà meno voti in vicinia, e i bambini lo prendono in giro.
  Ma vivere vicini, lavorare insieme al cantiere, imparare da quella persona e vedere riuscire le sue proposte lo smentiscono,
  finché si impara la regola: «Il colore della pelle non dice niente di una persona: contano ciò che sa e ciò che fa».
- **Regola della simulazione**: il colore della pelle **non cambia nulla** di ciò che una persona è o sa fare
  (salute, mestiere, sapere, forza, figli, durata della vita). Cambia solo l'aspetto e i pregiudizi degli altri.
  Nell'Osservatorio i grafici «Pregiudizio medio» e «Abitanti per colore della pelle» mostrano come va a finire.

## Chiesa, messa e preghiere

- Ogni mattina le campane chiamano alla **messa**: quasi tutto il paese entra in chiesa, e sopra la facciata si legge quanti fedeli ci sono.
- Chi arriva dalla città sul mare può essere cristiano di **rito greco** (la comunità greca di Venezia era numerosa): stesso Dio, altro rito, prega in casa.
- Ogni giorno (non solo nelle difficoltà) i fedeli **pregano per ciò che più pesa al borgo**: acqua, cibo, salute, riparo, sicurezza,
  **giustizia** (liti e risse), **festa** (giorni senza festa, stanchezza), **lavoro** (cassa vuota, cantiere fermo, inverno).
  Il bisogno sentito ha più probabilità di raccogliere preghiere, ma non tutti pregano per la stessa cosa: nasce così la
  distribuzione dei **desideri del giorno**. Pregare dà **conforto** (un po' di energia).
- **La Bibbia in volgare.** Il pulsante **📖 Bibbia** in alto (e il collegamento nella scheda della chiesa e nella pagina Desideri) apre
  il libro che il parroco legge alla messa e che i paesani citano per strada: **Comandamenti**, **Salmi**, **Vangeli** (Beatitudini,
  Padre nostro, Seminatore, moltiplicazione dei pani, tempesta sedata, buon pastore, casa sulla roccia, Cana, talenti…) e **storie dei santi**
  (San Marco, San Rocco, Sant'Antonio Abate, San Giovanni Battista, San Martino, San Vincenzo), tutti in volgare e ciascuno legato a un tema del borgo.
  Ogni giorno il parroco sceglie una **lettura del giorno** vicina al bisogno più sentito (in peste, San Rocco e i salmi dell'infermo), la legge
  alla messa, orienta un po' la sua preghiera e i paesani la citano nelle voci del borgo.
- **Desideri del borgo, provvista e rovesci.** Non c'è nessun pulsante da premere: alla messa delle 9 il cartello sopra la chiesa mostra il
  desiderio più sentito con la sua percentuale. Nella pagina **🙏 Desideri** dell'Osservatorio si leggono i desideri del giorno — quota delle
  preghiere (in percentuale), numero di fedeli, fervore medio —, la lettura del giorno e la **parte del borgo** (lavoro e opere che servono).
  Quando un desiderio raccoglie almeno il **50%** delle preghiere, con almeno **5 fedeli** e fervore medio di almeno **45%**, e il borgo **fa la sua parte**
  (manutenzione dell'acqua ≥60% per l'acqua; granaio, mulino, roggia o aratro per il cibo; fognature tenute, lazzaretto, orto, filtro o sapone per la salute;
  guardia in servizio e pagata per la sicurezza; strade tenute o argini per il riparo; sindaco in carica e almeno una pace per la giustizia;
  cassa e legna per la festa; almeno dieci braccia valide e legna per il lavoro), la **provvista** arriva da sé, **una sola volta al giorno**.
  Ogni provvista però porta il suo **rovescio** (la controindicazione è scritta nella scheda prima che accada):
  - **Acqua** (pioggia per i campi / acqua buona al pozzo): piove per due giorni e il bisogno d'acqua cala di 32; ma la pioggia batte sui tetti mal riparati e bagna la legna (riparo +6, legna −2);
  - **Cibo** (pane per il borgo / raccolto abbondante): il bisogno di cibo cala di 35; ma col grano che avanza i topi si fanno arditi (salute +4);
  - **Salute** (fine della peste / salute per i malati): il bisogno di salute cala di 35 e, se c'è la peste, tutti i malati guariscono; ma molti ci vedono un segno del cielo (malocchio +0.06) e i guariti si stancano (energia −8);
  - **Sicurezza** (protezione da ladri e paure): il bisogno di sicurezza cala di 32 e per due notti la guardia veglia senza fallo; ma le ronde serrate insospettiscono (pregiudizio +0.04);
  - **Riparo** (tetti saldi contro le intemperie): il bisogno di riparo cala di 32; ma per far presto si consuma la legna di riserva e si trascurano le altre opere (legna −3, sicurezza +3);
  - **Giustizia** (pace e buon governo): le paci tra le famiglie tornano e le liti si spengono; ma le paci imposte durano poco e chi si sente in torto cova rancore (relazioni −0.2);
  - **Festa** (Festa del Vino in piazza): una giornata di festa per tutti, energia +15 e un po' di fede in più; ma si mangia e si beve di più (cibo +8, cassa −2) e il vino accende qualche lite;
  - **Lavoro** (giornata di lavoro comune): cassa +6 ducati, legna +4 carri e cantiere più avanti; ma è fatica per tutti (energia −10), qualcuno si fa male e la messa resta più vuota.
  Ogni provvista finisce in cronaca come fatto ordinario del borgo (categoria **Provvista** nel Registro), con il suo rovescio; alza di un po' la fede di chi pregava e compare nello storico.
  Niente processioni né ringraziamenti speciali: il borgo lavora e la cronaca registra.
- **Ricevono risposta?** Un mese dopo si controlla se quel bisogno è calato e, per confronto, quanto spesso calano i bisogni negli stessi periodi.
  Chi si sente esaudito si rafforza nella fede, chi no a volte dubita; la predica, le feste e la comunità riportano piano la fede verso la media del tempo.
  Le preghiere andate a buon fine con la provvista sono contate a parte e restano **fuori** dalle statistiche naturali.
- La scheda della **chiesa** mostra chi officia, battesimi, nozze e funerali, i fedeli alla messa, i più devoti, la lettura del giorno,
  il desiderio di oggi e il confronto delle preghiere; nell'Osservatorio ci sono i grafici «Fedeli alla messa» e «Preghiere e risposte» e la pagina «Desideri».
- Nella simulazione **non c'è un intervento divino programmato**: ciò che accade dipende dal tempo, dal lavoro e dal caso.
  La provvista è un fatto ordinario del borgo che arriva quando c'è unità nella preghiera e opera dell'uomo, e porta sempre il suo rovescio.
  Se ci sia una risposta, come nella vita, resta una questione di fede.

## Eventi storici: la città sul mare, la peste, la carestia, le piene, il mais

- **La città sul mare** è viva: di giorno i **carri** salgono e scendono la strada bianca, le **navi** entrano ed escono dal porto.
- **La peste** arriva prima in città, con le navi del grano piene di **ratti** (si vedono sui moli), poi può salire al borgo coi carri.
  C'è anche la grande peste del **1576**. Nel borgo il contagio passa in casa e tra i vicini; chi si ammala guarisce (e resta immune) o muore.
- **Come nella vita vera**: dal pulpito la peste è il **castigo di Dio** per i peccati, si fanno processioni (che però radunano la gente e
  **aumentano il contagio**) e si cerca un **capro espiatorio** nei forestieri venuti dal porto: il pregiudizio cresce.
  Quando la peste finisce, i fatti lo smentiscono: sono morti borghigiani e forestieri, devoti e no, e la colpa non era di nessuno.
- **Ciò che si impara**: isolare i malati (il **lazzaretto**, come quello di Venezia del 1423) e **chiudere la porta** a chi viene da luoghi appestati
  (le «fedi di sanità»): durante le epidemie in città i carri restano fermi lungo la strada.
- La simulazione segue il **meccanismo vero** (le pulci dei ratti, scoperto nel 1898), mentre i paesani credono all'«aria cattiva».
- **Dopo la peste**, come accadde davvero, arriva gente dalla campagna a riempire case e mestieri e ci si sposa di più: il borgo si riprende in pochi anni.
  Nel 1577 arriva la notizia del voto del Doge per la chiesa del **Redentore** di Palladio.
- **Carestia** (anche quella grande del **1590**): chi ha il granaio resiste. **Piene del torrente**: campi allagati e legna perduta,
  finché non si alzano gli **argini**. Gli argini di terra battuta corrono lungo il lato esterno della roggia, con l'angolo sud-est chiuso
  e il varco lasciato aperto dove passa la strada da Porta Padova al mare (si fermano ai due lati della strada e riprendono dall'altra parte).
  **Il mais** («sorgo turco») arriva dalla città verso metà secolo: il primo raccolto può fallire,
  poi rende più del frumento e accanto alla strada del mare cresce un campo che cambia colore con le stagioni.

## Nomi del posto

Come nei registri di battesimo vicentini del Cinquecento: nomi in forma veneta (Zuanne, Zorzi, Isepo, Bortolo, Domenego, Menega, Anzola, Zanetta…);
il primo figlio prende il nome del nonno paterno, la prima figlia quello della nonna paterna, poi i nonni materni;
il nome del fratellino morto passa al nuovo nato; a volte si sceglie il santo del giorno (Zuanne a San Giovanni, Rocco a San Rocco, Natale a Natale);
dopo il Concilio di Trento (1563) si diffondono i nomi composti (Zuan Battista, Zuan Maria) e Maria, poi Carlo (San Carlo Borromeo).
Se in famiglia c'è già qualcuno con lo stesso nome si aggiunge il patronimico («Bastian di Agostin»).
Chi arriva da fuori ha il cognome della sua terra: da Malo, da Thiene, da Schio, Trevisan, Padovan, Furlan; dal porto Schiavon, Greco, Candiotto.
Nell'Osservatorio, «Nomi più diffusi oggi».

## Menti più profonde

- **Carattere**: ognuno è più o meno curioso, prudente, testardo e chiacchierone (in parte come i genitori).
  I chiacchieroni insegnano e spettegolano, i curiosi imparano e inventano, i testardi non cambiano idea, i prudenti votano «Rimandare».
- **Regole storpiate**: passando di bocca in bocca una regola può arrivare sbagliata (es. «Mettere la sabbia sopra la vera del pozzo»):
  chi la sa storpiata crede di sapere ma non sa, e la insegna storpiata, finché qualcuno che la sa giusta lo corregge.
- **Superstizioni**: l'aria cattiva (chi ci crede non isola i malati), il malocchio (amuleti dei ciarlatani), le comete che annunciano sventure
  (c'è la **Grande Cometa del 1577** nel cielo notturno). Si diffondono coi pettegolezzi; i fatti le smentiscono,
  ma vale anche il **pregiudizio di conferma**: se dopo una cometa arriva una disgrazia, ci si crede di più.
- **Fiducia, amicizie e rancori**: chi propone opere riuscite guadagna fiducia ed è più ascoltato e votato. Chi vive vicino diventa amico;
  liti di vicinato, sconfitte in vicinia e affronti creano rancori, che si sciolgono solo piano piano.
- **Fazioni in vicinia**: devoti, pratici e prudenti, ciascuna con la sua guida.
- **Invenzioni**: un curioso combina due regole e ne scopre una nuova: la **gualchiera** (mulino + legno), la **fornace** per mattoni e coppi
  (murare + ceduo, cantieri più economici), il mais irrigato, la distillazione delle erbe.

## Liti e giustizia

Come nella Terraferma veneziana del Cinquecento:
- ogni anno **tutti gli abitanti maggiorenni** eleggono il **sindaco** (prima era il marigo scelto dai capifamiglia):
  ogni candidato porta un **programma** legato a uno dei bisogni del borgo e un breve discorso; il voto pesa fiducia, carattere,
  relazioni, pregiudizio, fede e quanto quel bisogno si sente urgente. Il sindaco tiene i conti del comune, compone le **liti piccole**,
  dà una spinta all'economia e al cantiere del proprio programma; a fine mandato il borgo tira il **bilancio** (buon mandato, discreto,
  senza lode né infamia, fallito) e la sua fama sale o cala di conseguenza;
- a **Pasqua** il **parroco** fa da paciere prima della comunione;
- quando un rancore diventa grosso si arriva alla **rissa** all'osteria, con un ferito: allora si va dal **notaio** per la **carta di pace**,
  con testimoni e 25 ducati di pena per chi la rompe;
- se la pace si rompe, il caso va al **Podestà di Vicenza**: **multa** o, per i più testardi, **bando** per cinque anni.
  Il bandito poi torna, e chi aveva un ruolo speciale lo trova preso da altri.
- Nell'Osservatorio il grafico «Liti e giustizia»; nel Registro le categorie Sindaco, Pace, Rissa, Bando e Podestà.

## Il comune che impara: Libro delle Carte, voci e traiettoria

- **Libro delle Carte** (tenuto da Alvise lo Scrivano): quando qualcuno ha imparato una regola (dall'esperienza, da un maestro o da un
  errore) può proporla per iscritto. Diventa una **carta** del borgo con un titolo e un obbligo («Carta del granaio», «Bando del riparo»,
  «Carta del buon vicinato»…). Gli adulti la firmano (serve un quorum) e chi firma si obbliga a rispettarla. Ogni due giorni simulati
  si controlla chi la rispetta: chi non la rispetta paga una **multa** al comune e, spesso, impara la regola a proprie spese; se la carta
  è rispettata insegna per l'esempio a chi non l'aveva firmata, fa calare il bisogno collegato, e quando troppi firmatari la ignorano
  il sindaco la **scioglie**. Le carte bocciate per mancanza di firme restano annotate nel Libro.
- **Voci del borgo**: quando due paesani si incontrano per strada, al pozzo o in piazza **parlano tra loro** di episodi veri della
  simulazione: una regola sbagliata e chi la corregge, una carta appena firmata, il sindaco e il suo programma, la peste, il bisogno
  più urgente, la festa o il tempo. Le ultime voci compaiono in basso per pochi secondi, restano nella scheda della persona e nell'Osservatorio.
- **Indice di rinascita (0–100)**: misura se il borgo sta rifiorire o scivolare nel disastro, combinando bisogni, cassa, popolazione,
  opere, sapere medio, carte attive e rispettate, giudizio del sindaco, pregiudizio e malattia. Ogni cambio di livello
  (Disastro → Sofferenza → Faticosa stagnazione → Ripresa → Rinascita) finisce in cronaca e nel Registro; il grafico è nel Borgo e nel Comune.
- Nel Registro due nuove categorie: **Carta del borgo** e **Traiettoria**.

## Ordine pubblico, manutenzioni, bottega e scoperte inattese

- **Manutenzione pagata ogni giorno dal comune.** Con le tasse il comune paga quattro voci: **acqua da bere** (pozzi, cisterna,
  roggia e fontana), **fognature e nettezza** (pilelle, scoli, letame), **strade, mura e porte** (selciato, portoni, lanterne) e
  **ordine pubblico e guardia** (stipendio e ronda). La spesa è modesta (circa mezzo ducato al giorno) e cala se in bottega si
  fabbricano gli attrezzi giusti. Se in cassa non basta si paga in proporzione, restano **arretrati**, l'efficienza cala e,
  sotto il 60%, i bisogni collegati peggiorano (acqua, salute, riparo, sicurezza); la cronaca annota quando una voce è trascurata.
  Quando il comune torna a pagare, la manutenzione si rimette in pari.
- **La guardia fa la ronda giorno e notte.** Il caporale non sta più fermo alla Porta Padova: con l'alabarda percorre in continuo
  contrade, piazza, chiesa e porte (e di notte porta la **lanterna**). La sua posizione è anche nel riquadro della porta e nella
  scheda Comune.
- **Furti dei forestieri.** Di notte (tra l'una e le quattro e mezza) dei ladri venuti da fuori possono tentare un furto al granaio,
  alla cassa o al magazzino. La ronda li sventa tanto più spesso quanto più è pagata e attrezzata (lanterne del fabbro, lume di vetro):
  se li sventa la cronaca lo annota e la guardia guadagna fama; se il furto riesce spariscono ducati o carri di legna e la paura cresce.
- **La bottega del borgo.** I paesani (fabbro, falegname, muratore, bottaro, cestaio…) fabbricano da soli ciò che serve, con legna
  del bosco e qualche ducato, ognuno secondo il proprio mestiere: **secchio di doghe**, **pala e zappa**, **carriola da cantiere**,
  **lanterna da ronda**, **cesto di vimini**, **botte di doghe**, **coppi e tegole**, **aratro col vomere**, **campanella della
  porta**, **attrezzi da vigna**. Ogni oggetto sconta la manutenzione della voce che aiuta o porta un vantaggio concreto (l'aratro
  abbassa il bisogno di cibo, gli attrezzi da vigna rendono di più in vendemmia, la campanella aiuta la ronda a sventare i furti,
  i coppi proteggono i tetti). Chi lo crea guadagna stima.
- **La bottega si vede in piazza.** In Piazza Grande c'è il **banco di legno con l'insegna e l'incudine**: ogni mattina (dalle 8:12
  alle 11:48) il mastro scelto tra gli artigiani liberi del mestiere giusto lavora al banco con martello e scintille, e un cartello
  dice chi è e cosa fabbrica. Anche le Voci del borgo ne parlano. Il **programma del sindaco** orienta la bottega: le ricette legate
  al bisogno del programma (cibo → aratro e attrezzi da vigna, acqua → secchi e botti, riparo/case → tegole e carriole, sicurezza →
  lanterna e campanella, salute → pala e cesto) hanno la precedenza, e la prima volta la cronaca lo racconta. Il sindaco può
  anche proporre la **Carta della bottega** nel Libro delle Carte: si rispetta se tra un controllo e l'altro il banco fabbrica
  qualcosa; se resta ferma per due controlli, la carta si scioglie.
- **Scoperte inattese, anche a catena.** Provando e riprovando in bottega nascono cose che nessuno aveva chiesto: la **ruota dentata**
  (il mulino rende di più), l'**acquedotto di legno** (l'acqua costa meno), il **sapone di cenere e grasso** (meno febbri), il **lume
  di vetro** per la ronda (la guardia vede lontano). Con i requisiti giusti se ne aprono altre: il **maglio idraulico** (ruota dentata
  + mulino: cantieri più spediti e più introiti), la **fontana pubblica** (acquedotto + cisterna: acqua meno cara e più abbondante),
  il **vetro da finestra** (lume di vetro + sapone: meno freddo e meno febbri). Ognuna finisce in cronaca (con «partendo da…»), nel
  Registro (categorie **Creazioni** e **Invenzione**) e nella scheda Comune dell'Osservatorio, che racconta anche cosa si è fabbricato,
  l'ultima scoperta e chi lavora oggi al banco.
- La barra delle risorse mostra anche l'efficienza media della manutenzione (🛠 %).

## Il borgo diventa città

- Dopo il Borgo Nuovo, una **seconda cerchia di mura**, il **Borgo di Ponente**, con la Porta di Ponente e dodici case (nuova licenza e tassa più alta).
- Un **camposanto nuovo fuori dalle mura** quando il sagrato e l'ossario non bastano più (per le morti normali o dopo un'epidemia),
  con muro, cappella, cipressi e una croce per ogni sepoltura; durante la peste, prima che ci sia, si scava una fossa comune.

## Case e luoghi

Ogni casa ha la sua famiglia: le spose vanno a vivere dal marito, i figli restano coi genitori, chi arriva trova una casa libera.
Cliccando una casa si vede chi ci abita, la contrada, se le finestre sono accese e gli ultimi fatti della famiglia;
cliccando un nome si passa a quella persona. Hanno una scheda con nota storica anche la chiesa, il campanile, il lavatoio,
il pozzo, i banchi del mercato, le due porte, le mura, i campi e le vigne.

## Grafica

Ombre del sole e della luna, bagliore di torce e finestre, acqua con riflessi, nebbia del mattino,
stelle e lucciole di notte, effetto plastico (tilt-shift). Con **Grafica: Leggera** si spengono ombre e post-produzione
per i computer meno potenti.

## Comandi

- **Interfaccia**: A− / A+ rimpiccioliscono o ingrandiscono pannelli e testi; «–» e «+» riducono o riaprono «Bisogni del borgo» e «Apprendimento collettivo»;
  **Nascondi pannelli** (o tasto **H**) lascia solo il borgo. Le scelte restano memorizzate.

- Trascina o W/A/S/D: muovi la vista · Rotella o Q/E: zoom
- Clic su un paesano: pensieri, memoria e lezioni apprese · Clic su un edificio: nota storica ed effetto
- **Regia automatica**: la camera vola sulla vicinia, sui cantieri e sulle inaugurazioni
- **Audio**: campane, tuoni, pioggia e martelli (sintetizzati, nessun file esterno)

## Test

`python tests/test_smoke.py` (Playwright + Chromium headless) fa girare la simulazione per oltre 60 giorni e controlla:
nessun errore console/pagina, elezioni del sindaco con bilancio, Libro delle Carte, Voci del borgo, indice di rinascita,
manutenzione pagata ogni giorno, ronda della guardia anche di notte, furti sventati, creazioni e scoperte inattese in bottega,
ricette nuove, scoperte a catena con i loro requisiti, mastro visibile al banco in piazza e programma del sindaco che orienta la bottega,
desideri del borgo (distribuzione delle preghiere in percentuale, soglie di quorum, otto desideri con giustizia, festa e lavoro,
provvista automatica solo con la parte del borgo, effetti e controindicazioni di tutte e otto, cooldown, statistiche naturali tenute separate),
Bibbia in volgare in gioco (passi, lettura del giorno, scheda della chiesa, apertura dal pulsante e dalla pagina Desideri),
argine della roggia (blocchi continui senza buchi, angolo sud-est chiuso, varco aperto sulla strada da Porta Padova al mare),
grafici e schede dell'Osservatorio (compresa la pagina Desideri), ricarica del salvataggio nuovo,
compatibilità con un salvataggio v3 senza i campi nuovi e il caso del comune senza soldi (arretrati, allarme, bisogni che peggiorano).

`originale-v1.html` è la prima versione dell'esperimento, conservata per confronto.
I prossimi passi sono in [TODO.md](TODO.md).

## Copyright

Copyright (c) 2026 Pignolo Gimmy, con la collaborazione di Gemini e Claude. Tutti i diritti riservati. Vedi [LICENSE](LICENSE).
