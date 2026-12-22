import telebot
import random
TOKEN = '9021371804:AAE1S5c6vh7D4iBLKGTe5M61kbGdDaXWzo'
bot = telebot.TeleBot(TOKEN)

users_games = {}
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Добро пожаловать в игру «Угадай кто»! Спанч Боб, Патрик, Сквидвард, Мистер Крабс, Планктон или Сэнди — кто-то из них загадан."
    characters = ["Спанч Боб", "Патрик", "Сквидвард", "Мистер Крабс", "Планктон", "Сэнди"]
    target_char = random.choice(characters)
    users_games[message.chat.id] = {'target': target_char, 'attempts': 0}
    @bot.MessageHandler(func=lambda message: True)
def handle_guess(message):
    chat_id = message.chat.id
    if chat_id not in users_games:
        bot.reply_to(message, "Напиши /start, чтобы начать игру."
        return

    users_games[chat_id]['attempts'] += 1
    guess = message.text.strip().lower()
    target = users_games[chat_id]['target'].lower()

    if guess == target:
        attempts = users_games[chat_id]['attempts']
        bot.reply_to(message, f"Поздравляю! Ты угадал персонажа {users_games[chat_id]['target']} за {attempts} попыток(-</td>
                </tr>
            </tbody>
        </table>
    </div>

    <!-- Tier 4: Device & Security Sync (Red) -->
    <div style="border: 2px solid #F8B4B4; border-radius: 8px; overflow: hidden; background-color: #FFFFFF; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); margin-bottom: 20px;">
        <div style="background-color: #FDF2F2; padding: 12px; border-bottom: 2px solid #F8B4B4; font-weight: 700; font-size: 1.1rem; color: #9B1C1C;">
            TIER 4: Device Context & Security Layer Sync Mechanism
        </div>
        
        <p style="padding: 10px 15px 0 15px; margin: 0; font-size: 0.95rem; color: #374151;">
            To support on-device triggers, IP resolver rules, and secure auth session verification, the following device and security attributes are synchronized with user profile states:
        </p>

        <table style="width: 100%; border-collapse: collapse; margin: 10px 0;">
            <thead style="background-color: #FDF2F2;">
                <tr>
                    <th style="padding: 8px; text-align: left; font-size: 0.85rem; color: #9B1C1C;">Data Field</th>
                    <th style="padding: 8px; text-align: left; font-size: 0.85rem; color: #9B1C1C;">Key Path</th>
                    <th style="padding: 8px; text-align: left; font-size: 0.85rem; color: #9B1C1C;">Ingress & Sync Mechanism</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px; font-weight: 500;">Device ID & Telemetry</td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;"><code>device.device_id</code> / <code>device.agent</code></td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;">
                        <a href="https://example.com/api/v1/telemetry/device" style="color: #9B1C1C; text-decoration: underline;">
                            <code>POST /api/v1/telemetry/device</code>
                        </a>
                    </td>
                </tr>
                <tr style="background-color: #FEF8F8;">
                    <td style="border: 1px dashed #F8B4B4; padding: 6px; font-weight: 500;">IP Address Location Data</td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;"><code>network.ip_address</code> / <code>network.geo</code></td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;">
                        <span style="display: inline-block; padding: 2px 6px; background-color: #E2E8F0; color: #475569; font-size: 0.75rem; border-radius: 4px;">
                            Header Ingress Geo-Resolver
                        </span>
                    </td>
                </tr>
                <tr style="background-color: #FFFFFF;">
                    <td style="border: 1px dashed #F8B4B4; padding: 6px; font-weight: 500;">Security Flags & Tokens</td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;"><code>security.flags</code> / <code>security.session_id</code></td>
                    <td style="border: 1px dashed #F8B4B4; padding: 6px;">
                        <span style="font-family: monospace; font-size: 0.8rem; color: #475569;">
                            Session Middleware Handler
                        </span>
                    </td>
                </tr>
            </tbody>
        </table>
    </div>

    <div style="background-color: #1E293B; color: #FFFFFF; padding: 15px; border-radius: 8px;">
        <h4 style="margin: 0 0 5px 0; color: #F3F4F6;">💡 Implementation & Schema Alignment Notice</h4>
        <p style="margin: 0; font-size: 0.9rem; color: #9CA3AF;">All data points in the table conform directly to our core schema model, and any platform-specific properties or endpoints must be implemented within this unified structure to ensure seamless integration.</p>
    </div>

</body>
</html>"""
with open('/tmp/index.html', 'w') as f:
    f.write(html_content)

print("HTML file generated successfully.")
EOF
python3 generate_html.py
}
