import os, asyncio, json, time, urllib.request, re, argparse

LIMIT=700
SYSTEM="You are a community help assistant. Reply in the language of the question. Be concise and state uncertainty. You have no access to Discord history, accounts, or tools. Never invent server rules. Direct server-specific questions to moderators. Do not request secrets."

def model_name(value):
    if not re.fullmatch(r'qwen[a-z0-9._:-]*', value or '', re.I):
        raise ValueError('Set QWEN_MODEL explicitly to a locally installed Qwen listing.')
    if 'cloud' in value.lower() or len(value)>96:
        raise ValueError('Cloud-backed model tags are not allowed.')
    return value

def allowed(guild, channel, expected, channels):
    return guild == expected and channel in channels

def ask_local(question, model):
    if not isinstance(question,str) or not question.strip() or len(question)>LIMIT:
        raise ValueError('Invalid question length')
    model=model_name(model)
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}), NoRedirect())
    body=json.dumps(dict(model=model,stream=False,think=False,
        options=dict(num_predict=256,num_ctx=2048),
        messages=[dict(role='system',content=SYSTEM),dict(role='user',content=question)]),ensure_ascii=False).encode()
    req=urllib.request.Request('http://127.0.0.1:11434/api/chat',body,{'Content-Type':'application/json'})
    with opener.open(req,timeout=30) as resp:
        data=json.loads(resp.read(262144))
    answer=data['message']['content'].strip()
    answer=re.sub(r'(?i)(?:https?://|www\.)[^\s]+','[link omitted]',answer)
    answer=answer.replace('@','＠')
    if not answer: raise ValueError('Empty answer')
    return answer[:1700]

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None

def configuration(source):
    guild=int(source['DISCORD_GUILD_ID'])
    channels={int(c) for c in source['DISCORD_CHANNEL_IDS'].split(',')}
    if guild<=0 or not channels or min(channels)<=0 or len(channels)>32:
        raise ValueError('Invalid allowlist')
    return guild,channels,model_name(source.get('QWEN_MODEL'))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--check-config',action='store_true',help='Validate local settings without a network connection')
    args=parser.parse_args()
    try: guild,channels,model=configuration(os.environ)
    except (ValueError,KeyError): raise SystemExit('Invalid Query config; see .env.example.') from None
    if args.check_config:
        print('Query configuration valid; no network requests made.')
        return
    import discord
    from discord import app_commands
    target=discord.Object(id=guild)
    limiter={}
    busy=False
    mentions=discord.AllowedMentions.none()
    if not os.environ.get("DISCORD_BOT_TOKEN"):
        raise SystemExit("Missing Discord token.")

    class Client(discord.Client):
        async def setup_hook(self):
            await tree.sync(guild=target)

    client=Client(intents=discord.Intents.none(),allowed_mentions=mentions)
    tree=app_commands.CommandTree(client)

    @tree.command(name='ask',description='Ask local Qwen privately. Never enter passwords or secrets.',guild=target)
    async def command(interaction:discord.Interaction, question:app_commands.Range[str,1,LIMIT]):
        nonlocal busy
        if not allowed(interaction.guild_id, interaction.channel_id, guild, channels):
            await interaction.response.send_message('این فرمان در این کانال فعال نیست. / Not enabled here.',ephemeral=True);return
        if not question.strip():
            await interaction.response.send_message('سؤال خالی است. / Enter a question.',ephemeral=True);return
        now=time.monotonic()
        for uid, ts in list(limiter.items()):
            if now-ts>=20: del limiter[uid]
        if busy or interaction.user.id in limiter:
            await interaction.response.send_message('کمی صبر کنید. / Try again shortly.',ephemeral=True);return
        limiter[interaction.user.id]=now
        busy=True
        try:
            await interaction.response.defer(ephemeral=True,thinking=True)
            try: answer=await asyncio.to_thread(ask_local,question,model)
            except Exception: answer='مدل محلی پاسخ نداد؛ بعداً امتحان کنید. / Local model unavailable.'
            await interaction.followup.send(answer,ephemeral=True,allowed_mentions=mentions)
        finally:
            busy=False

    try: client.run(os.environ['DISCORD_BOT_TOKEN'],log_handler=None)
    except Exception: raise SystemExit("Discord startup failed. Check token and server access.") from None

if __name__=='__main__': main()
