"""Check the published comparison's set identities, scopes and evidence totals."""
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
data=root/'frontend/static/comparison/20261228-linked'
j=json.loads((data/'comparison.json').read_text())
assert j['status']=='COMPLETE'
assert j['snapshot_date']=='2026-11-04'
assert j['audit_revision_date']=='2026-12-28'
assert j['version']=='TIGER-COMPARISON-20261228-LINKED'
collection_sizes={r['label']:r['sequences'] for r in j['collections']}
for scope,s in j['scopes'].items():
 assert s['shared']+s['unmatched']==s['total']
 rows=s['upset']['intersections'];bits=[r['membership'] for r in rows]
 assert len(set(bits))==len(bits)==15
 assert all(len(b)==4 and set(b)<={'0','1'} and b!='0000' for b in bits)
 assert sum(r['count'] for r in rows if r['membership'][0]=='1')==s['total']
 assert next(r['count'] for r in rows if r['membership']=='1000')==s['unmatched']
 for i,db in enumerate(['DRAMP 5.0','DBAASP v4','dbAMP 3.0'],1):
  assert sum(r['count'] for r in rows if r['membership'][i]=='1')==collection_sizes[db]
  overlap=s['by_database'][i-1]
  assert overlap['shared']==sum(r['count'] for r in rows if r['membership'][0]==r['membership'][i]=='1')
  assert overlap['shared']+overlap['unmatched']==s['total']
assert sum(r['links'] for r in j['species_host_links'])==j['tiger_stages'][1]['links']==19888
assert len({(r['species'],r['host']) for r in j['species_host_links']})==len(j['species_host_links'])
stages=j['tiger_stages'];assert all(a['entities']>=b['entities'] for a,b in zip(stages,stages[1:]))
assert j['evidence'][0]['count']==19948
assert [r['entities'] for r in stages]==[19948,3023,2589,1775]
assert [r['links'] for r in stages]==[None,19888,16369,10801]
assert j['measurement_audit']['downloaded_entries']==14221
for key in ['common_scope_native_unit_pairs','common_scope_paired_native_entries','common_scope_exact_pairs','common_scope_exact_paired_native_entries']:assert j['measurement_audit'][key]>0
assert j['measurement_audit']['common_scope_exact_pairs']<=j['measurement_audit']['common_scope_native_unit_pairs']
for scope,row in j['pair_key_coverage']['coverage'].items():
 assert row['TIGER']==row['TIGER_only']+row['shared']
 assert row['DBAASP']==row['DBAASP_only']+row['shared']
sources={r['database']:r for r in j['source_records']}
assert len(sources)==len(j['source_records'])==5
for row in j['collections']:
 assert row['records']==sources[row['label']]['native_entries']
assert sources['TIGER linked collection']['activity_count']==346065
assert sources['TIGER linked collection']['toxicity_count']==36210
assert sources['TIGER linked core']['activity_count']==312975
assert sources['TIGER linked core']['toxicity_count']==32242
assert sources['DBAASP v4']['activity_count']==197338
assert sources['DBAASP v4']['toxicity_count']==23692
assert sources['DRAMP 5.0']['activity_unit'].startswith('entries')
assert sources['dbAMP 3.0']['toxicity_unit'].startswith('entries')
relations=j['native_relations']['rows']
assert len(relations)==4
expected={'TIGER':(50977,220160,31446),'DRAMP':(32296,16144,9671),'DBAASP':(25542,134282,28400),'dbAMP':(35600,70106,4143)}
for row in relations:
 assert (row['native_entries'],row['peptide_bacterial_target_relations'],row['peptide_host_toxicity_relations'])==expected[row['key']]
 assert row['named_strain_relations']+row['species_only_relations']==row['peptide_bacterial_target_relations']
 assert row['mammalian_cell_relations']+row['mammalian_erythrocyte_relations']==row['peptide_host_toxicity_relations']
assert 'harmonized' not in j
assert j['historical_quantitative_analysis']['status']=='UNDER_REVIEW'
refs=j['bibliography'];assert len(refs['rows'])==4
for row in refs['rows']:
 assert row['source_identities']==sum(row['reference_types'].values())
 if row['database']!='TIGER AMP Database':
  assert row['source_identities']==row['matched']+row['unmatched']+row['needs_review']
  assert row['unmatched_articles_preprints']<=row['unmatched']
 else:assert row['source_identities']==7609 and row['matched'] is None
assert refs['unmatched_unique_articles_preprints']==4859 and refs['unmatched_unique_patents']==541
assert next(r for r in refs['rows'] if r['database']=='DRAMP 5.0')['separate_registry_ids']==109
assert collection_sizes=={'TIGER linked collection':21873,'TIGER linked core':15788,'DRAMP 5.0':25274,'DBAASP v4':17317,'dbAMP 3.0':32871}
assert j['scopes']['core']['unmatched']==5075
assert j['source_quality']['source_safety_rows_with_operator_in_unit']==258
import csv
for filename,json_rows in [('source_record_counts.tsv',j['source_records']),('comparison_counts.tsv',j['collections'])]:
 with (data/filename).open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
 assert rows==[{k:str(v) for k,v in row.items()} for row in json_rows],filename
with (data/'native_partner_relations.tsv').open() as f:
 for r,expected_row in zip(csv.DictReader(f,delimiter='\t'),relations):
  assert all(str(expected_row[k])==v for k,v in r.items())
with (data/'source_reference_coverage.tsv').open() as f:
 rows=list(csv.DictReader(f,delimiter='\t'));assert len(rows)==4
 for r,e in zip(rows,refs['rows']):
  assert r['database']==e['database'] and int(r['source_identities'])==e['source_identities']
  assert all(int(r[k])==v for k,v in e['reference_types'].items())
  assert all(r[k]==(str(e[k]) if e[k] is not None else '') for k in ['matched','unmatched','needs_review'])
with (data/'sequence_intersections.tsv').open() as f:
 rows=list(csv.DictReader(f,delimiter='\t'));assert len(rows)==45
 for row in rows:
  expected_row=next(r for r in j['scopes'][row['scope']]['upset']['intersections'] if r['membership']==row['membership'])
  assert int(row['count'])==expected_row['count']
for name in ['TIGER_Partner_Relations','Figure_2_comparison','Figure_3_evidence','Figure_S2_measurement_audit','Figure_S3_pair_coverage','TIGER_Native_Evidence_Coverage']:
 assert (data/(name+'.pdf')).read_bytes().startswith(b'%PDF')
 assert '<svg' in (data/(name+'.svg')).read_text()
assert (data/'TIGER_Relationship_Comparison_Table.pdf').read_bytes().startswith(b'%PDF')
presentation=json.loads((root/'frontend/presentation.json').read_text())
assert presentation['archive_relations']==relations[0]
assert presentation['collection']['activity_relations']==142265
assert presentation['collection']['toxicity_relations']==4530
print('PASS: current relations, 45 sequence intersections, reference types, retained core evidence, matching downloads and figures.')
