"""half-size, caption-free copy of story.json for quick checking -> preview/.review/qa_story.json"""
import json
s = json.load(open('stories/11_call_tomorrow/story.json'))
s.update(id='11_qa', frame=[540, 960], captions=[])
json.dump(s, open('preview/.review/qa_story.json', 'w'))
