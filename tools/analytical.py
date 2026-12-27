"""Build the correction-linked analytical tables from the pinned public archive."""
import csv
import gzip
import io
import json
from pathlib import Path
from common import digest

REVISION = '20261228-linked'
EXPECTED = {'core_ug': 34518, 'core_uM': 37785, 'conditions_summary_ug': 36404,
            'conditions_summary_uM': 39788}


def analytical_tables(data, out, manifest):
    relative = Path('static') / 'comparison' / REVISION
    target = out / relative
    with (target / 'correction_map.tsv').open(encoding='utf-8') as f:
        pairs = {r['correction_id']: r['retained_id'] for r in csv.DictReader(f, delimiter='\t')}
    assert pairs == {f'A4202-P{i}': f'A4196-P{i}' for i in range(1, 16)}
    entries = {}
    for key, count in EXPECTED.items():
        original = manifest['downloads'][key]
        path = data / original['path']
        assert digest(path) == original['sha256']
        name = f'tiger_{key}_linked.csv.gz'
        destination = target / name
        kept = set()
        dropped = []
        rows = 0
        with gzip.open(path, 'rt', encoding='utf-8-sig', newline='') as src, destination.open('wb') as file:
            with gzip.GzipFile(filename='', mode='wb', fileobj=file, compresslevel=6, mtime=0) as zipped:
                with io.TextIOWrapper(zipped, encoding='utf-8-sig', newline='') as output:
                    reader = csv.reader(src)
                    writer = csv.writer(output)
                    header = next(reader)
                    index = header.index('APEXD_pep_id')
                    writer.writerow(header)
                    for row in reader:
                        assert len(row) == len(header)
                        peptide = row[index]
                        if peptide in pairs:
                            dropped.append(peptide)
                            continue
                        writer.writerow(row)
                        kept.add(peptide)
                        rows += 1
        assert sorted(dropped) == sorted(pairs) and set(pairs.values()) <= kept
        assert rows == count == original['rows'] - len(pairs)
        assert len(kept) == EXPECTED['core_' + original['unit']]
        entries[key] = dict(path=(relative / name).as_posix(), rows=rows,
                            sha256=digest(destination), source_sha256=original['sha256'])
    (target / 'analytical_manifest.json').write_text(json.dumps({
        'source_release': manifest['release_id'], 'revision': REVISION,
        'rule': 'Exclude correction IDs from the two core and two condition tables. Retain original-article rows verbatim.',
        'mapping_sha256': digest(target / 'correction_map.tsv'), 'files': entries
    }, indent=2) + '\n')
    return entries
