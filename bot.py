import os
import re
import json
import asyncio
import secrets
import discord

from dotenv import load_dotenv
from discord.ext import commands

# =====================================================
#             AADARSH VPS V2
#             LXD VPS DEPLOY BOT
#             MADE BY AADARSH
# =====================================================

load_dotenv("/root/.env")

TOKEN = os.getenv("DISCORD_TOKEN")
ADMIN_ID = int(os.getenv("MAIN_ADMIN_ID", "0"))
VPS_ROLE_ID = int(os.getenv("VPS_USER_ROLE_ID", "0"))
PREFIX = os.getenv("BOT_PREFIX", "1")

MAX_VPS = int(os.getenv("MAX_VPS_PER_USER", "2"))
CPU = os.getenv("VPS_CPU", "2")
RAM = os.getenv("VPS_RAM", "2GiB")
IMAGE = os.getenv("LXD_IMAGE", "images:ubuntu/24.04")

DB = "/root/vps_database.json"

GOLD = 0xD4AF37

# =====================================================
# DISCORD CONFIGURATION
# =====================================================

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix=PREFIX,
    intents=intents,
    help_command=None
)

operation_lock = asyncio.Lock()


# =====================================================
# EMBEDS
# =====================================================

def embed(title, description=None, color=GOLD):
    return discord.Embed(
        title=f"👑 {title}",
        description=description,
        color=color
    )


async def reply(ctx, title, description, success=True):
    e = embed(
        title,
        description,
        discord.Color(Gold=GOLD) if False else
        (0x2ECC71 if success else 0xE74C3C)
    )
    e.set_footer(text="AADARSH VPS V2 | Made by AADARSH")
    await ctx.send(embed=e)


# =====================================================
# DATABASE
# =====================================================

def load_db():
    if not os.path.exists(DB):
        return {}

    try:
        with open(DB, "r") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        raise RuntimeError("VPS database cannot be read.")


def save_db(data):
    temp = DB + ".tmp"

    with open(temp, "w") as f:
        json.dump(data, f, indent=4)

    os.replace(temp, DB)


# =====================================================
# LXD COMMAND SYSTEM
# =====================================================

async def lxc(*args):
    try:
        process = await asyncio.create_subprocess_exec(
            "lxc",
            *map(str, args),
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )

        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=120
        )

        return (
            process.returncode,
            stdout.decode(errors="replace").strip(),
            stderr.decode(errors="replace").strip()
        )

    except asyncio.TimeoutError:
        return 1, "", "LXD command timed out."

    except FileNotFoundError:
        return 1, "", "LXC command not found."

    except Exception as error:
        return 1, "", str(error)


async def container_exists(name):
    code, output, error = await lxc(
        "info", name
    )
    return code == 0


async def container_status(name):
    code, output, error = await lxc(
        "list", name, "--format=json"
    )

    if code != 0:
        return "Unknown"

    try:
        instances = json.loads(output)
        if instances:
            return instances[0].get("status", "Unknown")
    except json.JSONDecodeError:
        pass

    return "Unknown"


async def container_ip(name):
    code, output, error = await lxc(
        "list", name, "--format=json"
    )

    if code != 0:
        return "Unavailable"

    try:
        instances = json.loads(output)

        for interface in instances[0].get("state", {}).get(
            "network", {}
        ).values():
            for address in interface.get("addresses", []):
                if address.get("family") == "inet":
                    return address.get("address")

    except (json.JSONDecodeError, IndexError, AttributeError):
        pass

    return "Not assigned"


# =====================================================
# PERMISSIONS
# =====================================================

def is_admin(ctx):
    return ctx.author.id == ADMIN_ID


def has_role(ctx):
    if is_admin(ctx):
        return True

    if not isinstance(ctx.author, discord.Member):
        return False

    return any(
        role.id == VPS_ROLE_ID
        for role in ctx.author.roles
    )


