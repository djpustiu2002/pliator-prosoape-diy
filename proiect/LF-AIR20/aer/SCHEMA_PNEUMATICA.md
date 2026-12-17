# LF-AIR20 · Schema pneumatică funcțională

**Studiu de proces, fără setări de lucru sau autorizație de presurizare.** Cele patru bare rotunde rămân fixe în ciclu. Schema separă izolarea și evacuarea de siguranță de comanda impulsurilor. Nu reprezintă un circuit de siguranță validat.

```text
  Rețea / compresor + tratare aer
     │
    I0   izolare blocabilă, descărcare pentru mentenanță
     │
    F0   filtru cu separare condens și urmărire Δp
     ├── [T0] tampon certificat, numai dacă măsurătorile îl justifică
     │      └─ manometru, protecție la suprapresiune, purjă și golire proprie
    R0   regulator blocabil, curba de debit de confirmat
     ├── PS0  protecție independentă la suprapresiune → evacuare protejată
    V0   funcție de tăiere și evacuare monitorizată, rearmare controlată
     │
   PT0 / FT0  presiune dinamică și debit total LF
     │
     ├── VS500 (3/2 NC) ── H1 ── PT1 ── racord median ── S500  ↗
     ├── VD500 (3/2 NC) ── H2 ── PT2 ── racord median ── D500  ↖
     ├── VS700 (3/2 NC) ── H3 ── PT3 ── racord median ── S700  ↗
     └── VD700 (3/2 NC) ── H4 ── PT4 ── racord median ── D700  ↖

  O bară în vedere de sus, repere de măsură pe stand
  capăt etanș ┃ PT− ←── ramură A ── PTi ── ramură B ──→ PT+ ┃ capăt etanș
                                     ↑
                              Hi de sub masă
```

S și D indică latura în sensul de transport. Săgețile oblice arată sensul transversal al jetului, spre centru și ușor în sus. PT− / PT+ sunt măsurări la extremități, PTi la intrare. Hi este flexibilul scurt care permite rotirea de reglaj și blocarea colierelor în repaus. Verifică diametrul liber, raza minimă de curbură, retenția la smulgere, poziția față de returul benzilor și accesul la service. Punctele de măsură sunt funcționale, fără instrucțiuni de perforare.

Fiecare valvă de proces are P→A deschis numai la comandă. În repaus P este închis, iar A→R evacuează individual într-o zonă protejată, cu amortizor dimensionat și controlul contrapresiunii. Confirmă curbele în ambele sensuri și timpul real până la stingerea jetului. Urmărește colmatarea cu scame, inclusiv la amortizoare. La o valvă blocată, verificarea PTi și calea independentă de izolare/descărcare rămân necesare. Nu conta pe duze pentru eliminarea energiei reziduale.

## Cronologie de proces

```text
                           fereastră S       așezare       fereastră D
  transport      oprire   ├───────────────────────────────┤ ... oprit ...  evacuare
  VS selectată             ON OFF ON OFF ... │ 0           │ 0
  VD selectată             0                 │ 0           │ ON OFF ON OFF ...
  ambele nealese           0                 │ 0           │ 0
  confirmări               poziție           │ jet S stins │ jet D stins, pachet liber
                                             │ pliu ținut  │ înainte de transfer
```

1. Rețetă sigur identificată, un singur articol în câmp, șabloane confirmate, poziție și oprire validate, aval disponibil, PT0 stabil și cele patru ramuri în repaus. Autorizația de siguranță provine din sistemul de siguranță.
2. Deschide exclusiv VS aferentă formatului. Repetă ON și OFF în fereastra totală S. Modelul de control admite ferestre terminate cu un ON complet. Varianta continuă servește numai pentru comparația numerică. Verifică presiunea reală în intervalele de repaus.
3. Cronometrează pauza între aripi separat de OFF. Cere stingerea efectivă a jetului anterior, stabilitatea primului pliu și refacerea alimentării înainte de VD. La lipsă de confirmare în timpul permis, oprește ciclul. Nu prelungi automat suflarea.
4. Aplică fereastra D, apoi toate ieșirile de proces la zero. Confirmă lipsa jetului, pachetul și zona liberă înainte de transfer. Parametrii electrici, întârzierile mecanice, pragurile și timpii de confirmare rămân de calificat.
5. Orice combinație nepermisă, cădere de energie, jet persistent, anomalie PT sau blocaj inhibă relansarea. Execută oprirea și descărcarea definite prin evaluarea riscului. Resetarea manuală după remediere nu lansează un ciclu.

## Limita de siguranță

T0 poate păstra energie după acționarea V0. Specialistul trebuie să verifice izolarea, golirea fiecărui volum captiv, protecția la regulator defect, evacuarea fără proiecții, comportarea la defect unic și imposibilitatea repornirii intempestive. Pentru intervenții se cer izolarea blocată a energiilor, descărcarea verificată local și controlul restabilirii alimentării. Verifică rezistența, etanșeitatea, îmbinările, capacele, solicitările ciclice și protecțiile prin procedură calificată înaintea probelor. [Ghidul HSE HSG39](https://www.hse.gov.uk/pubns/priced/hsg39.pdf#page=11) și [recomandările de izolare HSE](https://www.hse.gov.uk/agriculture/topics/maintenance-1.htm) oferă referințe tehnice generale. Cerințele legale aplicabile amplasamentului și arhitectura de siguranță rămân de stabilit.

[Model numeric și limite](CALCUL_AER.md)
