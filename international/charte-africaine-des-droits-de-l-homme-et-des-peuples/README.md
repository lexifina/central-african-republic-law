# Charte africaine des droits de l'homme et des peuples

Reference text: an international instrument named by the Constitution (Préambule de la Constitution du 30 août 2023 : « Réaffirmant son attachement à la Charte africaine des droits de l'homme et des peuples du 27 juin 1981 »). It is not this state's own
legislation; it is held here because the Constitution relies on it.

- Instrument: Organisation of African Unity (now African Union); adopted at Nairobi on 27 June 1981, in force 21 October 1986.
- Text: the French text published by the African Commission on Human and Peoples' Rights (achpr.au.int), the treaty body the Charter establishes,
  <https://achpr.au.int/fr/charter/charte-africaine-des-droits-de-lhomme-et-des-peuples>, retrieved 2026-12-10; sha256 of the page `e3db71f6b0cfac01913c57da2e6613fd504f422a6e9e17db28f2793d89d30c62`.
- Files: `preamble.md`, `art-001.md` to `art-068.md` (one per article, one paragraph per
  line of the source), `closing.md` where the text has a closing clause, and `structure.md` (the part and chapter
  headings, each with the article it precedes). Every line written was checked against the page (162/162).
- Reproduce: `python -X utf8 tools/constitution/intl_texts.py achpr fr --repo .`