async def permission(ctx):
    if not has_role(ctx):
        await reply(
            ctx,
            "Access Denied",
            "You need the VPS User role to use this command.",
            False
        )
        return False

    return True


def can_manage(ctx, name, database):
    data = database.get(name)

    if not data:
        return False

    return (
        is_admin(ctx)
        or data["owner"] == str(ctx.author.id)
    )


# =====================================================
# BOT EVENTS
# =====================================================

@bot.event
async def on_ready():
    print("===================================")
    print("       AADARSH VPS V2")
    print("===================================")
    print(f"Bot: {bot.user}")
    print(f"Prefix: {PREFIX}")
    print("Backend: LXD")
    print("Status: ONLINE")
    print("===================================")

    await bot.change_presence(
        activity=discord.Game(
            name="AADARSH VPS | 1help"
        )
    )


# =====================================================
# HELP
# =====================================================

@bot.command(name="help")
async def help_command(ctx):

    e = embed(
        "AADARSH VPS COMMANDS",
        "Manage your VPS directly from Discord."
    )

    e.add_field(
        name="🖥️ VPS Management",
        value=(
            f"`{PREFIX}create` - Create VPS\n"
            f"`{PREFIX}start <name>` - Start VPS\n"
            f"`{PREFIX}stop <name>` - Stop VPS\n"
            f"`{PREFIX}restart <name>` - Restart VPS\n"
            f"`{PREFIX}delete <name>` - Delete VPS\n"
            f"`{PREFIX}list` - Your VPS list\n"
            f"`{PREFIX}info <name>` - VPS information"
        ),
        inline=False
    )

    e.add_field(
        name="📦 Other Commands",
        value=(
            f"`{PREFIX}plans` - Available plans\n"
            f"`{PREFIX}help` - Help menu\n"
            f"`{PREFIX}allvps` - Admin VPS list"
        ),
        inline=False
    )

    e.set_footer(text="AADARSH VPS V2 | Made by AADARSH")

    await ctx.send(embed=e)


# =====================================================
# PLANS
# =====================================================

@bot.command(name="plans")
async def plans(ctx):

    e = embed(
        "AVAILABLE VPS PLAN",
        "Your default VPS configuration."
    )

    e.add_field(name="🐧 Operating System", value="Ubuntu 24.04")
    e.add_field(name="⚡ CPU", value=f"{CPU} Cores")
    e.add_field(name="💾 RAM", value=RAM)
    e.add_field(name="📦 VPS Limit", value=f"{MAX_VPS} per user")

    await ctx.send(embed=e)


# =====================================================
# CREATE VPS
# =====================================================

