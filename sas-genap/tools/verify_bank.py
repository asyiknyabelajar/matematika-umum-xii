from pathlib import Path
from collections import Counter
from fractions import Fraction
import json
root=Path(__file__).resolve().parent.parent
x=json.loads((root/'bank.json').read_text(encoding='utf8'))
qs=x['questions']
assert len(qs)==1000
assert Counter(q['kind'] for q in qs)=={'pg':800,'isian':200}
assert Counter(q['bab'] for q in qs)=={'Kaidah Pencacahan':550,'Peluang':450}
assert Counter(q['difficulty'] for q in qs)=={'mudah':300,'sedang':500,'sulit':200}
assert len(set(q['stem'] for q in qs))==1000
assert len(set(q['id'] for q in qs))==1000
assert Counter(q['kind'] for q in qs if q.get('image'))=={'pg':120,'isian':40}
for q in qs:
    assert q['stem'].strip() and q['explanation'].strip()
    answer=Fraction(q['answer'])
    assert answer>=0
    if q['bab']=='Peluang' and q['topic'] not in ('Frekuensi harapan','Evaluasi frekuensi harapan'):assert answer<=1,q
    if q['kind']=='pg':
        assert len(q['options'])==5 and len(set(q['options']))==5,q['id']
        assert Fraction(q['options'][q['correctIndex']])==answer,q['id']
    if q.get('image'):assert (root/q['image']).is_file(),q['id']
print('OK: 1.000 soal unik, 800 PG, 200 isian, 160 gambar, 5 opsi PG, kunci dan gambar valid.')
