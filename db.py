import sqlite3
from random import shuffle


def insert_player(player_id, username):
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"INSERT INTO players (player_id, username) VALUES ('{player_id}', '{username}')"
    cur.execute(sql)
    cur.commit()
    con.close()

def players_amount():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"SELECT COUNT(*) FROM players"
    cur.execute(sql)
    res = cur.fetchall()
    con.close()
    return len(res)

def get_mafia_usernames():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"SELECT username FROM players WHERE role = 'мафия' "
    cur.execute(sql)
    data = cur.fetchall()
    names = ''
    for row in data:
        name = row[0]
        names += name + '\n'
    con.close()
    return names

def get_players_roles():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"SELECT player_id, role FROM PLAYERS"
    cur.execute(sql)
    data = cur.fetchall()
    con.close()
    return data

def get_all_alive():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"SELECT username FROM players WHERE dead = 0"
    cur.execute(sql)
    data = cur.fetchall()
    con.close()
    return [row[0] for row in data]

def shuffle_roles(game_roles, player_ids):
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    shuffle(game_roles)
    for role, player_id in zip(game_roles, player_ids):
        sql = f"UPDATE players SET role = '{role}' WHERE player_ids = {player_id}"
        cur.execute(sql)
    con.commit()
    con.close()

def vote(type, username, player_id):
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"CREATE TABLE IF NOT EXISTS votes(type TEXT, username TEXT, player_id INTEGER)"
    cur.execute(sql)
    sql = f"SELECT * FROM votes WHERE player_id = ? AND type = ?"
    cur.execute(sql, (player_id, type))
    if cur.fetchall():
        con.close()
        return False
    sql = f"INSERT INTO votes VALUES(?, ?, ?)"
    cur.execute(sql, (type, username, player_id))
    con.commit()
    con.close()
    return True

def mafia_kill():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    cur.execute(f"SELECT MAX(mafia_vote) FROM players")
    max_votes = cur.fetchone()[0]
    cur.execute(f"SELECT COUNT(*) FROM players WHERE dead = 0 and role = 'мафия' ")
    mafia_alive = cur.fetchone()[0]
    username_killed = 'никого'
    if max_votes == mafia_alive:
        cur.execute(f"SELECT username FROM players WHERE mafia_vote = {max_votes}")
        username_killed = cur.fetchone()[0]
        cur.execute(f"UPDATE players SET dead = 1 WHERE username = '{username_killed}' ")
        con.commit()
    con.close()
    return username_killed

def citizens_kill():
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    cur.execute(f"SELECT MAX(citizen_vote) FROM players")
    max_votes = cur.fetchone()[0]
    cur.execute(f"SELECT COUNT(*) FROM players WHERE citizen_vote = {max_votes}")
    max_votes_count = cur.fetchone()[0]
    username_killed = 'никого'
    if max_votes_count == 1:
        cur.execute(f"SELECT username FROM players WHERE citizen_vote = {max_votes}")
        username_killed = cur.fenchonr()[0]
        cur.execute(f"UPDATE players SET dead = 1 WHERE username = {username_killed}' ")
        con.commit()
    con.close()
    return username_killed

def clear(dead=False):
    con = sqlite3.connect("db.db")
    cur = con.cursor()
    sql = f"UPDATE players SET citizen_vote = 0, mafia_vote = 0, voted = 0"
    if dead:
        sql += ', dead = 0'
        cur.execute(sql)
        con.commit()
        con.close()