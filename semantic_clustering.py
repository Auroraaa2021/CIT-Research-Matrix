"""Cluster CIT keywords and match proposed areas to self-reported expertise.
Run: python semantic_clustering.py --input data.json --output-dir semantic_output
"""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from sklearn.cluster import AgglomerativeClustering


def load_data(path):
    professors = json.loads(path.read_text(encoding='utf-8-sig'))
    if not isinstance(professors, list):
        raise ValueError('Expected a JSON array of professor records.')
    seen = set()
    for p in professors:
        name = p['name']
        if name in seen:
            raise ValueError(f'Duplicate professor name: {name}')
        seen.add(name)
        for field in ('research_keywords', 'potential_research_areas'):
            terms = p[field]
            if not isinstance(terms, list) or not all(isinstance(t, str) for t in terms):
                raise ValueError(f'{name}: {field} must be an array of strings')
            p[field] = list(dict.fromkeys(t.strip() for t in terms if t.strip()))
    return professors


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def write_csv(path, rows, fields):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def analyse(professors, model, distance_threshold, similarity_threshold, top_k):
    by_name = {p['name']: p for p in professors}
    keyword_owners, area_owners = defaultdict(set), defaultdict(set)
    for p in professors:
        for k in p['research_keywords']:
            keyword_owners[k].add(p['name'])
        for a in p['potential_research_areas']:
            area_owners[a].add(p['name'])
    keywords = sorted(keyword_owners)
    areas = sorted(area_owners)
    if not keywords:
        raise ValueError('No research keywords in input.')

    # Encode each distinct term once, using the same model for both sets.
    terms = sorted(set(keywords) | set(areas))
    vectors = np.asarray(model.encode(terms, normalize_embeddings=True, show_progress_bar=True))
    lookup = dict(zip(terms, vectors))
    ke = np.stack([lookup[k] for k in keywords])
    similarity = np.clip(ke @ ke.T, -1, 1)
    labels = (AgglomerativeClustering(n_clusters=None, distance_threshold=distance_threshold,
              metric='cosine', linkage='average').fit_predict(ke)
              if len(keywords) > 1 else np.zeros(1, dtype=int))
    members = defaultdict(list)
    for i, label in enumerate(labels):
        members[int(label)].append(i)
    clusters, cluster_review, cluster_for = [], [], {}
    # Deterministic ordering for a fixed input/model/threshold.
    ordered = sorted(members.values(), key=lambda ids: (-len(ids), keywords[ids[0]]))
    for n, ids in enumerate(ordered, 1):
        cid = f'C{n:03d}'
        representative = keywords[ids[int(np.argmax(similarity[np.ix_(ids, ids)].mean(axis=1)))]]
        ks = [keywords[i] for i in ids]
        owners = sorted(set().union(*(keyword_owners[k] for k in ks)))
        clusters.append({'cluster_id': cid, 'name': representative, 'keywords': ks,
                         'professors': owners, 'keyword_count': len(ks),
                         'professor_count': len(owners), 'review_status': 'pending'})
        for k in ks:
            cluster_for[k] = cid
            cluster_review.append({'cluster_id': cid, 'proposed_cluster_name': representative,
                                   'keyword': k, 'professors': '; '.join(sorted(keyword_owners[k])),
                                   'review_status': 'pending'})

    topics, match_review = [], []
    for area in areas:
        scores = np.clip(ke @ lookup[area], -1, 1)
        exact = [i for i, k in enumerate(keywords) if k.casefold() == area.casefold()]
        ranked = sorted(range(len(keywords)), key=lambda i: (-float(scores[i]), keywords[i]))
        semantic = [i for i in ranked if i not in exact and scores[i] >= similarity_threshold][:top_k]
        matches = defaultdict(list)
        related_keywords = []
        for i in exact + semantic:
            k = keywords[i]
            entry = {'keyword': k, 'similarity': round(float(scores[i]), 4),
                     'match_type': 'exact' if i in exact else 'semantic', 'cluster_id': cluster_for[k]}
            related_keywords.append(entry)
            for name in sorted(keyword_owners[k]):
                matches[name].append(entry)
                match_review.append({'area': area, 'professor': name, 'keyword': k,
                                     'similarity': entry['similarity'], 'match_type': entry['match_type'],
                                     'review_status': 'pending'})
        proposers = sorted(area_owners[area])
        related = []
        # Include explicit proposers even if none of their keywords match.
        for name in sorted(set(proposers) | set(matches)):
            p = by_name[name]
            evidence = matches[name]
            exact_match = any(e['match_type'] == 'exact' for e in evidence)
            related.append({'name': name, 'dept': p.get('dept', ''),
                            'research_group': p.get('research_group', []),
                            'is_proposer': name in proposers,
                            'has_exact_keyword_match': exact_match,
                            'score': max((e['similarity'] for e in evidence), default=None),
                            'matched_keywords': evidence})
        related.sort(key=lambda p: (not p['is_proposer'], not p['has_exact_keyword_match'],
                                    -(p['score'] if p['score'] is not None else -2), p['name']))
        # Count reported group associations separately for each evidence type.
        groups = defaultdict(lambda: {'proposer': set(), 'exact': set(), 'semantic_only': set()})
        for p in related:
            category = 'exact' if p['has_exact_keyword_match'] else 'semantic_only'
            for g in p['research_group']:
                group = (g['group_name'], g['group_dept'])
                if p['is_proposer']:
                    groups[group]['proposer'].add(p['name'])
                if p['matched_keywords']:
                    groups[group][category].add(p['name'])
        topics.append({'name': area, 'explicit_proposers': proposers,
                       'related_keywords': related_keywords, 'related_professors': related,
                       'related_groups': [{'group_name': g[0], 'group_dept': g[1],
                                           'proposer_count': len(v['proposer']),
                                           'exact_match_count': len(v['exact']),
                                           'semantic_only_count': len(v['semantic_only'])}
                                          for g, v in sorted(groups.items())],
                       'review_status': 'pending'})
    return clusters, topics, cluster_review, match_review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=Path('data.json'))
    parser.add_argument('--output-dir', type=Path, default=Path('semantic_output'))
    parser.add_argument('--model', default='sentence-transformers/all-mpnet-base-v2')
    parser.add_argument('--distance-threshold', type=float, default=0.35)
    parser.add_argument('--similarity-threshold', type=float, default=0.50)
    parser.add_argument('--top-k', type=int, default=15, help='Maximum semantic keywords per area; exact matches are always retained')
    args = parser.parse_args()
    if not 0 < args.distance_threshold <= 2 or not -1 <= args.similarity_threshold <= 1 or args.top_k < 0:
        parser.error('Invalid threshold or top-k')
    professors = load_data(args.input)
    print(f"Professors: {len(professors)}")
    print(f"Unique keywords: {len({k for p in professors for k in p['research_keywords']})}")
    print(f"Potential research areas: {len({a for p in professors for a in p['potential_research_areas']})}")
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(args.model, token=False)
    clusters, topics, cr, mr = analyse(professors, model, args.distance_threshold, args.similarity_threshold, args.top_k)
    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    save_json(out / 'research_clusters.json', clusters)
    save_json(out / 'research_topics.json', topics)
    write_csv(out / 'cluster_review.csv', cr, ['cluster_id','proposed_cluster_name','keyword','professors','review_status'])
    write_csv(out / 'topic_match_review.csv', mr, ['area','professor','keyword','similarity','match_type','review_status'])
    save_json(out / 'analysis_metadata.json', {'model': args.model, 'distance_threshold': args.distance_threshold,
               'similarity_threshold': args.similarity_threshold, 'top_k': args.top_k,
               'professor_count': len(professors), 'cluster_count': len(clusters), 'topic_count': len(topics),
               'singleton_clusters': sum(c['keyword_count']==1 for c in clusters), 'review_status': 'pending'})
    print(f'Generated {len(clusters)} clusters and {len(topics)} topics in {out}')
    print('Semantic links are candidates for review, not confirmed interests or collaborations.')


if __name__ == '__main__':
    main()
