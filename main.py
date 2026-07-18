from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
import os
import random
import pyautogui
from PIL import Image
import subprocess
import platform
import tkinter as tk
import asyncio
import requests
import cpuinfo
from pyscreenrecorder import ScreenRecorder
import psutil
import ollama

pyautogui.FAILSAFE = False

ownerid = 8875430134
root = tk.Tk()
root.withdraw()

# Function to handle the /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f'Hi, {update.effective_user.first_name}!, type /help for list commands')

async def randnum(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f'The number is: {random.randint(1,100)}')

async def call(update: Update, context: ContextTypes.DEFAULT_TYPE):

    for i in range(5):
        await update.message.reply_text(f'{" ".join(context.args)} pls wake up')

async def dice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_dice()    

async def calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Enter a operation")
        return
    await update.message.reply_text(eval("".join(context.args)))


async def capture(update: Update, context: ContextTypes.DEFAULT_TYPE):
    is_wayland = (
        os.environ.get("XDG_SESSION_TYPE", "").lower() == "wayland"
        or bool(os.environ.get("WAYLAND_DISPLAY"))
    )
    if is_wayland:
        try:
            proc = await asyncio.create_subprocess_exec(
                "grim", "-c", "shot.png",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()
            if proc.returncode != 0:
                await update.message.reply_text(
                    f"grim failed: {stderr.decode().strip() or 'unknown error'}"
                )
                return
            await update.message.reply_photo("shot.png")
        except FileNotFoundError:
            await update.message.reply_text(
                "grim not installed; install grim to enable screenshots on Wayland."
            )
        except Exception as e:
            await update.message.reply_text(f"Cannot capture screen: {e}")
        return

    try:
        screenshot = pyautogui.screenshot("shot.png")
        x, y = pyautogui.position()
        cursor = Image.open('cursor.png')
        screenshot.paste(cursor, (x, y), cursor)
        screenshot.save('shot.png')
        await update.message.reply_photo("shot.png")
    except Exception as e:
        await update.message.reply_text("Cannot capture screen")

async def getres(update: Update, context: ContextTypes.DEFAULT_TYPE):
    width = root.winfo_screenwidth()
    height = root.winfo_screenheight()
    await update.message.reply_text(f"{width}×{height}")

async def curpos(update: Update, context: ContextTypes.DEFAULT_TYPE):
    x, y = pyautogui.position()
    await update.message.reply_text(f"Mouse position: {x}×{y}")
async def say(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_arg = " ".join(context.args)
    if not context.args:
        return
    await update.message.reply_text(user_arg)

async def click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pyautogui.click()
    await update.message.reply_text("Clicked")

async def dclick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pyautogui.doubleClick()
    await update.message.reply_text("Double clicked")

async def type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_arg = " ".join(context.args)
    pyautogui.typewrite(user_arg)
    await update.message.reply_text("Typed")

async def waifu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        response = requests.get(
            "https://api.waifu.im/images",
            params={"IncludedTags": "waifu"}
        )
        data = response.json()
        await update.message.reply_photo(photo=f"{data["items"][0]["url"]}", caption="Powered by Waifu.im")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(text='<b>List of commands</b>\n/about: About this bot\n/randnum: random number from 1-100\n/waifu: random waifu image, must be goonable (pls dont)\n/call: call a person\n/dice: self explaintory\n/calc [operation]: Calculator\n/chat [message]: chat with ai, yes actual ai\n/say [string]: say something\n<b>List of remote commands:</b>\n/moveto [x] [y]: move the cursor\n/click: self explaintory\n/type [string]: type into textbox\n/capture: screenshot\n/execute [command]: trigger command\n/getres: get screen resolution\n/curpos: get cursor position\n/dclick: double click\n/rclick: right click\n/pkey [key] [key] [key] : press key(s), leave blank for list\n/srup: scroll up\n/srdown: scroll down\n/record: Record for 5 seconds\n\n<i>note: waylands doesnt support</i>', parse_mode="HTML")

async def moveto(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_arg = context.args
    if len(user_arg) < 2:
        await update.message.reply_text(f"Please provide 2 arguments")
        return

    try:
        x, y = int(user_arg[0]), int(user_arg[1])
    except ValueError:
        await update.message.reply_text("Coordinates must be integers")
        return

    pyautogui.moveTo(x, y)
    await update.message.reply_text("Moved cursor")

async def execute(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Please provide a command.")
        return

    try:
        process = await asyncio.create_subprocess_exec(
            *context.args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE
        )
        stdout, stderr = await process.communicate()

        output = stdout.decode().strip() or stderr.decode().strip()
        
        if not output:
            output = "No output"

        await update.message.reply_text(f"```\n{output}\n```", parse_mode="MarkdownV2")
        await update.message.reply_text("Executed")

    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def rclick(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pyautogui.rightClick()
    await update.message.reply_text("Right clicked")

async def about(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_photo(
            photo=random.choice(['pfp/i1.jpg','pfp/i2.jpg','pfp/i3.jpg','pfp/i4.jpg','pfp/i5.jpg']),
            caption="Created by @susp3st0\nCreated in 2026\nA bot created when i bored"
        )

async def pkey(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        keys_list = "\n".join(pyautogui.KEYBOARD_KEYS)
        await update.message.reply_text(f"List of keys:\n{keys_list}")
        return

    try:
        keys_to_press = [key.lower() for key in context.args]
        pyautogui.hotkey(*keys_to_press)
        await update.message.reply_text(f"Pressed")

    except Exception as e:
        await update.message.reply_text("Key doesnt exist or error")

async def srup(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pyautogui.scroll(100)
    await update.message.reply_text("Scrolled")

async def srdown(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pyautogui.scroll(-100)
    await update.message.reply_text("Scrolled")

async def record(update: Update, context: ContextTypes.DEFAULT_TYPE):
    monitor = int(context.args[0])
    await update.message.reply_text("Recording...")
    if not context.args:
        ScreenRecorder(
            filename="record.mp4",
            duration=5,
            fps=10,
            monitor_number=1,
            mouse=True,
        )
        await update.message.reply_text("Sending...")
        await update.message.reply_video(video='record.mp4',caption="Result")
        return
    try:
        ScreenRecorder(
            filename="record.mp4",
            duration=5,
            fps=10,
            monitor_number=monitor,
            mouse=True,
        )
        await update.message.reply_text("Sending...")
        await update.message.reply_video(video='record.mp4',caption="Result")
    except Exception as e:
        await update.message.reply_text(f"Error: {e}")

async def pcinfo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"OS: {(platform.system())} {platform.release()}\nVersion: {platform.version()}\nArcht.: {platform.architecture()[0]}, {platform.architecture()[1]}\n\nCPU: {cpuinfo.get_cpu_info()['brand_raw']}\nLogical Cores: {psutil.cpu_count(logical=True)}\nPhysical Cores: {psutil.cpu_count(logical=False)}\n\nTotal RAM: {(psutil.virtual_memory().total / (1024 ** 3)):.2f} gb")

user_history = {}
MAX_HISTORY_LENGTH = 100
BOT_PERSONA = (
    "Your name is Natsumi, you are a waifu themed AI assistant in telegram. "
    "Keep your responses short and cute, and always be playful and flirty. "
    "You are a waifu themed AI assistant, so you should be cute, flirty, and playful in your responses. "
    "Use the uwu speech style, and include emojis in your responses, but don't overdo it. "
    "Also, be tsundere, You should also be a bit mischievous and playful "
    "Avoid using the format that telegram doesn't support, such as markdown or HTML."
)
async def aichat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_input = " ".join(context.args)
    if not context.args:
        await update.message.reply_text("Enter a message")
        return

    first_name = update.effective_user.first_name or "there"
    if chat_id not in user_history:
        user_specific_system_prompt = (
            f"{BOT_PERSONA} You are currently talking to {first_name}. "
            f"Address them by name when appropriate, but don't overdo it."
        )
        user_history[chat_id] = [
            {"role": "system", "content": user_specific_system_prompt}
        ]
    
    user_history[chat_id].append({"role": "user", "content": user_input})

    if len(user_history[chat_id]) > MAX_HISTORY_LENGTH + 1:
        system_prompt = user_history[chat_id][0]
        recent_chat = user_history[chat_id][-(MAX_HISTORY_LENGTH):]
        user_history[chat_id] = [system_prompt] + recent_chat

    waiting = await update.message.reply_text("⌛")
    try:
        response = await ollama.AsyncClient().chat(
            model='batiai/gemma4-e2b:q4',
            messages=user_history[chat_id]
        )
        await waiting.edit_text(text=f"{response['message']['content']}")
        user_history[chat_id].append({"role": "assistant", "content": response['message']['content']})
    except Exception as e:
        if user_history[chat_id]:
            user_history[chat_id].pop()
        await waiting.delete()
        await update.message.reply_text(f"Something went wrong: {e}")

async def wipechatbot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_chat.id != ownerid:
        await update.message.reply_text("Owner only")
        return
    chat_id = update.effective_chat.id
    if chat_id in user_history:
        del user_history[chat_id]
        await update.message.reply_text("wiped")
    else:
        await update.message.reply_text("no memory found")      


if __name__ == '__main__':
    app = ApplicationBuilder().token("8539639338:AAELo16kswr9uOV9vMS-xxPtqGgZf99ZK0o").build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("randnum", randnum))
    app.add_handler(CommandHandler("call", call))
    app.add_handler(CommandHandler("help", help))
    app.add_handler(CommandHandler("dice", dice))
    app.add_handler(CommandHandler("capture", capture))
    app.add_handler(CommandHandler("say", say))
    app.add_handler(CommandHandler("moveto", moveto))
    app.add_handler(CommandHandler("click", click))
    app.add_handler(CommandHandler("type", type))
    app.add_handler(CommandHandler("execute", execute))
    app.add_handler(CommandHandler("getres", getres))
    app.add_handler(CommandHandler("curpos", curpos))
    app.add_handler(CommandHandler("dclick", dclick))
    app.add_handler(CommandHandler("rclick", rclick))
    app.add_handler(CommandHandler("pkey", pkey))
    app.add_handler(CommandHandler("about", about))
    app.add_handler(CommandHandler("srup", srup))
    app.add_handler(CommandHandler("srdown", srdown))
    app.add_handler(CommandHandler("record", record, block=False))
    app.add_handler(CommandHandler("pcinfo", pcinfo))
    app.add_handler(CommandHandler("calc", calc))
    app.add_handler(CommandHandler("waifu", waifu))
    app.add_handler(CommandHandler("chat", aichat))
    app.add_handler(CommandHandler("wipebrain", wipechatbot))
    print("running")
    app.run_polling()
    
