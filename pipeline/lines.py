from pathlib import Path
import subprocess,concurrent.futures,json
out=Path(__file__).resolve().parents[1]/'private'
def get(j):
    url=f'https://api.quran.com/api/v4/verses/by_juz/{j}?words=true&per_page=1000'
    response=json.loads(subprocess.check_output(['curl.exe','-fsSL','--retry','3',url]))
    assert response['pagination']['next_page'] is None
    return {v['verse_key']:[v['page_number'],[[w['line_number'],w['char_type_name']] for w in v['words']]] for v in response['verses']}
lines={}
with concurrent.futures.ThreadPoolExecutor(3) as pool:
    for group in pool.map(get,range(1,31)): lines.update(group)
assert len(lines)==6236
(out/'lines.json').write_text(json.dumps(lines))
