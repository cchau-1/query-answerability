# CSV schema

| Column | Meaning | Use |
|---|---|---|
| query_id | Original MS MARCO query ID, stored as text | Tracking only |
| query_original | Unmodified source query | Audit only |
| query | Minimally normalized query text | Model input |
| query_type | Source classifier's broad question type | Evaluation slices |
| label | 1 = human answer available; 0 = explicit No Answer Present | Target |
| word_count | Whitespace-delimited token count after normalization | Evaluation slices |
| source_split | official_dev for every row in this kickoff | Provenance only |

CSV files are UTF-8 with a header. Query IDs need not be consecutive. The three output split names refer to this project's custom split, not the official MS MARCO benchmark partitions.
