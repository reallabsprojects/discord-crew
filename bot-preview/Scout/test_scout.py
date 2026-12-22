import datetime as dt
import unittest
from scout import prepare,TEXT
D=dt.date(2026,12,16)
def item(slug,stars=1,**kw):
    return {'full_name':slug,'stargazers_count':stars,'description':'Example project',**kw}
class ScoutTest(unittest.TestCase):
    def test_nine_languages(self):self.assertEqual(len(prepare([], 'weekly',{},D)),9)
    def test_limit_order(self):
        a=prepare([item(f'owner/proj-{i}',i) for i in range(15)],'monthly',{},D)['fa']['messages']
        self.assertEqual(len(a),2);self.assertEqual(sum(len(x['embeds']) for x in a),10);self.assertTrue(a[0]['embeds'][0]['title'].endswith('proj-14'))
    def test_filters(self):
        a=prepare([item('realLabsProjects/X'),item('a/f',fork=True),item('a/b',archived=True),item('a/c',private=True),item('a/g'),item('A/G')],'weekly',{},D)['en']['messages']
        self.assertEqual(len(a[0]['embeds']),1)
    def test_missing_translation_not_ready(self):
        a=prepare([item('a/b')],'all-time',{},D)
        self.assertFalse(a['fa']['ready_for_review']);self.assertEqual(a['fa']['needs_localized_description'],['a/b'])
    def test_all_review_ready(self):
        a=prepare([item('a/b')],'monthly',{'a/b':{lang:'Reviewed description' for lang in TEXT}},D)
        self.assertTrue(all(x['ready_for_review'] for x in a.values()))
    def test_no_ping_or_markup(self):
        a=prepare([item('a/b')],'weekly',{'a/b':{'en':'@everyone <ping> https://spam.example test'}},D)['en']['messages'][0]
        self.assertEqual(a['allowed_mentions'],{'parse':[]});self.assertNotIn('@',a['embeds'][0]['description']);self.assertNotIn('spam.example',a['embeds'][0]['description'])
if __name__=='__main__':unittest.main()
