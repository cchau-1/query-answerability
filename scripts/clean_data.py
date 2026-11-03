"""Build a query-only answerability starter set from official MS MARCO Q&A JSON."""
import argparse, collections, csv, gzip, hashlib, json, random, re, unicodedata
from pathlib import Path


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024*1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize(text):
    # Keep punctuation, stop words and word order for semantic models.
    text = unicodedata.normalize('NFC', text)
    text = ''.join(c if not unicodedata.category(c).startswith('C') else ' ' for c in text)
    return re.sub(r'\s+', ' ', text).strip()


def build(source, output):
    output = Path(output)
    (output / 'data').mkdir(parents=True, exist_ok=True)
    (output / 'reports').mkdir(exist_ok=True)
    with gzip.open(source, 'rt', encoding='utf-8') as f:
        raw = json.load(f)
    required = ['query', 'query_id', 'answers', 'passages', 'query_type']
    if not all(isinstance(raw.get(k), dict) for k in required):
        raise ValueError('Expected official column-oriented Q&A v2.1 JSON')
    counts = collections.Counter()
    groups = collections.defaultdict(list)
    for key, original in raw['query'].items():
        counts['input_rows'] += 1
        if not isinstance(original, str):
            counts['invalid_query'] += 1; continue
        query = normalize(original)
        if not query:
            counts['empty_query'] += 1; continue
        answers = raw['answers'].get(key)
        if not isinstance(answers, list) or not answers or not all(isinstance(a, str) and a.strip() for a in answers):
            counts['missing_or_invalid_answers'] += 1; continue
        flags = [normalize(a).casefold().rstrip('.') == 'no answer present' for a in answers]
        if any(flags) and not all(flags):
            counts['mixed_answer_labels'] += 1; continue
        label = int(not all(flags))
        qid = raw['query_id'].get(key)
        if qid is None:
            counts['missing_query_id'] += 1; continue
        selected = any(p.get('is_selected') == 1 for p in raw['passages'].get(key, []))
        if selected != bool(label):
            counts['answer_vs_selected_disagreement'] += 1
        row = dict(query_id=str(qid), query_original=original, query=query,
                   query_type=raw['query_type'].get(key, 'UNKNOWN'),
                   label=label, word_count=len(query.split()), source_split='official_dev')
        groups[query.casefold()].append(row)
    rows = []
    for group in groups.values():
        if len({r['label'] for r in group}) > 1:
            counts['conflicting_duplicate_rows_removed'] += len(group); continue
        counts['consistent_duplicate_rows_removed'] += len(group)-1
        rows.append(sorted(group, key=lambda r:r['query_id'])[0])
    ids = collections.Counter(r['query_id'] for r in rows)
    rows = [r for r in rows if ids[r['query_id']] == 1]
    counts['duplicate_id_rows_removed'] = sum(n for n in ids.values() if n > 1)
    splits = {s:[] for s in ['train','validation','test']}
    for label in [0,1]:
        bucket = sorted([r for r in rows if r['label'] == label], key=lambda r:r['query_id'])
        random.Random(42 + label).shuffle(bucket)
        a, b = int(len(bucket)*.8), int(len(bucket)*.9)
        for name, part in zip(splits, [bucket[:a],bucket[a:b],bucket[b:]]):
            splits[name].extend(part)
    fields = ['query_id','query_original','query','query_type','label','word_count','source_split']
    for name, part in splits.items():
        random.Random(42).shuffle(part)
        with (output/'data'/f'{name}.csv').open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(part)
    sets = [{r['query'].casefold() for r in part} for part in splits.values()]
    assert all(not sets[i]&sets[j] for i in range(3) for j in range(i))
    assert sum(len(p) for p in splits.values()) == len(rows)
    assert counts['input_rows'] - sum(counts[k] for k in ['invalid_query','empty_query','missing_or_invalid_answers','mixed_answer_labels','missing_query_id','conflicting_duplicate_rows_removed','consistent_duplicate_rows_removed','duplicate_id_rows_removed']) == len(rows)
    report = dict(source_url='https://msmarco.z22.web.core.windows.net/msmarco/dev_v2.1.json.gz',
        source_sha256=file_sha256(source),
        scope='All labeled rows in official Q&A development source; NOT full official training corpus',
        seed=42,counts=dict(counts),retained_rows=len(rows),
        splits={s:dict(rows=len(p),labels=dict(collections.Counter(r['label'] for r in p))) for s,p in splits.items()},
        query_overlap_between_splits=0,
        output_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((output/'data').glob('*.csv'))})
    (output/'reports'/'cleaning_report.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',required=True);parser.add_argument('--output',default='.')
    args=parser.parse_args();build(args.source,args.output)
