"""Prepare files only. Does not render, commit, change branches or push."""
import argparse, hashlib, pathlib, re, shutil, subprocess
P=pathlib.Path
root=P(__file__).resolve().parents[1]
A=root/'assets'/'approved'
W=P('.github/workflows')
def require(ok,msg):
    if not ok: raise SystemExit(msg)
def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()
def check():
    manifest=(A.parent/'SHA256SUMS').read_text().splitlines()
    for line in manifest:
        digest,name=line.split('  ',1)
        require(hashlib.sha256((A/name).read_bytes()).hexdigest()==digest,name+' changed')
    for p in A.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
    print('Approved assets verified:',len(manifest))
def write(p,s):
    require(not p.exists(),'Already exists: '+str(p))
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(s)
def sections():
    fields=('Hành động, đạo cụ và điều người xem tưởng ban đầu',
            'Điều giấu và dấu hiệu cài sớm',
            'Đường máy, vật mốc và thay đổi quy mô',
            'Khung chạm, khung hé lộ và thời gian giữ',
            'Ẩn ý, cảm xúc và chữ tiếng Anh nếu có',
            'Bằng chứng cần thấy khi QA không tiếng và có nhạc')
    for j,n in enumerate((203,197,209,171,234),1):
        yield f'Cảnh {j} · khung 0–{n-1}',fields
    yield 'Cao trào cảnh 5 · ghi khoảng khung cho từng nhịp',(
        'Hành động nhỏ mở đầu','Dấu hiệu đổi cách hiểu',
        'Mở rộng quy mô và điểm mắt bám theo','Cú hé lộ và nhịp nhạc',
        'Hình kết, thời gian giữ và chuyển tối')
def template(ep):
    return '# '+ep+'\n'+''.join('\n## '+title+'\n\n'+''.join(
        '- '+label+' — TODO\n' for label in labels) for title,labels in sections())
def plan():
    path=P('EPISODE.md')
    require(path.is_file(),'Thiếu EPISODE.md. Chạy init trước.')
    doc=path.read_text()
    blocks=doc.split('\n## ')[1:]
    for title,labels in sections():
        body=next((b for b in blocks if b.split('\n',1)[0]==title),None)
        require(body is not None,'Thiếu mục '+title)
        for label in labels:
            prefix='- '+label+' — '
            require(any(line.startswith(prefix) and line[len(prefix):].strip()
                        and 'TODO' not in line for line in body.splitlines()),title+' / '+label)
    require('TODO' not in doc,'Còn TODO trong kế hoạch')
    print('Đủ mục cho 5 cảnh. Đối chiếu CAMERA.md và trình bày kế hoạch trước khi dựng.')
def make(ep,key):
    files=['design.py','rolling.py','hero.py','focus.py','scale.py','metal.py','full.flac']
    require(not any(P(f).exists() for f in files+['episode.py','audit.py','EPISODE.md']) and not (W/'series-qa.yml').exists(),'Start from a clean skill branch.')
    for name in files:shutil.copyfile(A/name,name)
    write(P('episode.py'),(A/'ep02.py').read_text().split("if __name__==")[0])
    write(P('audit.py'),(A/'audit02.py').read_text().replace('from ep02 import','from episode import'))
    write(P('EPISODE.md'),template(ep))
    s=(A/'ep02-qa.yml').read_text().replace('EP02 Focus Hero',key).replace('qa/ep02-focushero','qa/'+key).replace('audit02.py','audit.py')
    s=s.replace('      - name: Dependencies','''      - name: Check locked audio and character
        run: |
          sha256sum -c <<'LOCK'
          '''+'\n          '.join(hashlib.sha256((A/n).read_bytes()).hexdigest()+'  '+n for n in ['hero.py','full.flac'])+'''
          LOCK
          python3 .agents/skills/focus-series/scripts/series.py plan
      - name: Dependencies''')
    write(W/'series-qa.yml',s)
    print('Complete EPISODE.md and run plan before editing episode.py or audit.py. QA branch: qa/'+key)
def release(ep,key,sha,res):
    require(re.fullmatch('[0-9a-f]{40}',sha or '') and git('rev-parse','HEAD')==sha,'HEAD must equal the reviewed SHA')
    require(not git('status','--porcelain'),'Start with clean working tree')
    require(('qa/'+key+']') in (W/'series-qa.yml').read_text(),'Different QA version')
    require('TODO' not in P('EPISODE.md').read_text(),'Missing brief')
    require(P('episode.py').read_text()!=(A/'ep02.py').read_text().split('if __name__==')[0],'EP02 has not been adapted')
    require(git('ls-remote','origin','refs/heads/motion-'+sha),'No published QA proof')
    dest=key+'-'+str(res)
    require(not git('ls-remote','origin','refs/heads/render/'+dest,'refs/heads/video-'+dest),'Use a new version, never overwrite')
    s=(A/'ep02-export.yml').read_text().replace('c9e04b455366dc4d71ae064d581ed1a17d0070c5',sha)
    s=s.replace('ep02-focushero',dest).replace('EP02 Focus Hero',key).replace('from ep02 import','from episode import').replace('EP02-540',ep+'-'+str(res))
    s=s.replace("git diff --exit-code HEAD^ HEAD -- '*.py' '*.flac'",'''test "$(git diff --name-only HEAD^ HEAD)" = .github/workflows/series-export.yml''')
    if res==1080:
        s=s.replace('540p preview','1080p').replace('540x960','1080x1920').replace('540,960','1080,1920')
    write(W/'series-export.yml',s)
    print('Commit only .github/workflows/series-export.yml on render/'+dest)
    print('https://github.com/18032010thanh-stack/willforce-actions/actions?query=branch%3Arender%2F'+dest)
    print('https://raw.githubusercontent.com/18032010thanh-stack/willforce-actions/video-'+dest+'/'+ep+'-'+str(res)+'.mp4')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('task',choices=['check','init','plan','release'])
    parser.add_argument('ep',nargs='?')
    parser.add_argument('version',nargs='?')
    parser.add_argument('--reviewed')
    parser.add_argument('--size',type=int,choices=[540,1080],default=540)
    a=parser.parse_args()
    check()
    if a.task=='plan':plan()
    elif a.task!='check':
        require(re.fullmatch('EP[0-9]{2,4}',a.ep or '') and int(a.ep[2:])>2 and re.fullmatch('v[1-9][0-9]*',a.version or ''),'Example: EP03 v1')
        key=a.ep.lower()+'-'+a.version
        if a.task=='init':make(a.ep,key)
        else:release(a.ep,key,a.reviewed,a.size)
