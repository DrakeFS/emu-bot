import asyncio
import os
import subprocess
import sys
import time
import discord
from discord.ext import commands
import psutil

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

client = commands.Bot(command_prefix='!', intents=intents)
TIMEOUT = 120

# Format: 'command_key': ('start_script', 'close_script', 'process_keyword')
SERVERS = {
    'moria': (
        'moria/startMoriaServer',
        None,
        'moria',
    ),
    'runescape': (
        'runescapedragonwilds/StartRunescapeServer',
        None,
        'dragonwilds',
    ),
    'valheim': (
        'valheim/StartValheimServer',
        None,
        'valheim_server',
    ),
    'enshrouded': (
        'enshrouded/StartEnshroudedServer',
        'enshrouded/CloseEnshroudedServer',
        'enshrouded_server',
    ),
    'palworld': (
        'palworld/StartPalworldServer',
        None,
        'palserver',
    ),
    'starrupture': (
        'starrupture/StartStarRuptureServer',
        'starrupture/CloseStarRuptureServer',
        'starruptureservereos',
    ),
}

def open_file(filename):
    clean_name = filename.lstrip('/\\')

    if sys.platform == 'win32':
        file_location = os.path.join('c:/gameservers', clean_name + '.bat')
        os.startfile(file_location)
    else:
        file_location = os.path.join(
            os.path.expanduser('~'), 'gameservers', clean_name + '.sh'
        )
        script_dir = os.path.dirname(file_location)

        if not os.path.isfile(file_location):
            raise FileNotFoundError(f'Script not found: {file_location}')

        subprocess.Popen(
            ['konsole','--hold', '-e', 'bash', '-lx', file_location], cwd=script_dir
        )


def check_server_status(server_key):
    _, _, process_keyword = SERVERS[server_key]
    target = process_keyword.lower()

    for process in psutil.process_iter(attrs=['name', 'cmdline']):
        try:
            proc_name = (process.info.get('name') or '').lower()
            cmdline = ' '.join(process.info.get('cmdline') or []).lower()
            # Ignore wrapper .sh scripts so we only detect the actual game binary
            if '.sh' in cmdline and target not in proc_name:
                continue
            if target in proc_name or target in cmdline:
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return False


async def wait_for_server_start(server_key):
    start_time = time.monotonic()
    while time.monotonic() - start_time < TIMEOUT:
        if check_server_status(server_key):
            return True
        await asyncio.sleep(2)
    return False


async def wait_for_server_stop(server_key):
    start_time = time.monotonic()
    while time.monotonic() - start_time < TIMEOUT:
        if not check_server_status(server_key):
            return True
        await asyncio.sleep(2)
    return False


@client.event
async def on_ready():
    print(f'Logged in as {client.user} (ID: {client.user.id})')
    print('------')


@client.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            f'Please specify a server name (e.g., `!{ctx.command.name} starrupture`). '
            'Use `!listservers` to see available servers.'
        )
    elif isinstance(error, commands.MissingRole):
        await ctx.send('You do not have permission to run this command.')
    elif isinstance(error, commands.NoPrivateMessage):
        await ctx.send('This command can only be used inside a Discord server.')
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        await ctx.send(f'An unexpected error occurred: {error}')
        raise error


@client.command()
async def listservers(ctx):
    available = ', '.join(name.capitalize() for name in SERVERS)
    await ctx.send(f'The currently available servers are: {available}')


@client.command()
@commands.has_role(1319646693838557264)
async def startserver(ctx, server: str):
    key = server.lower()
    if key not in SERVERS:
        await ctx.send(f'{server} is not an option on !listservers.')
        return

    if check_server_status(key):
        await ctx.send(f'{server} server is already running')
        return

    start_script, _, _ = SERVERS[key]
    open_file(start_script)
    await ctx.send(f'{server} server is starting.')

    if await wait_for_server_start(key):
        await ctx.send(f'{server} server has started')
    else:
        await ctx.send(f'{server} server has timed out')


@client.command()
@commands.has_role(1319646693838557264)
async def closeserver(ctx, server: str):
    key = server.lower()
    if key not in SERVERS or SERVERS[key][1] is None:
        await ctx.send(f'{server} cannot be closed via this command.')
        return

    if not check_server_status(key):
        await ctx.send(f'{server} server is not running')
        return

    _, close_script, _ = SERVERS[key]
    open_file(close_script)
    await ctx.send(f'{server} server is closing.')

    if await wait_for_server_stop(key):
        await ctx.send(f'{server} server has stopped')
    else:
        await ctx.send(f'{server} server shutdown has timed out')


with open('ServerBotToken.txt', 'r') as file:
    TOKEN = file.read().rstrip()

client.run(TOKEN)
