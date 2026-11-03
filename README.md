# DATASCI 266 — Query answerability kickoff

Ben Wang and Curtis Chau

## Start here

This package prepares data for the **supervised part** of the proposal: comparing TF-IDF + logistic regression with Sentence-BERT + logistic regression using query text alone.

**Working target:** Can a model predict whether human annotators could answer a query from the supplied Bing passages? This is a proxy for retrieval success in this historical dataset, not a general claim about query quality or modern search performance. Confirm this framing together before modeling. The proposal's clustering hypothesis and ranking metrics describe different tasks and need revision or a separate experiment.

## Data ready to use

- `data/train.csv`, `data/validation.csv`, `data/test.csv`: fixed stratified 80/10/10 splits (seed 42).
- `reports/cleaning_report.json`: actual counts, exclusions, label balance, overlap checks and SHA-256 hashes.
- Source: **MS MARCO Q&A v2.1 official development file**, processed in full. This is a starter dataset, not the full official training set, and our test split is not the official benchmark test.

The label is **1** when the human `answers` field contains a substantive answer and **0** when all answers explicitly say `No Answer Present.` Empty/missing answers are excluded, never assumed negative. Mixed answer/sentinel records are excluded. Passage selection flags are checked for disagreements but do not define the target: unselected does not necessarily mean irrelevant.

## Cleaning decisions

Normalize Unicode to NFC, replace control characters with spaces and collapse whitespace. Preserve original query text alongside cleaned text. Keep punctuation, casing, stop words and word order; do not stem or aggressively rewrite queries. Collapse duplicate queries using a case-insensitive normalized key; exclude entire duplicate groups with inconsistent labels. Exclude duplicate IDs. Stratify by label only after deduplication. Verify no normalized query crosses split boundaries.

This guards exact normalized duplicates, not paraphrases or all semantic near-duplicates. No language detector, PII detector or human relabeling has been applied. Source query types come from a classifier, not human topic labels.

## Modeling contract for both teammates

Use **only `query` as the model input** and `label` as the target. `query_type` and `word_count` are for evaluation slices. Never use answer text, passage selections, source metadata or IDs as predictive features. Fit TF-IDF and all learned preprocessing on train only. Tune models and decision thresholds on validation; keep test untouched until choices are fixed. Use the identical splits for all methods. Report precision, recall, F1, ROC-AUC and PR-AUC, and compare against a majority-class baseline.

MRR/NDCG are not appropriate for these query-level binary predictions. They require a separate query–passage ranking setup. Clustering may be exploratory, but these binary labels are not topic cluster ground truth.

## Reproduce (Python 3.10+; standard library only)

From the project folder:

```sh
python3 scripts/download_data.py
python3 scripts/clean_data.py --source data/raw/dev_v2.1.json.gz --output .
```

The raw download is about 138 MB compressed; parsing needs additional memory. Download requires internet. Compare generated hashes with the report. No model has been trained in this kickoff.

## Suggested next work

1. Agree on answerability framing and update the proposal's title/hypothesis/metrics.
2. Ben: fit TF-IDF + logistic regression and a majority baseline.
3. Curtis: compute Sentence-BERT embeddings, fit logistic regression on the same splits.
4. Together: inspect errors and evaluate slices by query length and query type.
5. Expand with official training data if needed; deduplicate globally against held-out queries before modeling. A pretrained encoder may have seen MS MARCO during pretraining; record the encoder's provenance and disclose possible contamination.

These are suggested assignments, not commitments made on either teammate's behalf.

## Sources and usage

- https://github.com/microsoft/MSMARCO-Question-Answering
- https://microsoft.github.io/msmarco/
- https://msmarco.z22.web.core.windows.net/msmarco/dev_v2.1.json.gz
- Bajaj et al. (2016), MS MARCO: A Human Generated MAchine Reading COmprehension Dataset, https://arxiv.org/abs/1611.09268

MS MARCO is supplied for non-commercial research under the dataset's own terms. This package does not relicense the dataset. Keep the team repository private and retain source attribution. The raw archive is excluded from the handoff; the cleaned query files are included for the team.
