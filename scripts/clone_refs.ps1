New-Item -ItemType Directory -Path .\referencias -Force | Out-Null
if (-not (Test-Path .\referencias\Multi-Agent-Sales-Inventory-System)) { git clone https://github.com/EsraaKamel11/Multi-Agent-Sales-Inventory-System.git .\referencias\Multi-Agent-Sales-Inventory-System }
if (-not (Test-Path .\referencias\agentic-inventory-management)) { git clone https://github.com/Jagannath-K/agentic-inventory-management.git .\referencias\agentic-inventory-management }
if (-not (Test-Path .\referencias\walmart-agentic-ai)) { git clone https://github.com/ShreyasThakur11/walmart-agentic-ai.git .\referencias\walmart-agentic-ai }
if (-not (Test-Path .\referencias\0x-agent)) { git clone https://github.com/Adam-Zeidan-git/0x-agent.git .\referencias\0x-agent }
