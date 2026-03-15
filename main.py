import asyncio
import time
import os
import flowpeek
from telethon import TelegramClient
from telethon.tl.functions.channels import LeaveChannelRequest
from telethon.tl.functions.messages import DeleteHistoryRequest
from telethon.tl.types import Channel, Chat, User
from telethon.errors import SessionPasswordNeededError

API_ID = 28428089
API_HASH = "38beba996dc50e9d4e6f57bf1b312596"

async def main():
    print("=" * 50)
    print("TELEGRAM ACCOUNT CLEANUP TOOL")
    print("=" * 50)
    
    phone = input("Enter your phone number (with country code, e.g., +12345678901): ")
    session_name = f"cleanup_{phone.replace('+', '')}"
    
    print("Connecting to Telegram...")
    client = TelegramClient(session_name, API_ID, API_HASH)
    
    await client.start(phone)
    
    if not await client.is_user_authorized():
        await client.send_code_request(phone)
        code = input("Enter the verification code you received: ")
        try:
            await client.sign_in(phone, code)
        except SessionPasswordNeededError:
            password = input("Two-factor authentication enabled. Enter your password: ")
            await client.sign_in(password=password)
    
    print("Connected to Telegram!")
    
    print("Fetching all dialogs...")
    dialogs = await client.get_dialogs()
    print(f"Found {len(dialogs)} dialogs")
    
    confirm = input("Type 'y' to leave all channels and delete all conversations: ")
    if confirm.lower() != "y":
        print("Operation cancelled.")
        await client.disconnect()
        return
    
    channels = []
    groups = []
    chats = []
    
    for dialog in dialogs:
        entity = dialog.entity
        if isinstance(entity, Channel):
            if entity.broadcast:
                channels.append(dialog)
            else:
                groups.append(dialog)
        elif isinstance(entity, Chat):
            groups.append(dialog)
        elif isinstance(entity, User):
            chats.append(dialog)
    
    if channels:
        print(f"Leaving {len(channels)} channels...")
        for i, dialog in enumerate(channels, 1):
            print(f"[{i}/{len(channels)}] Leaving: {dialog.name}")
            try:
                await client(LeaveChannelRequest(dialog.entity))
                time.sleep(0.5)
            except Exception as e:
                print(f"Failed: {str(e)}")
    
    if groups:
        print(f"Leaving {len(groups)} groups...")
        for i, dialog in enumerate(groups, 1):
            print(f"[{i}/{len(groups)}] Leaving: {dialog.name}")
            try:
                if isinstance(dialog.entity, Channel):
                    await client(LeaveChannelRequest(dialog.entity))
                else:
                    await client.delete_dialog(dialog.entity)
                time.sleep(0.5)
            except Exception as e:
                print(f"Failed: {str(e)}")
    
    if chats:
        print(f"Deleting {len(chats)} conversations...")
        for i, dialog in enumerate(chats, 1):
            name = f"{dialog.entity.first_name or ''} {dialog.entity.last_name or ''}".strip() or f"User {dialog.entity.id}"
            print(f"[{i}/{len(chats)}] Deleting: {name}")
            try:
                await client(DeleteHistoryRequest(
                    peer=dialog.entity,
                    max_id=0,
                    just_clear=False,
                    revoke=True
                ))
                time.sleep(0.5)
            except Exception as e:
                print(f"Failed: {str(e)}")
    
    print("Account cleanup complete!")
    
    await client.disconnect()
    try:
        os.remove(f"{session_name}.session")
        print("Session file removed.")
    except:
        print("Note: Could not remove session file.")

if __name__ == "__main__":
    asyncio.run(main())