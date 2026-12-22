import json, os, subprocess, sys, unittest
from unittest.mock import patch
import bot

class QueryTests(unittest.TestCase):
 def test_cloud_model_denied(self):
  for tag in ('qwen3:cloud','qwen-cloud:4b','qwen3.5:4b-cloud'):
   with self.subTest(tag=tag), self.assertRaises(ValueError):bot.model_name(tag)
 def test_language_prompt_and_safe_text(self):
  with patch('bot.urllib.request.build_opener') as opener:
   destination=opener.return_value.open
   destination.return_value.__enter__.return_value.read.return_value=json.dumps({'message':{'content':'سلام @everyone https://example.com'}}).encode()
   reply=bot.ask_local('سلام','qwen3.5:4b')
   self.assertNotIn('@everyone',reply);self.assertNotIn('https://',reply)
   req=destination.call_args.args[0]
   data=json.loads(req.data)
   self.assertEqual(data['messages'][-1]['content'],'سلام')
   self.assertIn('language of the question',data['messages'][0]['content'])
   self.assertEqual(destination.call_args.kwargs['timeout'],30)
 def test_config_entrypoint(self):
  env={**os.environ,'DISCORD_GUILD_ID':'77','DISCORD_CHANNEL_IDS':'9,11','QWEN_MODEL':'qwen3.5:4b'}
  args=[sys.executable,'bot.py','--check-config']
  self.assertEqual(subprocess.run(args,env=env,capture_output=True,timeout=5).returncode,0)
  result=subprocess.run(args,env={**env,'DISCORD_CHANNEL_IDS':'not-secret'},capture_output=True,timeout=5)
  self.assertNotEqual(result.returncode,0);self.assertNotIn(b'not-secret',result.stderr)
