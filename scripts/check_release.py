"""Offline release check. Run in the repository after regeneration."""
from pathlib import Path
import csv,hashlib,ipaddress,re,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
manifest=root/'MANIFEST.sha256'
files={}
for line in manifest.read_text(encoding='utf8').splitlines():
    sha,name=line.split('  ',1)
    assert name not in files and re.fullmatch('[a-f0-9]{64}',sha)
    path=(root/name).resolve()
    assert root in path.parents and path.is_file() and not (root/name).is_symlink()
    content=path.read_bytes()
    assert hashlib.sha256(content).hexdigest()==sha,name
    assert path.suffix in ('.md','.csv','.svg','.py','.mjs') or name in ('.gitignore','LICENSE','LICENSE-MIT')
    text=content.decode('utf8')
    assert '\x00' not in text and '\ufffd' not in text,name
    files[name]=text
for name,text in files.items():
    if name.endswith('.md'):
        for link in re.findall(r'\]\(([^)]+)\)',text):
            if link.startswith('https://'):continue
            dest=(root/name).parent/link.split('#')[0]
            dest=dest.resolve().relative_to(root).as_posix()
            assert dest in files or dest=='MANIFEST.sha256',(name,link)
    if name.endswith('.svg'):
        elem=ET.fromstring(text)
        assert elem.tag.endswith('svg') and len(list(elem))>5
        for child in elem.iter():
            assert child.tag.split('}')[-1] in ('svg','text','path','polyline','title','rect')
            assert not any(k.lower().startswith('on') or 'href' in k.lower() for k in child.attrib)
    if name.endswith('.py'):compile(text,name,'exec')
    if name.endswith('.csv'):
        rows=csv.reader(text.splitlines())
        keys=next(rows)
        assert len(set(keys))==len(keys)
        for row in rows:
            assert len(row)==len(keys),name
            for v in row:
                assert not v.startswith(('=','@','+','\t')),name
                if v.startswith('-'):float(v)
                assert len(v)<128,name
def csvrows(name):return list(csv.DictReader(files[name].splitlines()))
numbers={(r['case'],r['metric']):float(r['mean']) for r in csvrows('figures/statistics.csv')}
for key,value in {'B':.43171,'C':.33227,'D+':.26272,'E+':.02128,'F+':.02412,'J+':.02267,'I+':.03007}.items():
    assert abs(numbers[key,'cpu']-value)<.000011,key
assert len(csvrows('data/controller.csv'))==36
assert len(csvrows('figures/throughput.csv'))==6
assert len(csvrows('data/gpu-crosscheck.csv'))==4
print('Verified',len(files),'manifest entries, local links, charts, Python syntax and reference measurements.')
