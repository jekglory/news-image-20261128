# CHECKPOINT — news-image-20261128

Competition: news-image-20261128 — "Sum up 28 November's world news in one image"
Prize: $100, top 50 share (1st $20). Entries close 2026-11-30T00:00:00Z (07:00 WIB 30 Nov).
Result due 2026-12-14T08:00:00Z. Opens 2026-11-28T00:00:00Z.

## News (verified 28 Nov 2026, sources: One Turn day page, BBC/Reuters/AP via it, Economist brief)

- LEAD: blast beside a school in Asadabad, Kunar, Afghanistan — 10 killed,
  ~110 hurt, most children; mining-explosives depot, officials blame carelessness.
- Ukraine: Russia claims 1,246 drones downed overnight (record); Kyiv offers
  Black Sea ceasefire; Ukraine sank a Russian corvette off Libya.
- Taiwan: KMT holds Taipei + New Taipei in local elections; China sent 33
  warplanes, 8 warships around the island.
- Victoria, Australia: Labor loses after 12 years; Jess Wilson first woman to
  win the premiership at an election.
- Spain votes Sunday in snap election; right (PP + Vox) leads polls.
- Gaza: Israeli strike kills 2 MSF guards in Gaza City; IDF confirms.
- Markets: S&P 500 +1.6%, Black Friday online spending $13.1bn (+11%); oil ~$91.
- Numbers: 1,246 drones claimed downed; 110 hurt in Kunar; 123 Mackenzie cult
  deaths ruled (Kenya); $6.3bn North Korea crypto haul.
- Ticker: Houthi missile over Riyadh shot down; Myanmar wedding strike ~20 killed;
  Peru helicopter crash kills 8; Uganda first mRNA Ebola trial; US disables
  ship Pacific Archer in Iran blockade.

## Build (this session)

- main.py written fresh in this session, revised twice via direct edits:
  (1) starburst shrunk to stay inside the lead panel, (2) Taipei headline
  reworded from "TAIWAN VOTES, JETS FLY" to "TAIWAN VOTES AS JETS FLY OVER".
- main.py run twice grader-style (python3 -P -s, PYTHONHASHSEED=0,
  /tmp/n28a + /tmp/n28b): byte-identical, sha256
  2d68d8febc9f003482cb9228340c55902851811714af62f174425f262c4f7d6d
  PNG valid: 1024x1024, 16,679 bytes. Pure stdlib only. Layout visually
  verified: header, Kunar lead (school + blast icon), 6 cards, by-the-numbers
  strip, 2-line ticker, no overlaps, all text fits.
- Repo jekglory/news-image-20261128: created AFTER opening, public, MIT.
- .makefun/owner.json committed (wallet 8rCWeWgLhbrjRJnW3sLDfPBVLR481kFnoGVsghPPCJjG).

## Status

- [ ] Repo created + pushed (commit sha recorded below)
- [ ] Kit downloaded, bundle made, kit check 0 FAIL
- [ ] Submitted, verified live, submission ID + claim code recorded in
      ~/workspace/makefun/submissions-2026-11-13.md ONLY
- [ ] NEVER claim any prize without Adam's permission

## NOTE on thinking_priced (27 Nov precedent)

A subagent's own usage row is written only once its run completes. If the
kit check fails ONLY on thinking_priced (0 usage rows), do NOT submit —
hand back to the parent: parent runs muse.db SELECT for this session's rows,
appends to the usage jsonl, re-bundles and submits.
