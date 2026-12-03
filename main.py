from telebot import TeleBot
import db
from time import sleep

TOKEN = "8608047982:AAEwdbqamw-NJ1qaUIq7oPRGWblZ-nfNeVk"
bot = TeleBot(TOKEN)
game = False
night = False
night = True

@bot.message_handler(commands = ['play', 'start'])
def play(message):
    bot.send_message(message.chat.id, 'Напиши мне в лс "готов играть"')

@bot.message_handler(func = lambda m: m.text.lower() == 'играть' and m.chat.type == 'private')
def send_text(message):
    bot.send_message(message.chat.id, f'{message.from_user.first_name} играет')
    bot.send_message(message.from_user.id, 'Вы добавлены в игру')
    db.insert_player(player_id = message.from_user.id, username = message.from_user.userame)

@bot.message_handler(commands = ["start"])
def game_start(message):
    global game
    players = db.players_amount()
    if players >= 5 and not game:
        db.set_roles(players)
        players_roles = db.get_players_roles()
        mafia_usernames = db.get_mafia_usernames()
        for player_id, role in players_roles:
            bot.send_message(player_id, text = role)
            if role == 'mafia':
                bot.send_message(player_id,
                                 text = f"Все члены мафии: \n{", ". join(mafia_usernames)}")
        game = True
        bot.send_message(message.chat.id, text = 'Игра началась!')
        return
    bot.send_message(message.chat.id, text = 'недостатосно людей!')                       

@bot.message_handler(commands=["kick"])
def kick(message):
    username = ' '.join(message.text.split(' ')[1:])
    usernames = db.get_all_alive()
    if not night:
        if not username in usernames:
            bot.send_message(message.chat.id, 'Такого имени нет')
            return
        voted = db.vote("citizen_vote", username, message.from_user.id)
        if voted:
            bot.send_message(message.chat.id, 'Ваш голос учитан')
            return
        bot.send_message(message.chat.id, 'У вам больше нет права голосовать')
        return
    bot.send_message(message.chat.id, 'Сейчас ночь вы не можете никого выгнать')

@bot.message_handler(commands=['kill'])
def kill(message):
    username = ' '.join(message.text.split(' ')[1:])
    usernames = db.get_all_alive()
    if message.from_user.id not in db.get_all_alive_ids():
        bot.send_message(message.chat.id, 'Мёртвык не могут голосовать!')
        return
    if night:
        if not username in usernames:
            bot.send_message(message.chat.id, 'Такого имени нет')
            return
        if db.get_role(message.from_user.id) != "mafia":
            bot.send_message(message.chat.id, 'Вы не мафия')
            return
        voted = db.vote("mafia_vote", username, message.form_user.id)
        if voted:
            bot.send_message(message.chat.id, 'Ваш голос учтён')
            return
        bot.send_message(message.chat.id, 'У вас больше нет права голосовать')
        return
    bot.send_message(message.chat.id, 'Сейчас день, вы не можете никого убить')

def get_killed(night):
    if not night:
        username_killed = db.citizens_kill()
        return f'Горожане выгнали:{username_killed}'
    username_killed = db.mafia_kill()
    return f'Мафия убила: {username_killed}'

def check_winner():
    players = db.get_all_alive_ids()
    mafia = 0
    citizens = 0
    for player in players:
        role = db.get_role(player)
        if role == "mafia":
            mafia += 1
        else:
            citizens += 1
    if mafia == 0:
        return "Горожане"
    if mafia >= citizens:
        return "Мафия"
    return None

def game_loop(message):
    global night
    bot.send_message(message.chat.id, "Добро пожаловать в игру! Вам даётся 2 минуты, чтобы познакомиться")
    sleep(120)
    while True:
        if night:
            bot.send_message(message.chat.id, "Город засыпает, просыпается мафия. Наступила ночь")
        else:
            bot.send_message(message.chat.id, "Город просыпается. Наступил день")
        night = not night
        sleep(120)

def game_loop(message):
    global night
    bot.send_message(message.chat.id, 'Добро пожаловать в игру! Вам даётся 2 минуты, чтобы познакомиться')
    sleep(5)
    while True:
        if night:
            bot.send_message(message.chat.id, 'Город засыпает, просыпается мафия')
        else:
            bot.send_message(message.chat.id, 'Наступает день, город просыпается')
        night = not night
        alive = db.get_all_alive()
        alive = '\n'.join(alive)
        bot.send_message(message.chat.id, f'В игре:\n{alive}')
        sleep(2)

def game_loop(message):
    global night, game
    bot.send_message(message.chat.id, "Добро пожаловать в игру! Вам даётся 1 минута, чтобы познакомиться")
    sleep(60)
    while True:
        last_dead = db.get_last_dead()
        if not night:
            bot.send_message(message.chat.id, "Город засыпает, просыпается мафия. Наступила ночь")
        else:
            bot.send_message(message.chat.id, "Город просыпается. Наступил день")
        winner = db.check_winner()
        if winner:
            bot.send_message(message.chat.id, f"Победила партия: {winner}")
            break
        db.revive_all(dead=False)
        night = not night
        alive = db.get_all_alive()
        alive = '\n'.join(alive)
        bot.send_message(message.chat.id, text = f'В игре:\n{alive}')
        sleep(60)