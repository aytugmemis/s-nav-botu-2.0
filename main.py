import discord
from discord.ext import commands
from logic import quiz_questions  # Varsayılan değer olarak 0 depolayan bir sözlük oluşturmak için
from config import token
from collections import defaultdict  # defaultdict sınıfını içe aktar

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

user_responses = {}
user_points = defaultdict(int)  # Kullanıcının puanlarını kaydetmek için bir sözlük oluşturma; varsayılan olarak 0 depolaması sağlanır.

async def send_question(ctx_or_interaction, user_id):
    question_index = user_responses[user_id]
    question = quiz_questions[question_index]
    buttons = question.gen_buttons()
    view = discord.ui.View()
    for button in buttons:
        view.add_item(button)

    if isinstance(ctx_or_interaction, commands.Context):
        await ctx_or_interaction.send(question.text, view=view)
    else:
        await ctx_or_interaction.followup.send(question.text, view=view)

@bot.event
async def on_ready():
    print(f'Giriş başarılı: {bot.user}!')

@bot.event
async def on_interaction(interaction):
    user_id = interaction.user.id
    if user_id not in user_responses:
        await interaction.response.send_message("Lütfen !start komutunu yazarak testi başlatın.")
        return

    custom_id = interaction.data["custom_id"]
    question_index = user_responses[user_id]
    question = quiz_questions[question_index]

    if custom_id.startswith("correct"):
        await interaction.response.send_message("Doğru cevap!")
        user_points[user_id] += 1  # Cevap doğruysa kullanıcıya puan ekle
    elif custom_id.startswith("wrong"):
        await interaction.response.send_message("Yanlış cevap!")

    user_responses[user_id] += 1
    if user_responses[user_id] > len(quiz_questions) - 1:
        await interaction.followup.send(f"Sınav bitti! Puanınız: {user_points[user_id]}")  # Kullanıcı tüm soruları cevapladıktan sonra puanını gönder
        del user_responses[user_id]  # Kullanıcının yanıtlarını sıfırla
        user_points[user_id] = 0  # Kullanıcının puanlarını sıfırla
    else:
        await send_question(interaction, user_id)

@bot.command()
async def start(ctx):
    user_id = ctx.author.id
    if user_id in user_responses:
        del user_responses[user_id]  # Eğer kullanıcı zaten başlamışsa, önceki verileri temizle
        user_points[user_id] = 0  # Kullanıcının puanlarını sıfırla
    user_responses[user_id] = 0
    await send_question(ctx, user_id)

bot.run(token)
