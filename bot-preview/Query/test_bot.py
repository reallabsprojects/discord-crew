import json, unittest
from unittest.mock import patch, MagicMock
from bot import model_name, allowed, ask_local, NoRedirect
class BotTests(unittest.TestCase):
 def test_model_explicit(self):
  self.assertEqual(model_name('qwen3.5:4b'),'qwen3.5:4b')
  with self.assertRaises(ValueError): model_name('')
 def test_path_as_model_denied(self):
  with self.assertRaises(ValueError): model_name('qwen/test')
 def test_scope(self):
  for g,c,result in [(1,2,True),(1,3,False),(8,2,False),(None,2,False)]:
   self.assertEqual(allowed(g,c,1,{2}),result)
 def test_oversized_input(self):
  with self.assertRaises(ValueError):ask_local('x'*701,'qwen3.5:4b')
 def test_no_redirect(self):self.assertIsNone(NoRedirect().redirect_request())
 def test_local_transport(self):
  with patch('bot.urllib.request.build_opener') as op:
   op.return_value.open.return_value.__enter__.return_value.read.return_value=b'{"message":{"content":"yes"}}'
   self.assertEqual(ask_local('test','qwen3.5:4b'),'yes')
   req=op.return_value.open.call_args.args[0]
   self.assertEqual(req.full_url,'http://127.0.0.1:11434/api/chat')
   body=json.loads(req.data);self.assertEqual(body['messages'][-1],{'role':'user','content':'test'})
   self.assertNotIn('tools',body)
 def test_empty_model_reply(self):
  with patch('bot.urllib.request.build_opener') as op:
   op.return_value.open.return_value.__enter__.return_value.read.return_value=b'{"message":{"content":" "}}'
   with self.assertRaises(ValueError): ask_local('test','qwen3.5:4b')
