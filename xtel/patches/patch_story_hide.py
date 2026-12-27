import pathlib, re
D = [x for x in pathlib.Path('TMessagesProj/src/main/java').rglob('DialogsActivity.java') if 'ui/DialogsActivity.java' in str(x)]
if D:
    f = D[0]; t = f.read_text(); o = t
    t, n1 = re.subn(r'\bhasStories\s*=\s*newVisibility\s*;', 'hasStories = false;', t)
    t, n2 = re.subn(r'dialogStoriesCell\.setVisibility\([^;]*\);', 'dialogStoriesCell.setVisibility(View.GONE);', t)
    if n1 == 0 and n2 == 0: print('STORY_HIDE_NOANCHOR')
    elif t != o: f.write_text(t); print('STORY_HIDE', n1, n2)
    else: print('STORY_HIDE_NOCHANGE', n1, n2)
else: print('STORY_HIDE_NOFILE')