@bot.command(name="create")
@commands.cooldown(1, 30, commands.BucketType.user)
async def create(ctx):

    if not await permission(ctx):
        return

    async with operation_lock:

        database = load_db()
        user = str(ctx.author.id)

        owned = [
            name for name, data in database.items()
            if data.get("owner") == user
        ]

        if len(owned) >= MAX_VPS:
            await reply(
                ctx,
                "VPS Limit Reached",
                f"You can create maximum {MAX_VPS} VPS.",
                False
            )
            return

        name = f"aad-{ctx.author.id}-{secrets.token_hex(3)}"

        message = await ctx.send(
            embed(
                "CREATING VPS",
                "⏳ Preparing your Ubuntu VPS..."
            )
        )

        # Initialize the container first.
        code, output, error = await lxc(
            "init", IMAGE, name
        )

        if code != 0:
            await message.edit(
                embed=embed(
                    "CREATION FAILED",
                    error[:1500] or output[:1500],
                    0xE74C3C
                )
            )
            return

        # Apply resource limits before starting.
        code_cpu, _, error_cpu = await lxc(
            "config", "set", name,
            "limits.cpu", CPU
        )

        code_ram, _, error_ram = await lxc(
            "config", "set", name,
            "limits.memory", RAM
        )

        if code_cpu != 0 or code_ram != 0:
            await lxc("delete", "--force", name)

            await message.edit(
                embed=embed(
                    "CONFIGURATION FAILED",
                    (error_cpu or error_ram)[:1500],
                    0xE74C3C
                )
            )
            return

        # Start container.
        code, output, error = await lxc(
            "start", name
        )

        if code != 0:
            await lxc("delete", "--force", name)

            await message.edit(
                embed=embed(
                    "START FAILED",
                    error[:1500],
                    0xE74C3C
                )
            )
            return

        database[name] = {
            "owner": user,
            "username": str(ctx.author),
            "os": "Ubuntu 24.04",
            "cpu": CPU,
            "ram": RAM
        }

        try:
            save_db(database)
        except Exception:
            await lxc("stop", name, "--force")
            await lxc("delete", "--force", name)

            await message.edit(
                embed=embed(
                    "DATABASE ERROR",
                    "VPS could not be saved. Container rolled back.",
                    0xE74C3C
                )
            )
            return

        e = embed(
            "VPS CREATED SUCCESSFULLY",
            "Your VPS has been deployed!"
        )

        e.add_field(name="🖥️ VPS Name", value=f"`{name}`", inline=False)
        e.add_field(name="🐧 OS", value="Ubuntu 24.04")
        e.add_field(name="⚡ CPU", value=f"{CPU} Cores")
        e.add_field(name="💾 RAM", value=RAM)
        e.add_field(name="🟢 Status", value="Running")

        e.set_footer(text="AADARSH VPS V2 | Made by AADARSH")

        await message.edit(embed=e)


# =====================================================
# VPS CONTROL HELPER
# =====================================================

async def control_vps(ctx, name, action):

    if not await permission(ctx):
        return

    database = load_db()

    if not can_manage(ctx, name, database):
        await reply(
            ctx,
            "Access Denied",
            "VPS not found or you do not own this VPS.",
            False
        )
        return

    async with operation_lock:
        if not await container_exists(name):
            await reply(
                ctx,
                "VPS Not Found",
                "Container does not exist on the LXD host.",
                False
            )
            return

        code, output, error = await lxc(
            action, name
        )

    if code == 0:
        await reply(
            ctx,
            "VPS UPDATED",
            f"VPS `{name}` has been {action}ed successfully."
        )
    else:
        await reply(
            ctx,
            "OPERATION FAILED",
            error[:1200] or output[:1200],
            False
        )


# =====================================================
# START
# =====================================================

@bot.command(name="start")
async def start(ctx, name: str):
    await control_vps(ctx, name, "start")


# =====================================================
# STOP
# =====================================================

@bot.command(name="stop")
async def stop(ctx, name: str):
    await control_vps(ctx, name, "stop")


# =====================================================
# RESTART
# =====================================================

@bot.command(name="restart")
async def restart(ctx, name: str):
    await control_vps(ctx, name, "restart")


# =====================================================
# DELETE VPS
# =====================================================

@bot.command(name="delete")
async def delete(ctx, name: str):

    if not await permission(ctx):
        return

    database = load_db()

    if not can_manage(ctx, name, database):
        await reply(
            ctx,
            "Access Denied",
            "VPS not found or access denied.",
            False
        )
        return

    e = embed(
        "DELETE CONFIRMATION",
        f"Are you sure you want to delete `{name}`?\n\n"
        "This permanently deletes the container and its data.\n"
        "Reply `yes` to confirm or `no` to cancel within 30 seconds.",
        0xE74C3C
    )

    await ctx.send(embed=e)

    def check(message):
        return (
            message.author.id == ctx.author.id
            and message.channel.id == ctx.channel.id
            and message.content.lower() in ("yes", "no")
        )

    try:
        confirmation = await bot.wait_for(
            "message",
            check=check,
            timeout=30
        )
    except asyncio.TimeoutError:
        await ctx.send("⌛ Deletion cancelled.")
        return

    if confirmation.content.lower() == "no":
        await ctx.send("❌ Deletion cancelled.")
        return

    async with operation_lock:
        database = load_db()

        if not can_manage(ctx, name, database):
            await ctx.send("❌ Access denied.")
            return

        code, output, error = await lxc(
            "delete", "--force", name
        )

        if code != 0:
            await reply(
                ctx,
                "DELETE FAILED",
                error[:1200],
                False
            )
            return

        database.pop(name, None)
        save_db(database)

    await reply(
        ctx,
        "VPS DELETED",
        f"VPS `{name}` has been deleted."
    )


