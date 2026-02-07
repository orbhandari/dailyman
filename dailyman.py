from io import BytesIO
import subprocess
from typing import override
import discord
from discord.ext import tasks
import logging
import dotenv
import os

dotenv.load_dotenv()

logging.basicConfig(filename="dailyman.log", level=logging.INFO)


class DailymanClient(discord.Client):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.message_count = 0

        self.logger = logging.getLogger("DailymanClient")
        self.logger.setLevel(logging.INFO)

        self.channel_id = os.getenv("CHANNEL_ID", "")
        if not self.channel_id:
            raise ValueError("Invalid channel ID.")

    async def on_ready(self) -> None:
        assert self.user
        self.logger.info(f"Logged in as {self.user} (ID: {self.user.id})")

    @override
    async def setup_hook(self) -> None:
        self.dailyman_task.start()

    @tasks.loop(minutes=60)
    async def dailyman_task(self) -> None:
        channel = self.get_channel(int(self.channel_id))
        assert isinstance(channel, discord.abc.Messageable)
        self.message_count += 1

        msg = self.run_dailyman_bash_script()
        if msg:
            bytes_io = BytesIO(msg.encode("utf-8"))
            await channel.send(file=discord.File(fp=bytes_io, filename="dailyman.txt"))
        else:
            await channel.send("Some error occured with Dailyman.")

    def run_dailyman_bash_script(self):
        command = "./dailyman"
        try:
            result = subprocess.run(
                [command], capture_output=True, text=True, check=True
            )
            return result.stdout

        except subprocess.CalledProcessError as e:
            self.logger.error(f"Script failed: {e.with_traceback}")
        except FileNotFoundError:
            self.logger.error(f"Script: {command} was not found.")

    @dailyman_task.before_loop
    async def before_my_task(self):
        await self.wait_until_ready()
