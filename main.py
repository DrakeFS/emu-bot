import os
import sys
import subprocess
import discord
import psutil
import time
from discord.ext import commands

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

client = commands.Bot(command_prefix='!', intents=intents)
timeout = 120
start_time = time.monotonic()

def open_file(filename):
    if sys.platform == "win32":
        FILE_LOCATION = "c:/gameservers/"
        os.startfile(FILE_LOCATION+filename+".bat")
    else:
        USER_NAME = os.environ.get('USER')
        FILE_LOCATION = "/home/"+USER_NAME+"/gameservers/"        
        subprocess.Popen(["konsole", "-e", "bash", FILE_LOCATION+filename+".sh"])

def check_server_status(server_name):
    for process in psutil.process_iter(attrs=['name']):
        if(server_name.lower() in (process.info['name']).lower()):
            return True
        if(server_name.lower() == 'palworld'):
            if('palserver' in (process.info['name']).lower()):
                return True
    return False
def has_server_started(server_name):
    while not check_server_status(server_name) and (time.monotonic() - start_time < timeout):
        time.sleep(2)

@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')

@client.command()
async def listservers(ctx):
     await ctx.send("The currently available servers are: StarRupture, Runescape and Enshrouded")

@client.command()
@commands.has_role(1319646693838557264)
async def startserver(ctx, server):
    if check_server_status(server):
        await ctx.send(server + " server is already running")
        return
    else:
        if(server.lower() == 'moria'):
            open_file(r"moria/startMoriaServer")
            await ctx.send(server + " server is starting.")
            return
        if(server.lower() == 'runescape'):
            open_file(r"runescapedragonwilds/StartRunescapeServer")
            await ctx.send(server + " server is starting.")
            return
        if(server.lower() == 'valheim'):
            open_file(r"valheim/StartValheimServer")
            await ctx.send(server + " server is starting.")
            return
        if(server.lower() == 'enshrouded'):
            open_file(r"enshrouded/StartEnshroudedServer")
            await ctx.send(server + " server is starting.")
            return
        if(server.lower() == 'palworld'):
            open_file(r"palworld/StartPalworldServer")
            await ctx.send(server + " server is starting.")
            return
        if(server.lower() == 'starrupture'):
            open_file(r"starrupture/StartStarRuptureServer")
            await ctx.send(server + " server is starting.")
            if has_server_started(server):
                await ctx.send(server + " server has started")
            else:
                await ctx.send(server + " server has timed out")
            return
        else:
            await ctx.send(server + " is not an option on !listservers.")
            return

@client.command()
@commands.has_role(1319646693838557264)
async def closeserver(ctx, server):
    if check_server_status(server):
        if(server.lower() == 'enshrouded'):
            open_file(r"enshrouded/CloseEnshroudedServer")
            await ctx.send(server + " server is closing.")
            return
        else:
            await ctx.send(server + " is not an option on !listservers.")
            return        
    else:
        await ctx.send(server + " server is not running")
        return

with open('ServerBotToken.txt', 'r') as file: 
    TOKEN = file.read().rstrip()
client.run(TOKEN)