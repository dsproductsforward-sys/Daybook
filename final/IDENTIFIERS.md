# Identifier check (identifiers.csv)

All sources were fetched in this session (container date 2026-12-31).

## How each scheme was checked
- **RxNorm**: Drug Ontology (ufbmi/dron, commit 7477e15, 2026-12-29), `src/templates/ingredient.tsv`; DrON states it is current through RxNorm release 20AA_261207F. `rxcui.tsv` showed no replacement for the ids used. This is a secondary source: RxNav was not reachable.
- **ChEBI**: labels read from DrON's `imports/chebi_import.owl` (same commit). An import subset, not the ChEBI site (not reachable).
- **MeSH**: NLM E-utilities (esearch/esummary, db=mesh) on www.ncbi.nlm.nih.gov, the host `chronos/scale/pull_mesh.py` already uses. id.nlm.nih.gov, meshb and eutils.ncbi were refused. Labels are the first MeSH term returned.
- **UNII**: ingredient and active-moiety codes in the DailyMed SPL XML for each product (rosiglitazone: Avandia label of 2010; canagliflozin: Invokana). Not checked against FDA's UNII registry itself.
- **HPO**: `hp.obo`, data-version hp/releases/2026-12-09.
- **PMID / NCT**: PubMed records by E-utilities efetch (XML, DataBankList). `pubmed.ncbi.nlm.nih.gov/?format=pubmed` returned a browser-check page, so it was not used for records (only the search result ids).

## Not verified or missing
- Salt/ester forms (paliperidone palmitate, ritlecitinib tosylate, brepocitinib tosylate): no RxNorm or ChEBI id verified. The RxNorm and ChEBI ids given name the base (match = close). UNII is given for both forms.
- HPO: no term for myocardial ischemia or for lower limb amputation. Do not substitute HP:0001677 (coronary artery atherosclerosis) or HP:0033678 (acute coronary syndrome) as exact.
- MeSH D000671 is a procedure and is not limb-specific.
- ClinicalTrials.gov was not opened; NCT numbers come from PubMed records only.

## Surprises
- Estradiol: DrON maps RxNorm 4083 to CHEBI:23965 ("estradiol", a class); the hormone itself is CHEBI:16469 (17beta-estradiol). The CSV gives 16469 as exact and 23965 as close.
- Brepocitinib and ritlecitinib sit in MeSH under Pfizer codes (PF-06700841, PF-06651600); "brepocitinib" is not a MeSH search term. The link rests on ChEBI listing PF-06700841 as a synonym of CHEBI:756963.
- One MeSH descriptor (D000068882) covers both paliperidone and paliperidone palmitate.
- Mezofy has no DailyMed label (0 search results). FDA's label (accessdata, NDA 211448 s001) names it "MEZOFY (aripiprazole) oral film"; its UNII was read from another aripiprazole film label (OPIPZA).
- The only Enjuvia label on DailyMed is a 2010 repackager listing.
- The WHI 2002 PubMed record carries no registry number.
- "Vivelle" (not Dot) is found only as a 2012 repackager label titled "Vivelle Dot".
