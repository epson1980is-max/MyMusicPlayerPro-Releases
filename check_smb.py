"""Install smoke test. All data and the Samba account exist only on this runner."""
import os, re, subprocess, time, xml.etree.ElementTree as ET
package="com.mymusic.player"

def shell(*args):
    return subprocess.check_output(['adb','shell',*map(str,args)], text=True, timeout=18)
def nodes():
    time.sleep(.65)
    for _ in range(4):
        if 'dumped to' in shell('uiautomator','dump','/sdcard/views.xml').lower():
            root=ET.fromstring(shell('cat','/sdcard/views.xml'))
            return [(v.get('text',''),v.get('content-desc',''),v.get('bounds','')) for v in root.iter('node') if v.get('password')!='true']
        time.sleep(1)
    raise RuntimeError('No Android view hierarchy')
def tap(box):
    l,t,r,b=map(int,re.findall(r'\d+',box))
    shell('input','tap',(l+r)//2,(t+b)//2)
def pick(text,tries=5):
    for _ in range(tries):
        items=nodes()
        match=next((v for v in items if v[0].lower()==text.lower()),None)
        if not match:
            match=next((v for v in items if text.lower() in v[0].lower() or text.lower()==v[1].lower()),None)
        if match:
            tap(match[2]);return
    safe=[x[0][:80] for x in items if x[0] and os.environ['FIXTURE_PASS'] not in x[0]][:20]
    raise AssertionError((text,safe))
def key(k):
    shell('input','keyevent','KEYCODE_'+k)
def keyboard_off():
    if 'mInputShown=true' in shell('dumpsys','input_method'):key('BACK')
def open_net():
    shell('am','start','-W','-n',package+'/.MainActivity')
    time.sleep(3)
    for _ in range(10):
        items=nodes()
        wait=next((x for x in items if x[0]=='Wait'),None)
        if wait:tap(wait[2]);continue
        smb=next((x for x in items if x[0]=='SMB'),None)
        if smb:
            tap(smb[2]);return
        close=next((x for x in items if x[0].lower() in ('закрыть','понятно','позже','пропустить','отмена','готово','не сейчас','продолжить')),None)
        if close:tap(close[2])
        else:key('BACK')
    raise AssertionError('Cannot find SMB entry')
open_net()
pick('Добавить подключение')
items=nodes()
assert any(x[0]=='445' for x in items) and any(x[0]=='Порт' for x in items)
print('Verified initial port 445',flush=True)
pick('IP или имя')
shell('input','text','10.0.2.2')
key('TAB')
key('MOVE_END')
for _ in range(4):key('DEL')
shell('input','text','4450')
key('TAB')
shell('input','text','Music')
key('TAB')
shell('input','text','musicfixture')
key('TAB')
shell('input','text',os.environ['FIXTURE_PASS'])
keyboard_off()
pick('Запомнить')
pick('Подключиться')
pick('Folder',7)
print('SMB login on TCP 4450 passed',flush=True)
pick('Поиск в папке')
shell('input','text','Playback')
keyboard_off()
pick('Найти')
pick('PlaybackTest.wav',6)
time.sleep(5)
for check in range(2):
    sessions=shell('dumpsys','media_session')
    assert package in sessions and 'PlaybackTest' in sessions and re.search(r'state=(?:3|PLAYING)',sessions)
    time.sleep(2)
print('Playback from SMB through the main Android media session passed',flush=True)
key('MEDIA_PAUSE')
time.sleep(1)
shell('am','force-stop',package)
open_net()
pick('Подключения')
pick('10.0.2.2:4450 / Music')
pick('Folder',7)
pick('Sub')
assert any('PlaybackTest.wav' in x[0] for x in nodes())
print('Saved custom connection on 4450 reopened after process restart',flush=True)
