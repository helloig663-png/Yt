"""half-size, caption-free copy of story.json for quick checking -> preview/.review/qa12.json"""
import json, os
os.makedirs('preview/.review', exist_ok=True)
s = json.load(open('stories/12_birthday_song/story.json'))
s.update(id='12_qa', frame=[405, 720], captions=[])
s['look'] = dict(s['look'], shadow=1024)
json.dump(s, open('preview/.review/qa12.json', 'w'))
