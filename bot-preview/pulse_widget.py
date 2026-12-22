"""Opt-in aggregate status message; an existing message is never replaced automatically."""
import sqlite3

def snowflake(value):
    return type(value) is int and 0 < value < 2**64

def validate(config):
    if config is None:
        return
    if not isinstance(config,dict) or set(config)-{'channel_id','create_once'} or not snowflake(config.get('channel_id')) or type(config.get('create_once',False)) is not bool:
        raise ValueError('Invalid pulse_widget configuration')

class Widget:
    def __init__(self,db,guild_id,config,discord):
        validate(config)
        self.db,self.gid,self.cid,self.create,self.d= db,guild_id,config['channel_id'],config.get('create_once',False),discord
        db.execute('CREATE TABLE IF NOT EXISTS pulse_widgets (guild TEXT, channel TEXT, message TEXT, PRIMARY KEY(guild,channel))')
        db.commit()
        self.snapshot=None

    async def tick(self,bot):
        guild=bot.get_guild(self.gid)
        channel=guild.get_channel(self.cid) if guild and guild.id==self.gid else None
        if not isinstance(channel,self.d.TextChannel) or channel.id!=self.cid or not guild.me:
            return 'destination-unavailable'
        perms=channel.permissions_for(guild.me)
        if not (perms.view_channel and perms.send_messages and perms.embed_links):
            return 'permission-denied'
        data=(guild.member_count,sum(m.bot for m in guild.members) if guild.chunked else None,len(guild.channels))
        key=(str(self.gid),str(self.cid))
        row=self.db.execute('SELECT message FROM pulse_widgets WHERE guild=? AND channel=?',key).fetchone()
        if row and row[0]=='pending':return 'reconcile-required'
        if row and data==self.snapshot:return 'unchanged'
        card=self.d.Embed(title='Pulse RealLabs | آمار سرور',description='Real Labs community at a glance',colour=0xB5F500)
        for label,n in zip(('اعضا / Members','بات‌ها / Bots','کانال‌ها / Channels'),data):
            card.add_field(name=label,value=str(n) if n is not None else 'نامشخص / Unknown',inline=True)
        card.set_footer(text='Amir Mirbagheri · Real Labs')
        args=dict(embed=card,allowed_mentions=self.d.AllowedMentions.none())
        if row:
            try:await channel.get_partial_message(int(row[0])).edit(**args)
            except self.d.NotFound:return 'reconcile-required'
            except self.d.HTTPException:return 'update-unavailable'
            self.snapshot=data
            return 'updated'
        if not self.create:return 'creation-disabled'
        # Record intent before the request. A crash or uncertain request cannot generate duplicates.
        try:
            self.db.execute('INSERT INTO pulse_widgets VALUES(?,?,?)',(*key,'pending'))
            self.db.commit()
        except sqlite3.IntegrityError:
            self.db.rollback()
            return 'reconcile-required'
        try:sent=await channel.send(**args)
        except self.d.HTTPException:return 'reconcile-required'
        self.db.execute('UPDATE pulse_widgets SET message=? WHERE guild=? AND channel=?',(str(sent.id),*key))
        self.db.commit()
        self.snapshot=data
        return 'created'
