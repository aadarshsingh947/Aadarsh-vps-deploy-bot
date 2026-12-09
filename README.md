🚀 AADARSH VPS Deploy Bot

A powerful Discord VPS deployment and management bot powered by Python and LXD.

Manage Ubuntu VPS containers directly from your Discord server using simple commands.

<p align="center">Developed by AADARSH

</p>---

✨ Features

- 🚀 Create Ubuntu VPS containers
- ▶️ Start VPS instances
- ⏹️ Stop VPS instances
- 🔄 Restart VPS instances
- 📋 List your VPS containers
- 🔍 View VPS information
- 📦 Display available VPS plans
- 👑 Admin management commands
- 🔐 User-based VPS ownership
- ⚙️ Configurable CPU and RAM
- 🛠️ Easy installation script

💻 Requirements

- Ubuntu or Debian VPS
- Root or administrator access
- LXD support
- Python 3
- Discord Bot Token
- Internet connection

Note: Railway app containers generally do not support the systemd and LXD virtualization requirements of this installer.

📥 Installation

Clone the repository:

git clone https://github.com/YOUR_USERNAME/Aadarsh-vps-deploy-bot.git

Enter the directory:

cd Aadarsh-vps-deploy-bot

Give installation permission:

chmod +x install.sh

Run the installer:

sudo ./install.sh

Follow the installation prompts to configure your Discord bot.

🤖 Discord Commands

Prefix: "1"

Command| Description
"1help"| Show bot help
"1create"| Create a VPS
"1start NAME"| Start a VPS
"1stop NAME"| Stop a VPS
"1restart NAME"| Restart a VPS
"1delete NAME"| Delete a VPS
"1list"| List your VPS
"1info NAME"| VPS information
"1plans"| Show VPS plans
"1allvps"| Admin VPS overview

⚙️ Configuration

The bot supports these configuration options:

Setting| Default
BOT_PREFIX| 1
MAX_VPS_PER_USER| 2
VPS_CPU| 2
VPS_RAM| 2GiB
LXD_IMAGE| images:ubuntu/24.04

Keep your Discord bot token private. Never upload your ".env" file or share your credentials.

🔒 Security Notice

- Use a dedicated test server.
- Only authorize trusted Discord users.
- Protect your bot token.
- Keep your Linux host updated.
- The bot requires powerful LXD permissions.
- Review the code before running it with root privileges.

⚠️ Limitations

This is a basic LXD-based container management project, not a complete commercial VPS hosting platform. Public IP allocation, customer SSH access, billing, disk quotas, and production-grade isolation require additional development.

🛠️ Technology Stack

- Python
- discord.py
- LXD
- Ubuntu / Debian
- JSON Database

👨‍💻 Developer

AADARSH

Project: AADARSH VPS Deploy Bot

⭐ If you like this project, consider giving the repository a star!

Contributions and suggestions are welcome.
