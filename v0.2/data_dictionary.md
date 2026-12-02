# DAID data dictionary

## disclosures

| column | description |
|---|---|
| `pmcid` | PubMed Central ID of the article (current rendition in the snapshot) |
| `pmid` | PubMed ID (manifest, else PubMed by PMCID) |
| `doi` | DOI from the article's JATS front matter |
| `source` | corpus: pmc_oa (PMC Open Access subset) or author_ms (PMC author manuscripts) |
| `subset` | PMC-OA license partition: oa_comm / oa_noncomm / oa_other |
| `license` | per-article license from the PMC manifest |
| `year` | publication year (JATS → PubMed → OpenAlex → citation string; see year_source) |
| `year_source` | which source supplied `year` |
| `journal_id` | canonical journal key: NLM unique ID, else ISSN-L |
| `journal_name` | journal title (NLM Catalog → PubMed → JATS → OpenAlex) |
| `publisher` | publisher (JATS publisher-name → OpenAlex host organization) |
| `publisher_group` | publisher counted with its imprints and the publishers it owned by 2025 (daid.viz.publishers; manuscript Figure 3 and Table S15); the printed name where the publisher is not one of the groups |
| `article_kind` | research / review / editorial_letter / other (PubMed publication types, iCite, JATS) |
| `domain` | OpenAlex domain of the primary topic |
| `field` | OpenAlex field of the primary topic |
| `countries` | author countries (OpenAlex ISO alpha-2), else JATS affiliation countries as written |
| `first_author_country` | first author's country (OpenAlex) |
| `is_primary` | false for the author-manuscript copy of a work also in PMC-OA (same PMID/DOI) |
| `is_retracted_any` | retracted per manifest, OpenAlex, or Retraction Watch |
| `polarity` | used = discloses GenAI use, stated or (if nothing is stated or denied) implied ('After using this tool/service, the authors reviewed …'); not_used = declares no use; mixed = a use AND a global non-use statement (often inconsistent); unclear = AI-statement section without a classifiable sentence |
| `discloses_use` | at least one use statement |
| `declares_no_use` | at least one global non-use statement (or only use-limitations) |
| `has_use_limitation` | a use statement plus a task-restricted negation ('not used for data analysis') |
| `primary_location` | dedicated (AI statement section) > declarations (ack, COI, funding, …) > body > front > float |
| `disclosure_locations` | all section classes holding a disclosure statement |
| `disclosure_location_groups` | all location groups holding a disclosure statement |
| `has_ai_section` | the article has a dedicated AI-statement section (JATS sec-type, heading or label) |
| `tools_used` | vocabulary ids of tools named in use statements (affirmative clauses only) |
| `models_used` | specific models named as a tool's version/qualifier (e.g. ChatGPT-4o → gpt4o) |
| `tools_not_used` | tools named in non-use statements |
| `tools_research` | tools used as research instruments (outside declarations) |
| `tasks` | use-type categories (language_editing, writing_drafting, image_generation, coding, …); those outside writing are read from affirmative clauses (data_analysis is unreliable: 17 of 25 read were right) |
| `templates` | publisher template phrasings matched (frontiers, elsevier, mdpi, …) |
| `responsibility` | authors state they take responsibility for the content |
| `oversight` | authors state they reviewed / verified the AI output |
| `prompts_disclosed` | authors point to the prompts they used |
| `has_research_use` | GenAI used as a research instrument somewhere in the article |
| `is_about_genai` | title / keywords / abstract mention GenAI (the article studies GenAI) |
| `n_disclosure_statements` | number of disclosure sentences |
| `n_anachronistic` | GenAI mentions of tools released after the publication year (precision control) |
| `primary_statement` | the most informative disclosure sentence (redacted unless the license permits) |
| `disclosure_text` | all disclosure sentences, joined (redacted unless the license permits) |
| `text_shareable` | whether statement text is included (license permits redistribution of excerpts) |
| `has_research_support` | thanks for API credits or model access, no task named (recorded, not a disclosure) |
| `ai_field_unanswered` | the AI declaration field is printed but unanswered ('Not declared.'); not a disclosure |
| `review_response_polarity` | polarity of disclosure statements in the authors' response to the reviewers (published peer-review file); reported separately, never the article's own disclosure |
| `review_response_statement` | the most informative such sentence (redacted unless the license permits) |

## statements

| column | description |
|---|---|
| `pmcid` | article |
| `statement_id` | <segment index>:<sentence index> within the article |
| `section_class` | normalized section class of the sentence's segment |
| `location_group` | dedicated / declarations / body / front / float / supplementary / editorial (review_response / sub_article: never the article's own disclosure) |
| `heading` | nearest section heading or leading label |
| `type` | use / non_use / use_limitation / mixed / implied_use / research_use / research_support / mention / declaration_other / boilerplate |
| `polarity` | used / not_used / mixed / implied (sentence level) |
| `scope` | manuscript / research / mixed / unclear (what the use applied to) |
| `signals` | rule signals that fired (template, first_person, use_cue, negation, location:…, …) |
| `terms` | vocabulary ids matched in the sentence |
| `templates` | publisher templates matched |
| `anachronistic` | a matched tool was released after the publication year |
| `text` | the sentence (redacted unless the license permits) |

## facets

| column | description |
|---|---|
| `pmcid` | article |
| `statement_id` | statement |
| `facet` | tool / model / model_string / vendor / task / responsibility / oversight / prompts / extent / date / template / tool_not_used |
| `value` | normalized value |
| `evidence` | exact text span that produced the value (redacted unless the license permits) |

## tools

| column | description |
|---|---|
| `id` | vocabulary id, as used in `tools_used`, `tools_not_used`, `tools_research` and `terms` |
| `name` | name to display |
| `list` | generic (AI named without a product) or tools (a named product or model) |
| `vendor` | company or project behind the tool |
| `kind` | kind of tool (chatbot, writing assistant, image generator, …) |
| `released` | month of public release (used to flag anachronisms) |
| `vocabulary_version` | version of the list of search terms and tool names |