# =====================================================
# VPS LIST
# =====================================================

@bot.command(name="list")
async def list_vps(ctx):

    if not await permission(ctx):
        return

    database = load_db()

    if is_admin(ctx):
        selected = database
    else:
        selected = {
            name: data
            for name, data in database.items()
            if data.get("owner") == str(ctx.author.id)
        }

    if not selected:
        await reply(
            ctx,
            "NO VPS FOUND",
            "You don't have any VPS."
        )
        return

    e = embed("YOUR VPS SERVERS")

    for name, data in list(selected.items())[:20]:

        status = await container_status(name)

        e.add_field(
            name=f"🖥️ {name}",
            value=(
                f"Status: `{status}`\n"
                f"CPU: `{data['cpu']}`\n"
                f"RAM: `{data['ram']}`"
            ),
            inline=False
        )

    await ctx.send(embed=e)


# =====================================================
# VPS INFO
# =====================================================

@bot.command(name="info")
async def info(ctx, name: str):

    if not await permission(ctx):
        return

    database = load_db()

    if not can_manage(ctx, name, database):
        await reply(
            ctx,
            "ACCESS DENIED",
            "VPS not found or access denied.",
            False
        )
        return

    status = await container_status(name)
    ip = await container_ip(name)

    data = database[name]

    e = embed(
        "VPS INFORMATION",
        f"Details for `{name}`"
    )

    e.add_field(name="🐧 OS", value=data["os"])
    e.add_field(name="⚡ CPU", value=data["cpu"])
    e.add_field(name="💾 RAM", value=data["ram"])
    e.add_field(name="🟢 Status", value=status)
    e.add_field(name="🌐 IP Address", value=ip, inline=False)

    if is_admin(ctx):
        e.add_field(
            name="👤 Owner ID",
            value=data["owner"],
            inline=False
        )

    await ctx.send(embed=e)


# =====================================================
# ADMIN ALL VPS
# =====================================================

@bot.command(name="allvps")
async def all_vps(ctx):

    if not is_admin(ctx):
        await reply(
            ctx,
            "ADMIN ONLY",
            "This command is only for administrators.",
            False
        )
        return

    database = load_db()

    if not database:
        await ctx.send("No VPS found.")
        return

    e = embed("ADMIN VPS PANEL")

    for name, data in list(database.items())[:20]:
        status = await container_status(name)

        e.add_field(
            name=name,
            value=(
                f"Owner: `{data['owner']}`\n"
                f"Status: `{status}`"
            ),
            inline=False
        )

    await ctx.send(embed=e)


# =====================================================
# ERROR HANDLER
# =====================================================

@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            f"❌ Missing argument. Use `{PREFIX}help`."
        )
        return

    if isinstance(error, commands.CommandOnCooldown):
        await ctx.send(
            f"⏳ Try again in {error.retry_after:.1f} seconds."
        )
        return

    print(f"Command error: {error}")

    await ctx.send(
        "❌ Something went wrong. Check the bot logs."
    )


# =====================================================
# START BOT
# =====================================================

if not TOKEN:
    raise SystemExit("DISCORD_TOKEN is missing.")

if ADMIN_ID <= 0 or VPS_ROLE_ID <= 0:
    raise SystemExit("Admin ID or VPS Role ID is missing.")

bot.run(TOKEN)
